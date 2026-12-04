from urllib.parse import quote

from starlette.routing import Route

from . import attractions_data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize_rows


async def attractions_page(request):
    user = get_current_user(request)
    groups = []
    for cid, name, intro, places in attractions_data.grouped():
        localize_rows(places, "attraction", ["name", "description", "transit", "hours"], lang_of(request))
        for p in places:
            p["maps_url"] = "https://www.google.com/maps/search/?api=1&query=" + quote(f"{p['name_local'] or p['name']}, {p['address'] or 'Praha'}")
        if places:
            groups.append({"id": cid, "name": name, "intro": intro, "places": places})
    return templates.TemplateResponse(request, "attractions.html", {"active": "attractions", "user": user, "groups": groups})


routes = [Route("/attractions", attractions_page, methods=["GET"])]
