"""관리자 전용: 대표상품의 종류·상품·가게 추가/수정/삭제. 모든 핸들러가 서버에서 관리자 여부를 확인합니다."""
import uuid

from starlette.responses import RedirectResponse
from starlette.routing import Route

from . import db as dbmod
from .admin_router import require_admin
from .places_router import parse_coords
from .templating import templates

BASE = "/admin/products"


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
    finally:
        conn.close()
    shop_names = {s["id"]: s["name"] for s in shops}
    prod_names = {p["id"]: p["name"] for p in prods}
    by_product, by_shop = {}, {}
    for link in links:
        by_product.setdefault(link["product_id"], []).append(shop_names.get(link["shop_id"], "?"))
        by_shop.setdefault(link["shop_id"], []).append(prod_names.get(link["product_id"], "?"))
    categories = [{**dict(c), "products": [{**dict(p), "shop_names": sorted(by_product.get(p["id"], []))}
                                           for p in prods if p["category_id"] == c["id"]]} for c in cats]
    return templates.TemplateResponse(request, "admin_products.html", {
        "active": "admin", "user": user, "categories": categories,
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
        if request.method == "POST":
            form = await request.form()
            values = {"name": _text(form, "name", 60), "intro": _text(form, "intro"), "sort_order": _order(form, values["sort_order"])}
            if not values["name"]:
                return templates.TemplateResponse(request, "admin_category_form.html", {
                    "active": "admin", "user": user, "cat": cat, "values": values,
                    "flash": "종류 이름을 입력해주세요.", "flash_type": "error"})
            if cat:
                conn.execute("UPDATE product_categories SET name=?, intro=?, sort_order=? WHERE id=?",
                             (values["name"], values["intro"], values["sort_order"], cid))
            else:
                conn.execute("INSERT INTO product_categories (id, name, intro, sort_order) VALUES (?,?,?,?)",
                             (_new_id("cat"), values["name"], values["intro"], values["sort_order"]))
            conn.commit()
            return _back("saved")
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_category_form.html", {"active": "admin", "user": user, "cat": cat, "values": values})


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
        conn.commit()
    finally:
        conn.close()
    return _back("deleted")


# ---------- 상품 ----------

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
        default_cat = request.query_params.get("category") or (cats[0]["id"] if cats else "")
        values = dict(product) if product else {"category_id": default_cat, "name": "", "name_local": "", "description": "",
                                                "tip": "", "sort_order": _next_order(conn, "products", "WHERE category_id=?", (default_cat,))}
        ctx = {"active": "admin", "user": user, "product": product, "categories": cats, "shops": shops, "linked": set(linked), "values": values}
        if request.method == "POST":
            form = await request.form()
            valid_cats = {c["id"] for c in cats}
            valid_shops = {s["id"] for s in shops}
            values = {
                "category_id": form.get("category_id") if form.get("category_id") in valid_cats else "",
                "name": _text(form, "name", 80), "name_local": _text(form, "name_local", 80),
                "description": _text(form, "description", 1000), "tip": _text(form, "tip", 500),
                "sort_order": _order(form, values["sort_order"]),
            }
            chosen = [s for s in form.getlist("shops") if s in valid_shops]
            ctx.update(values=values, linked=set(chosen))
            error = "상품 이름을 입력해주세요." if not values["name"] else "종류를 골라주세요." if not values["category_id"] else None
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_product_form.html", ctx)
            row = (values["category_id"], values["name"], values["name_local"], values["description"], values["tip"] or None, values["sort_order"])
            if product:
                conn.execute("UPDATE products SET category_id=?, name=?, name_local=?, description=?, tip=?, sort_order=? WHERE id=?", (*row, pid))
            else:
                pid = _new_id("prod")
                conn.execute("INSERT INTO products (id, category_id, name, name_local, description, tip, sort_order) VALUES (?,?,?,?,?,?,?)", (pid, *row))
            _set_links(conn, "product_id", pid, chosen)
            conn.commit()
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
        conn.execute("DELETE FROM product_shops WHERE product_id=?", (pid,))
        conn.execute("DELETE FROM products WHERE id=?", (pid,))
        conn.commit()
    finally:
        conn.close()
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
        values = dict(shop) if shop else {"name": "", "area": "", "address": "", "note": "", "lat": None, "lng": None}
        ctx = {"active": "admin", "user": user, "shop": shop, "products": prods, "linked": set(linked), "values": values}
        if request.method == "POST":
            form = await request.form()
            coords = parse_coords(form)
            valid = {p["id"] for p in prods}
            chosen = [p for p in form.getlist("products") if p in valid]
            values = {"name": _text(form, "name", 80), "area": _text(form, "area", 80), "address": _text(form, "address", 200),
                      "note": _text(form, "note", 500), "lat": coords[0] if coords else None, "lng": coords[1] if coords else None}
            ctx.update(values=values, linked=set(chosen))
            error = ("가게 이름을 입력해주세요." if not values["name"] else "주소를 입력해주세요." if not values["address"]
                     else "지도에서 가게 위치를 표시해주세요." if not coords else None)
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_shop_form.html", ctx)
            row = (values["name"], values["area"], values["address"], values["lat"], values["lng"], values["note"] or None)
            if shop:
                conn.execute("UPDATE shops SET name=?, area=?, address=?, lat=?, lng=?, note=? WHERE id=?", (*row, sid))
            else:
                sid = _new_id("shop")
                conn.execute("INSERT INTO shops (id, name, area, address, lat, lng, note) VALUES (?,?,?,?,?,?,?)", (sid, *row))
            _set_links(conn, "shop_id", sid, chosen)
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
