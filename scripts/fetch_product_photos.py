"""대표상품 사진을 Wikimedia Commons에서 받아 app/static/products/ 에 넣고 app/product_photos.json(출처 목록)을 씁니다.

    python scripts/fetch_product_photos.py

- 받을 사진은 scripts/product_photo_picks.json 에 상품 id별 Commons 파일 이름으로 적혀 있습니다.
  자유 이용 사진(CC0·퍼블릭 도메인·CC BY·CC BY-SA)만 고르고, 출처(저작자·라이선스·원본 링크)를 함께 저장합니다.
- 이미 받은 파일은 건너뛰므로 중간에 끊겨도 다시 실행하면 이어 받습니다.
- Wikimedia 요청 제한(429)에 걸리면 안내된 시간만큼 기다립니다. 표준 썸네일 크기(1280px)를 받아 가로 1000px로 줄입니다.
- 서버가 켜질 때 products_data.seed_photos()가 사진 없는 상품에만 한 번 등록합니다.
Pillow가 필요합니다 (pip install Pillow).
"""
import html
import io
import json
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
PICKS = ROOT / "scripts" / "product_photo_picks.json"
OUT_DIR = ROOT / "app" / "static" / "products"
MANIFEST = ROOT / "app" / "product_photos.json"
UA = "PragueFamilyGuide/1.0 (product photo fetcher)"
FREE = ("cc0", "public domain", "pd", "cc by", "cc-by")
WIDTH = 1000


def http(url):
    for attempt in range(8):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 429:
                raise
            wait = int(e.headers.get("Retry-After") or 0) or 30 * (attempt + 1)
            print(f"  rate-limited, waiting {wait}s", flush=True)
            time.sleep(wait)
    raise RuntimeError("Wikimedia kept rate-limiting: " + url)


def info(title):
    q = urllib.parse.urlencode({"action": "query", "format": "json", "titles": title, "prop": "imageinfo",
                                "iiprop": "url|extmetadata|size", "iiurlwidth": 1280})
    page = next(iter(json.loads(http("https://commons.wikimedia.org/w/api.php?" + q))["query"]["pages"].values()))
    ii = page["imageinfo"][0]
    meta = ii.get("extmetadata", {})
    lic = meta.get("LicenseShortName", {}).get("value", "")
    if not lic.lower().startswith(FREE):
        raise ValueError(f"{title}: licence '{lic}' is not a free licence")
    credit = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", meta.get("Artist", {}).get("value", "")))).strip()
    url = ii["thumburl"] if ii.get("width", 0) > 1280 else ii["url"]
    return url, {"credit": credit[:120] or "Wikimedia Commons", "license": lic,
                 "license_url": meta.get("LicenseUrl", {}).get("value", ""), "source_url": ii["descriptionurl"], "title": title}


def main():
    picks = json.loads(PICKS.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for pid, titles in picks.items():
        if [e["title"] for e in manifest.get(pid, [])] == titles and all((OUT_DIR / e["file"]).exists() for e in manifest[pid]):
            continue
        entries = []
        for n, title in enumerate(titles, 1):
            url, entry = info(title)
            name = f"{pid}_{n}.jpg"
            dest = OUT_DIR / name
            if not dest.exists():
                im = Image.open(io.BytesIO(http(url))).convert("RGB")
                if im.width > WIDTH:
                    im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
                im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
                time.sleep(12)  # stay well under Wikimedia's rate limit
            entries.append({"file": name, **entry})
        manifest[pid] = entries
        MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
        print(pid, len(entries), flush=True)


if __name__ == "__main__":
    sys.exit(main())
