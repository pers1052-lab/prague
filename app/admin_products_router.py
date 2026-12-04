"""관리자 전용: 대표상품의 종류·상품·가게 추가/수정/삭제. 모든 핸들러가 서버에서 관리자 여부를 확인합니다."""
import uuid

from starlette.responses import RedirectResponse
from starlette.routing import Route

from . import db as dbmod
from . import i18n
from . import storage
from .admin_router import require_admin
from .products_data import SHIP_STATUSES, SHIP_WAYS
from .places_router import parse_coords
from .templating import templates

BASE = "/admin/products"
MAX_IMAGES = 5
MAX_IMAGE_BYTES = 10 * 1024 * 1024


def _new_id(prefix):
    return f"{prefix}_{uuid.uuid4().hex[:10]}"


def _text(form, key, limit=500):
    return (form.get(key) or "").strip()[:limit]


def _order(form, fallback):
    try:
        return int(form.get("sort_order"))
    except (TypeError, ValueError):
        return fallback


def _next_order(conn, table, where="", params=()):
    row = conn.execute(f"SELECT MAX(sort_order) AS m FROM {table} {where}", params).fetchone()
    return (row["m"] if row and row["m"] is not None else -1) + 1


def _set_links(conn, column, owner_id, other_ids):
    """Replace the product<->shop links for one product (column='product_id') or one shop (column='shop_id')."""
    conn.execute(f"DELETE FROM product_shops WHERE {column}=?", (owner_id,))
    rows = [(owner_id, oid) if column == "product_id" else (oid, owner_id) for oid in dict.fromkeys(other_ids)]
    if rows:
        conn.executemany("INSERT INTO product_shops (product_id, shop_id) VALUES (?,?)", rows)


def _website(form):
    """Only http(s) links are kept, so the public page never gets a javascript: or other odd link."""
    url = _text(form, "website", 300)
    return url if url.lower().startswith(("https://", "http://")) else ""


def _back(msg):
    return RedirectResponse(url=f"{BASE}?msg={msg}", status_code=303)


MESSAGES = {
    "saved": "저장했습니다.",
    "deleted": "삭제했습니다.",
    "category_not_empty": "상품이 남아 있는 종류는 삭제할 수 없어요. 상품을 먼저 옮기거나 삭제해주세요.",
}


# ---------- 목록 ----------

