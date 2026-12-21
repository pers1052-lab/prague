"""관리자 전용: 추천관광지 추가/수정/삭제 (카테고리마다 최대 10곳, 대표 사진 1장). 모든 핸들러가 관리자 여부를 확인합니다."""
import uuid

from starlette.responses import RedirectResponse
from starlette.routing import Route

from . import db as dbmod
from . import i18n
from . import storage
from .admin_products_router import MAX_IMAGE_BYTES, _order, _text
from .admin_router import require_admin
from .attractions_data import ALL_CATEGORIES, CATEGORY_NAMES, FOOD_CATEGORIES, MAX_PER_CATEGORY, coords, grouped
from .templating import templates

BASE = "/admin/attractions"
MESSAGES = {"saved": "저장했습니다.", "deleted": "삭제했습니다."}


def _rating(form):
    try:
        r = round(float(form.get("rating")), 1)
    except (TypeError, ValueError):
        return None
    return r if 0 <= r <= 5 else None


async def overview(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    return templates.TemplateResponse(request, "admin_attractions.html", {
        "active": "admin", "user": user, "groups": grouped(ALL_CATEGORIES), "max_per": MAX_PER_CATEGORY,
        "food_ids": {cid for cid, _, _ in FOOD_CATEGORIES},
        "flash": MESSAGES.get(request.query_params.get("msg")),
    })


async def place_form(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    pid = request.path_params.get("pid")
    conn = dbmod.get_conn()
    try:
        place = conn.execute("SELECT * FROM attractions WHERE id=?", (pid,)).fetchone() if pid else None
        if pid and not place:
            return RedirectResponse(url=BASE, status_code=303)
        counts = {r["category"]: r["n"] for r in conn.execute("SELECT category, COUNT(*) AS n FROM attractions GROUP BY category").fetchall()}
        cat = request.query_params.get("category") if request.query_params.get("category") in CATEGORY_NAMES else ALL_CATEGORIES[0][0]
        values = dict(place) if place else {"category": cat, "name": "", "name_local": "", "description": "", "transit": "", "hours": "",
                                            "rating": None, "address": "", "photo_path": None, "photo_credit": "", "photo_license": "",
                                            "photo_source": "", "sort_order": counts.get(cat, 0), "price": "", "visitor_pass": None,
                                            "lat": None, "lng": None}
        ctx = {"active": "admin", "user": user, "place": place, "values": values, "categories": ALL_CATEGORIES,
               "food_ids": {cid for cid, _, _ in FOOD_CATEGORIES}, "counts": counts, "max_per": MAX_PER_CATEGORY,
               **i18n.en_form_context(conn, "attraction", pid)}
        if request.method == "POST":
            form = await request.form()
            new = {
                "category": form.get("category") if form.get("category") in CATEGORY_NAMES else "",
                "name": _text(form, "name", 80), "name_local": _text(form, "name_local", 80),
                "description": _text(form, "description", 1200), "transit": _text(form, "transit", 500),
                "hours": _text(form, "hours", 300), "rating": _rating(form), "address": _text(form, "address", 200),
                "photo_credit": _text(form, "photo_credit", 120), "photo_license": _text(form, "photo_license", 60),
                "photo_source": _text(form, "photo_source", 300), "sort_order": _order(form, values["sort_order"]),
                "photo_path": values.get("photo_path"),
                "price": _text(form, "price", 300), "visitor_pass": "1" if form.get("visitor_pass") else "",
            }
            pos = coords({"lat": form.get("lat"), "lng": form.get("lng")})
            new["lat"], new["lng"] = (str(round(pos[0], 6)), str(round(pos[1], 6))) if pos else ("", "")
            ctx["values"] = new
            ctx["en"] = en = i18n.read_en_form(form, "attraction")
            moving_in = not place or place["category"] != new["category"]
            photo = form.get("photo")
            content = await photo.read() if getattr(photo, "filename", None) else None
            ext = storage.image_ext(content) if content else None
            error = ("장소 이름을 입력해주세요." if not new["name"]
                     else "카테고리를 골라주세요." if not new["category"]
                     else f"{CATEGORY_NAMES[new['category']]}에는 이미 {MAX_PER_CATEGORY}곳이 있어요. 다른 장소를 지우거나 카테고리를 바꿔주세요."
                     if moving_in and counts.get(new["category"], 0) >= MAX_PER_CATEGORY
                     else "평점은 0~5 사이 숫자로 입력해주세요." if form.get("rating") and new["rating"] is None
                     else "사진은 JPG, PNG, WebP만 올릴 수 있어요." if content and not ext
                     else "사진이 너무 커요. 10MB까지 올릴 수 있어요." if content and len(content) > MAX_IMAGE_BYTES
                     else None)
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_attraction_form.html", ctx)
            old_photo = place["photo_path"] if place else None
            if content:
                new["photo_path"] = storage.save_photo(content, f"{uuid.uuid4().hex[:12]}{ext}", kind="attractions")
                if not form.get("photo_credit"):
                    new["photo_credit"], new["photo_license"], new["photo_source"] = "", "", ""
            elif form.get("remove_photo"):
                new["photo_path"] = None
                new["photo_credit"], new["photo_license"], new["photo_source"] = "", "", ""
            cols = ("category", "name", "name_local", "description", "transit", "hours", "rating", "address",
                    "photo_path", "photo_credit", "photo_license", "photo_source", "sort_order",
                    "price", "visitor_pass", "lat", "lng")
            row = tuple(new[c] if new[c] != "" else None for c in cols)
            if place:
                conn.execute(f"UPDATE attractions SET {', '.join(c + '=?' for c in cols)} WHERE id=?", (*row, pid))
            else:
                pid = f"spot_{uuid.uuid4().hex[:10]}"
                conn.execute(f"INSERT INTO attractions (id, {', '.join(cols)}) VALUES (?{',?' * len(cols)})", (pid, *row))
            i18n.set_texts(conn, "attraction", pid, "en", en)
            conn.commit()
            if old_photo and old_photo != new["photo_path"]:
                storage.delete_photo(old_photo)  # only removes uploads; journal and bundled photos stay
            return RedirectResponse(url=f"{BASE}?msg=saved", status_code=303)
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_attraction_form.html", ctx)


async def place_delete(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    conn = dbmod.get_conn()
    try:
        row = conn.execute("SELECT photo_path FROM attractions WHERE id=?", (request.path_params["pid"],)).fetchone()
        conn.execute("DELETE FROM attractions WHERE id=?", (request.path_params["pid"],))
        i18n.delete_texts(conn, "attraction", request.path_params["pid"])
        conn.commit()
    finally:
        conn.close()
    if row:
        storage.delete_photo(row["photo_path"])
    return RedirectResponse(url=f"{BASE}?msg=deleted", status_code=303)


routes = [
    Route(BASE, overview, methods=["GET"]),
    Route(f"{BASE}/new", place_form, methods=["GET", "POST"]),
    Route(f"{BASE}/{{pid}}/edit", place_form, methods=["GET", "POST"]),
    Route(f"{BASE}/{{pid}}/delete", place_delete, methods=["POST"]),
]
