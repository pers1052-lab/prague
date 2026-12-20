"""사진 저장소 (장소공유 사진, 대표상품 사진). CLOUDINARY_URL이 있으면 Cloudinary(배포용 무료 이미지 저장소)의
prague/<kind> 폴더에, 없으면 로컬 app/static/uploads/<kind>/ 에 저장합니다."""
import os
import pathlib

CLOUDINARY_URL = os.environ.get("CLOUDINARY_URL")
KINDS = ("places", "products", "attractions", "events")
UPLOADS = pathlib.Path(__file__).resolve().parent / "static" / "uploads"
for _kind in KINDS:
    (UPLOADS / _kind).mkdir(parents=True, exist_ok=True)

# Place photos (kept as names the places code already uses)
CLOUDINARY_FOLDER = "prague/places"
LOCAL_PREFIX = "/static/uploads/places/"
UPLOAD_DIR = UPLOADS / "places"

if CLOUDINARY_URL:
    import cloudinary  # reads CLOUDINARY_URL from the environment on import
    import cloudinary.uploader


def save_photo(content: bytes, fname: str, kind: str = "places") -> str:
    """Store a photo and return the path/URL to keep in the DB."""
    assert kind in KINDS
    if CLOUDINARY_URL:
        result = cloudinary.uploader.upload(
            content, folder=f"prague/{kind}", public_id=pathlib.Path(fname).stem, overwrite=True,
        )
        return result["secure_url"]
    (UPLOADS / kind / fname).write_bytes(content)
    return f"/static/uploads/{kind}/{fname}"


def publish_pending(fname: str) -> str:
    """A photo kept in UPLOAD_DIR while the visitor finishes the form becomes the place photo."""
    if not CLOUDINARY_URL:
        return LOCAL_PREFIX + fname
    pending = UPLOAD_DIR / fname
    url = save_photo(pending.read_bytes(), fname)
    pending.unlink(missing_ok=True)
    return url


def delete_photo(photo_path):
    # Only uploads are removed; journal media stays (the journal still uses it)
    path = photo_path or ""
    for kind in KINDS:
        if path.startswith(f"/static/uploads/{kind}/"):
            (UPLOADS / kind / path.rsplit("/", 1)[1]).unlink(missing_ok=True)
            return
        if CLOUDINARY_URL and "res.cloudinary.com" in path and f"/prague/{kind}/" in path:
            stem = path.rsplit("/", 1)[1].rsplit(".", 1)[0]
            cloudinary.uploader.destroy(f"prague/{kind}/{stem}")
            return


def image_ext(content: bytes):
    """'.jpg' / '.png' / '.webp' from the file's first bytes, or None for anything else."""
    if content[:3] == b"\xff\xd8\xff":
        return ".jpg"
    if content[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if content[:4] == b"RIFF" and content[8:12] == b"WEBP":
        return ".webp"
    return None