async def overview(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    conn = dbmod.get_conn()
    try:
        cats = conn.execute("SELECT * FROM product_categories ORDER BY sort_order, name").fetchall()
        prods = conn.execute("SELECT * FROM products ORDER BY sort_order, name").fetchall()
        shops = conn.execute("SELECT * FROM shops ORDER BY name").fetchall()
        links = conn.execute("SELECT product_id, shop_id FROM product_shops").fetchall()
        counts = {r["product_id"]: r["n"] for r in conn.execute("SELECT product_id, COUNT(*) AS n FROM product_images GROUP BY product_id").fetchall()}
    finally:
        conn.close()
    shop_names = {s["id"]: s["name"] for s in shops}
    prod_names = {p["id"]: p["name"] for p in prods}
    by_product, by_shop = {}, {}
    for link in links:
        by_product.setdefault(link["product_id"], []).append(shop_names.get(link["shop_id"], "?"))
        by_shop.setdefault(link["shop_id"], []).append(prod_names.get(link["product_id"], "?"))
    categories = [{**dict(c), "products": [{**dict(p), "shop_names": sorted(by_product.get(p["id"], [])), "image_count": counts.get(p["id"], 0)}
                                           for p in prods if p["category_id"] == c["id"]]} for c in cats]
    return templates.TemplateResponse(request, "admin_products.html", {
        "active": "admin", "user": user, "categories": categories, "max_images": MAX_IMAGES,
        "shops": [{**dict(s), "product_names": sorted(by_shop.get(s["id"], []))} for s in shops],
        "flash": MESSAGES.get(request.query_params.get("msg")),
        "flash_type": "error" if request.query_params.get("msg") == "category_not_empty" else None,
    })


# ---------- 종류 ----------

async def category_form(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    cid = request.path_params.get("cid")
    conn = dbmod.get_conn()
    try:
        cat = conn.execute("SELECT * FROM product_categories WHERE id=?", (cid,)).fetchone() if cid else None
        if cid and not cat:
            return _back("")
        values = dict(cat) if cat else {"name": "", "intro": "", "sort_order": _next_order(conn, "product_categories")}
        ctx = {"active": "admin", "user": user, "cat": cat, "values": values, **i18n.en_form_context(conn, "product_category", cid)}
        if request.method == "POST":
            form = await request.form()
            values = {"name": _text(form, "name", 60), "intro": _text(form, "intro"), "sort_order": _order(form, values["sort_order"])}
            ctx.update(values=values, en=i18n.read_en_form(form, "product_category"))
            if not values["name"]:
                ctx.update(flash="종류 이름을 입력해주세요.", flash_type="error")
                return templates.TemplateResponse(request, "admin_category_form.html", ctx)
            if cat:
                conn.execute("UPDATE product_categories SET name=?, intro=?, sort_order=? WHERE id=?",
                             (values["name"], values["intro"], values["sort_order"], cid))
            else:
                cid = _new_id("cat")
                conn.execute("INSERT INTO product_categories (id, name, intro, sort_order) VALUES (?,?,?,?)",
                             (cid, values["name"], values["intro"], values["sort_order"]))
            i18n.set_texts(conn, "product_category", cid, "en", ctx["en"])
            conn.commit()
            return _back("saved")
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_category_form.html", ctx)


async def category_delete(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    cid = request.path_params["cid"]
    conn = dbmod.get_conn()
    try:
        if conn.execute("SELECT 1 FROM products WHERE category_id=?", (cid,)).fetchone():
            return _back("category_not_empty")
        conn.execute("DELETE FROM product_categories WHERE id=?", (cid,))
        i18n.delete_texts(conn, "product_category", cid)
        conn.commit()
    finally:
        conn.close()
    return _back("deleted")


# ---------- 상품 ----------

async def _read_new_images(form):
    """(list of (bytes, ext), error) for the files picked in the form's 'images' input."""
    files = [f for f in form.getlist("images") if getattr(f, "filename", None)]
    out = []
    for f in files:
        content = await f.read()
        ext = storage.image_ext(content)
        if not ext:
            return [], f"'{f.filename}'은(는) 사진 파일이 아니에요. JPG, PNG, WebP만 올릴 수 있어요."
        if len(content) > MAX_IMAGE_BYTES:
            return [], f"'{f.filename}'이(가) 너무 커요. 한 장에 10MB까지 올릴 수 있어요."
        out.append((content, ext))
    return out, None


def _apply_images(conn, pid, form, new_images, current):
    """Delete ticked photos, reorder the rest, append uploads. Returns storage paths to remove after commit."""
    remove = {str(i) for i in form.getlist("delete_image")}
    gone = [img for img in current if str(img["id"]) in remove]
    for img in gone:
        conn.execute("DELETE FROM product_images WHERE id=?", (img["id"],))
    kept = [img for img in current if str(img["id"]) not in remove]
    kept.sort(key=lambda img: (_order({"sort_order": form.get(f"order_{img['id']}")}, img["sort_order"]), img["sort_order"], img["id"]))
    for pos, img in enumerate(kept):
        conn.execute("UPDATE product_images SET sort_order=? WHERE id=?", (pos, img["id"]))
    for pos, (content, ext) in enumerate(new_images, start=len(kept)):
        path = storage.save_photo(content, f"{pid}_{uuid.uuid4().hex[:8]}{ext}", kind="products")
        conn.execute("INSERT INTO product_images (product_id, path, sort_order) VALUES (?,?,?)", (pid, path, pos))
    return [img["path"] for img in gone]

async def product_form(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    pid = request.path_params.get("pid")
    conn = dbmod.get_conn()
    try:
        product = conn.execute("SELECT * FROM products WHERE id=?", (pid,)).fetchone() if pid else None
        if pid and not product:
            return _back("")
        cats = conn.execute("SELECT * FROM product_categories ORDER BY sort_order, name").fetchall()
        shops = conn.execute("SELECT id, name, area FROM shops ORDER BY name").fetchall()
        linked = [r["shop_id"] for r in conn.execute("SELECT shop_id FROM product_shops WHERE product_id=?", (pid,)).fetchall()] if pid else []
        images = [dict(r) for r in conn.execute("SELECT * FROM product_images WHERE product_id=? ORDER BY sort_order, id", (pid,)).fetchall()] if pid else []
        default_cat = request.query_params.get("category") or (cats[0]["id"] if cats else "")
        values = dict(product) if product else {"category_id": default_cat, "name": "", "name_local": "", "description": "",
                                                "tip": "", "ship_status": "", "ship_method": "", "ship_cost": "", "ship_ways": "", "ship_weight": "",
                                                "sort_order": _next_order(conn, "products", "WHERE category_id=?", (default_cat,))}
        ctx = {"active": "admin", "user": user, "product": product, "categories": cats, "shops": shops, "linked": set(linked),
               "values": values, "images": images, "max_images": MAX_IMAGES, "ship_statuses": SHIP_STATUSES, "ship_ways": SHIP_WAYS, **i18n.en_form_context(conn, "product", pid)}
        if request.method == "POST":
            form = await request.form()
            valid_cats = {c["id"] for c in cats}
            valid_shops = {s["id"] for s in shops}
            values = {
                "category_id": form.get("category_id") if form.get("category_id") in valid_cats else "",
                "name": _text(form, "name", 80), "name_local": _text(form, "name_local", 80),
                "description": _text(form, "description", 1000), "tip": _text(form, "tip", 500),
                "ship_status": form.get("ship_status") if form.get("ship_status") in SHIP_STATUSES else "",
                "ship_method": _text(form, "ship_method", 500), "ship_cost": _text(form, "ship_cost", 200),
                "ship_ways": ",".join(w for w in SHIP_WAYS if w in form.getlist("ship_ways")), "ship_weight": _text(form, "ship_weight", 60),
                "sort_order": _order(form, values["sort_order"]),
            }
            chosen = [s for s in form.getlist("shops") if s in valid_shops]
            ctx.update(values=values, linked=set(chosen), en=i18n.read_en_form(form, "product"))
            error = "상품 이름을 입력해주세요." if not values["name"] else "종류를 골라주세요." if not values["category_id"] else None
            new_images, image_error = await _read_new_images(form)
            kept = len(images) - len({str(i) for i in form.getlist("delete_image")} & {str(img["id"]) for img in images})
            if not error and image_error:
                error = image_error
            elif not error and kept + len(new_images) > MAX_IMAGES:
                error = f"사진은 상품마다 {MAX_IMAGES}장까지예요. 지금 {kept}장 + 새로 {len(new_images)}장이라 {kept + len(new_images) - MAX_IMAGES}장을 줄여주세요."
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_product_form.html", ctx)
            row = (values["category_id"], values["name"], values["name_local"], values["description"], values["tip"] or None,
                   values["ship_status"] or None, values["ship_method"] or None, values["ship_cost"] or None,
                   values["ship_ways"] or None, values["ship_weight"] or None, values["sort_order"])
            if product:
                conn.execute("UPDATE products SET category_id=?, name=?, name_local=?, description=?, tip=?, "
                             "ship_status=?, ship_method=?, ship_cost=?, ship_ways=?, ship_weight=?, sort_order=? WHERE id=?", (*row, pid))
            else:
                pid = _new_id("prod")
                conn.execute("INSERT INTO products (id, category_id, name, name_local, description, tip, ship_status, ship_method, ship_cost, "
                             "ship_ways, ship_weight, sort_order) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)", (pid, *row))
            _set_links(conn, "product_id", pid, chosen)
            i18n.set_texts(conn, "product", pid, "en", ctx["en"])
            removed = _apply_images(conn, pid, form, new_images, images)
            conn.commit()
            for path in removed:
                storage.delete_photo(path)
            return _back("saved")
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_product_form.html", ctx)


async def product_delete(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    pid = request.path_params["pid"]
    conn = dbmod.get_conn()
    try:
        paths = [r["path"] for r in conn.execute("SELECT path FROM product_images WHERE product_id=?", (pid,)).fetchall()]
        conn.execute("DELETE FROM product_images WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM product_shops WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM products WHERE id=?", (pid,))
        i18n.delete_texts(conn, "product", pid)
        conn.commit()
    finally:
        conn.close()
    for path in paths:
        storage.delete_photo(path)
    return _back("deleted")


# ---------- 가게 ----------

async def shop_form(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    sid = request.path_params.get("sid")
    conn = dbmod.get_conn()
    try:
        shop = conn.execute("SELECT * FROM shops WHERE id=?", (sid,)).fetchone() if sid else None
        if sid and not shop:
            return _back("")
        prods = conn.execute("""SELECT p.id, p.name, c.name AS category FROM products p
                                JOIN product_categories c ON c.id = p.category_id ORDER BY c.sort_order, p.sort_order""").fetchall()
        linked = [r["product_id"] for r in conn.execute("SELECT product_id FROM product_shops WHERE shop_id=?", (sid,)).fetchall()] if sid else []
        values = dict(shop) if shop else {"name": "", "area": "", "address": "", "note": "", "website": "", "lat": None, "lng": None}
        ctx = {"active": "admin", "user": user, "shop": shop, "products": prods, "linked": set(linked), "values": values,
               **i18n.en_form_context(conn, "shop", sid)}
        if request.method == "POST":
            form = await request.form()
            coords = parse_coords(form)
            valid = {p["id"] for p in prods}
            chosen = [p for p in form.getlist("products") if p in valid]
            values = {"name": _text(form, "name", 80), "area": _text(form, "area", 80), "address": _text(form, "address", 200),
                      "note": _text(form, "note", 500), "website": _website(form), "lat": coords[0] if coords else None, "lng": coords[1] if coords else None}
            ctx.update(values=values, linked=set(chosen), en=i18n.read_en_form(form, "shop"))
            error = ("가게 이름을 입력해주세요." if not values["name"] else "주소를 입력해주세요." if not values["address"]
                     else "지도에서 가게 위치를 표시해주세요." if not coords else None)
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_shop_form.html", ctx)
            row = (values["name"], values["area"], values["address"], values["lat"], values["lng"], values["note"] or None, values["website"] or None)
            if shop:
                conn.execute("UPDATE shops SET name=?, area=?, address=?, lat=?, lng=?, note=?, website=? WHERE id=?", (*row, sid))
            else:
                sid = _new_id("shop")
                conn.execute("INSERT INTO shops (id, name, area, address, lat, lng, note, website) VALUES (?,?,?,?,?,?,?,?)", (sid, *row))
            _set_links(conn, "shop_id", sid, chosen)
            i18n.set_texts(conn, "shop", sid, "en", ctx["en"])
            conn.commit()
            return _back("saved")
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_shop_form.html", ctx)


async def shop_delete(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    sid = request.path_params["sid"]
    conn = dbmod.get_conn()
    try:
        conn.execute("DELETE FROM product_shops WHERE shop_id=?", (sid,))
        conn.execute("DELETE FROM shops WHERE id=?", (sid,))
        i18n.delete_texts(conn, "shop", sid)
        conn.commit()
    finally:
        conn.close()
    return _back("deleted")


routes = [
    Route(BASE, overview, methods=["GET"]),
    Route(f"{BASE}/categories/new", category_form, methods=["GET", "POST"]),
    Route(f"{BASE}/categories/{{cid}}/edit", category_form, methods=["GET", "POST"]),
    Route(f"{BASE}/categories/{{cid}}/delete", category_delete, methods=["POST"]),
    Route(f"{BASE}/items/new", product_form, methods=["GET", "POST"]),
    Route(f"{BASE}/items/{{pid}}/edit", product_form, methods=["GET", "POST"]),
    Route(f"{BASE}/items/{{pid}}/delete", product_delete, methods=["POST"]),
    Route(f"{BASE}/shops/new", shop_form, methods=["GET", "POST"]),
    Route(f"{BASE}/shops/{{sid}}/edit", shop_form, methods=["GET", "POST"]),
    Route(f"{BASE}/shops/{{sid}}/delete", shop_delete, methods=["POST"]),
]
