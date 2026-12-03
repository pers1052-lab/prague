"""추천관광지 대표 사진(장소마다 1장)을 Wikimedia Commons에서 받아 app/static/attractions/ 에 넣고
app/attraction_photos.json(출처 목록)을 씁니다. 여행일지 사진이 있는 곳은 이 목록에 없습니다.

    python scripts/fetch_attraction_photos.py

- scripts/attraction_photo_picks.json: 장소 id별 Commons 파일 이름 [첫 번째 후보, 예비 후보].
  첫 번째 후보가 자유 라이선스가 아니거나 받을 수 없으면 예비 후보를 씁니다.
- 받은 파일은 건너뜁니다. 서버가 켜질 때 attractions_data.fill_photos()가 사진 없는 장소에만 한 번 넣습니다.
"""
import json
import pathlib
import sys
import time

from PIL import Image

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from fetch_product_photos import WIDTH, http, info  # noqa: E402  (same Commons helpers)

import io  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parent.parent
PICKS = ROOT / "scripts" / "attraction_photo_picks.json"
OUT_DIR = ROOT / "app" / "static" / "attractions"
MANIFEST = ROOT / "app" / "attraction_photos.json"


def main():
    picks = json.loads(PICKS.read_text(encoding="utf-8"))
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8")) if MANIFEST.exists() else {}
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for pid, titles in picks.items():
        dest = OUT_DIR / f"{pid}.jpg"
        if pid in manifest and manifest[pid]["title"] in titles and dest.exists():
            continue
        for title in titles:
            try:
                url, entry = info(title)
                im = Image.open(io.BytesIO(http(url))).convert("RGB")
            except Exception as exc:  # not free-licensed or not downloadable: try the spare pick
                print(f"  {pid}: skip {title}: {exc}", flush=True)
                continue
            if im.width > WIDTH:
                im = im.resize((WIDTH, round(im.height * WIDTH / im.width)), Image.LANCZOS)
            im.save(dest, "JPEG", quality=78, optimize=True, progressive=True)
            manifest[pid] = {"file": dest.name, **entry}
            MANIFEST.write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
            print(pid, title, flush=True)
            time.sleep(5)
            break
        else:
            print(f"  {pid}: no usable photo", flush=True)


if __name__ == "__main__":
    sys.exit(main())
