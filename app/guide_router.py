"""여행준비: 실용정보 · 준비물 체크리스트 · 날씨·옷차림 · 경비 계산기."""
import calendar

from starlette.responses import JSONResponse
from starlette.routing import Route

from . import db as dbmod, events_data, guide_data
from .auth_router import get_current_user
from .i18n import lang_of
from .templating import templates


def _checked(user):
    if not user:
        return []
    conn = dbmod.get_conn()
    try:
        return [r["item_id"] for r in conn.execute(
            "SELECT item_id FROM user_checklist WHERE user_id=?", (user["id"],)).fetchall()]
    finally:
        conn.close()


async def guide_page(request):
    user = get_current_user(request)
    return templates.TemplateResponse(request, "guide.html", {
        "active": "guide", "user": user, "practical": guide_data.PRACTICAL, "checklist": guide_data.CHECKLIST,
        "checked": _checked(user), "weather": guide_data.WEATHER, "cost": guide_data.COST,
        "this_month": events_data.today().month,
        "month_names": {m: f"{m}월" if lang_of(request) == "ko" else calendar.month_name[m] for m in range(1, 13)},
    })


async def checklist_save(request):
    """Save one checklist tick for the signed-in user. JSON only, so a plain cross-site form cannot post here."""
    user = get_current_user(request)
    if not user:
        return JSONResponse({"error": "login"}, status_code=401)
    if not request.headers.get("content-type", "").startswith("application/json"):
        return JSONResponse({"error": "json"}, status_code=415)
    try:
        data = await request.json()
        item, on = str(data.get("item", "")), bool(data.get("checked"))
    except Exception:
        return JSONResponse({"error": "bad request"}, status_code=400)
    if item not in guide_data.CHECK_IDS:
        return JSONResponse({"error": "unknown item"}, status_code=400)
    conn = dbmod.get_conn()
    try:
        conn.execute("DELETE FROM user_checklist WHERE user_id=? AND item_id=?", (user["id"], item))
        if on:
            conn.execute("INSERT INTO user_checklist (user_id, item_id) VALUES (?,?)", (user["id"], item))
        conn.commit()
    finally:
        conn.close()
    return JSONResponse({"ok": True})


routes = [
    Route("/guide", guide_page, methods=["GET"]),
    Route("/guide/checklist", checklist_save, methods=["POST"]),
]
