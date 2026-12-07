import html as html_lib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"admin", "startsmartai", "deploy-69d34351f23494c931afcfdc", "source-69d342857c89b0e220377ab2-cd89ea06208c7a40"}
ATTRS = {"placeholder", "title", "aria-label", "content"}
LATIN = re.compile(r"[A-Za-z]{2,}")
ARABIC = re.compile(r"[\u0600-\u06ff]")


class Collector(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.skip = 0
        self.items = set()

    def handle_starttag(self, tag, attrs):
        if tag in {"script", "style", "code", "pre", "svg"}:
            self.skip += 1
        if self.skip:
            return
        attr_map = dict(attrs)
        for key, value in attrs:
            if key in ATTRS and value and (key != "content" or attr_map.get("name") in {"description", "twitter:title", "twitter:description"} or attr_map.get("property") in {"og:title", "og:description", "og:image:alt"}):
                self.add(value)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag in {"script", "style", "code", "pre", "svg"} and self.skip:
            self.skip -= 1

    def handle_endtag(self, tag):
        if tag in {"script", "style", "code", "pre", "svg"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        if not self.skip:
            self.add(data)

    def add(self, value):
        value = re.sub(r"\s+", " ", html_lib.unescape(value)).strip()
        if 1 < len(value) <= 1200 and LATIN.search(value) and not ARABIC.search(value):
            self.items.add(value)


def files():
    for path in ROOT.rglob("*.html"):
        if not any(part in SKIP_DIRS for part in path.relative_to(ROOT).parts):
            yield path


def translate(value):
    params = urllib.parse.urlencode({"client": "gtx", "sl": "en", "tl": "ar", "dt": "t", "q": value})
    request = urllib.request.Request("https://translate.googleapis.com/translate_a/single?" + params, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.loads(response.read().decode("utf-8"))
    return "".join(part[0] for part in payload[0] if part and part[0]).strip()


collector = Collector()
for path in files():
    collector.feed(path.read_text(encoding="utf-8"))

if "--count" in sys.argv:
    print(len(collector.items))
    raise SystemExit

output = ROOT / "assets" / "i18n-generated.js"
cache_path = ROOT / "scripts" / ".arabic-translation-cache.json"
cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
items = sorted(collector.items)
for index, item in enumerate(items, 1):
    if item in cache:
        continue
    for attempt in range(4):
        try:
            cache[item] = translate(item)
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(1.5 * (attempt + 1))
    if index % 25 == 0:
        cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"{index}/{len(items)}", flush=True)
    time.sleep(0.08)
cache_path.write_text(json.dumps(cache, ensure_ascii=False, indent=2), encoding="utf-8")
payload = json.dumps(cache, ensure_ascii=False, separators=(",", ":"))
output.write_text("(function(){function i(){if(!window.SiteI18n)return false;Object.assign(window.SiteI18n.translations," + payload + ");window.SiteI18n.setLanguage(window.SiteI18n.getLanguage());return true}if(!i())document.addEventListener('i18nready',i,{once:true})})();\n", encoding="utf-8")
print(f"Wrote {output} with {len(cache)} translations")
