"""화면 움직임 설정 화면: 13가지 효과의 예시와 켜고 끄기."""
from starlette.responses import JSONResponse
from starlette.routing import Route

from . import motion_data
from .auth import is_admin
from .auth_router import get_current_user
from .templating import templates


async def motion_page(request):
    user = get_current_user(request)
    return templates.TemplateResponse(request, "motion.html", {
        "active": "motion", "user": user, "items": motion_data.ITEMS,
    })


async def motion_default_save(request):
    """Admin: save the switched-on effects as the site default. JSON only, so a cross-site form cannot post here."""
    user = get_current_user(request)
    if not is_admin(user):
        return JSONResponse({"error": "admin only"}, status_code=403)
    if not request.headers.get("content-type", "").startswith("application/json"):
        return JSONResponse({"error": "json"}, status_code=415)
    try:
        data = await request.json()
        ids = data.get("on")
        if not isinstance(ids, list):
            raise ValueError
    except Exception:
        return JSONResponse({"error": "bad request"}, status_code=400)
    return JSONResponse({"ok": True, "on": motion_data.set_site_default(ids)})


routes = [
    Route("/motion", motion_page, methods=["GET"]),
    Route("/motion/default", motion_default_save, methods=["POST"]),
]
