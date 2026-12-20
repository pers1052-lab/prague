import calendar
from urllib.parse import quote

from starlette.routing import Route

from . import attractions_data, events_data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize_rows, t


def _maps_url(name, address):
    return "https://www.google.com/maps/search/?api=1&query=" + quote(f"{name}, {address or 'Praha'}")


async def attractions_page(request):
    user = get_current_user(request)
    lang = lang_of(request)
    on = events_data.today()
    groups, places_by_id = [], {}
    for cid, name, intro, places in attractions_data.grouped():
        localize_rows(places, "attraction", ["name", "description", "transit", "hours"], lang)
        for p in places:
            p["maps_url"] = _maps_url(p["name_local"] or p["name"], p["address"])
            places_by_id[p["id"]] = p
        if places:
            groups.append({"id": cid, "name": name, "intro": intro, "places": places})
    events, banner = events_data.view(lang, on, places_by_id)
    badges = {}
    for ev in events:
        ev["maps_url"] = _maps_url(ev["name_local"] or ev["name"], ev["address"])
        for p in ev["places"]:
            badges.setdefault(p["id"], []).append(ev)
    months = [{"num": m, "label": t("{m}월", lang, m=m) if lang == "ko" else calendar.month_abbr[m],
               "count": sum(1 for e in events if m in e["month_list"])} for m in range(1, 13)]
    return templates.TemplateResponse(request, "attractions.html", {
        "active": "attractions", "user": user, "groups": groups, "events": events, "banner": banner,
        "badges": badges, "months": months, "this_month": on.month, "soon_days": events_data.SOON_DAYS,
    })


routes = [Route("/attractions", attractions_page, methods=["GET"])]
