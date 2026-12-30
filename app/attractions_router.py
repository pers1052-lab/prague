import calendar
from urllib.parse import quote

from starlette.routing import Route

from . import attractions_data, events_data, food_data, itinerary_data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize_rows, t


def _maps_url(name, address):
    return "https://www.google.com/maps/search/?api=1&query=" + quote(f"{name}, {address or 'Praha'}")


def place_groups(lang, categories=None):
    """Category groups of place cards (localized, with map link and pin position) plus an id lookup."""
    groups, places_by_id = [], {}
    for cid, name, intro, places in attractions_data.grouped(categories):
        localize_rows(places, "attraction", ["name", "description", "transit", "hours", "price"], lang)
        for p in places:
            p["maps_url"] = _maps_url(p["name_local"] or p["name"], p["address"])
            p["pos"] = attractions_data.coords(p)
            p["photo_note"] = attractions_data.photo_note(p)
            places_by_id[p["id"]] = p
        if places:
            groups.append({"id": cid, "name": name, "intro": intro, "places": places})
    return groups, places_by_id


async def attractions_page(request):
    user = get_current_user(request)
    lang = lang_of(request)
    on = events_data.today()
    groups, places_by_id = place_groups(lang)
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


async def food_page(request):
    user = get_current_user(request)
    groups, _ = place_groups(lang_of(request), attractions_data.FOOD_CATEGORIES)
    return templates.TemplateResponse(request, "food.html", {
        "active": "food", "user": user, "groups": groups,
        "dishes": food_data.dishes(), "tips": food_data.TIPS,
    })


async def itinerary_page(request):
    user = get_current_user(request)
    lang = lang_of(request)
    food = {cid for cid, _, _ in attractions_data.FOOD_CATEGORIES}
    _, places_by_id = place_groups(lang, attractions_data.ALL_CATEGORIES)
    for p in places_by_id.values():
        p["link"] = ("/food#place-" if p["category"] in food else "/attractions#place-") + p["id"]
    events, _ = events_data.view(lang, places_by_id=places_by_id)
    ev_json = [{"id": e["id"], "name": f'{e["emoji"] or ""} {e["name"]}'.strip(), "start": e["start_date"] or "",
                "end": e["end_date"] or e["start_date"] or "", "months": e["month_list"]} for e in events]
    return templates.TemplateResponse(request, "itinerary.html", {
        "active": "itinerary", "user": user, "courses": itinerary_data.view(places_by_id),
        "events_json": ev_json, "today": events_data.today().isoformat(),
    })


routes = [
    Route("/itinerary", itinerary_page, methods=["GET"]),
    Route("/attractions", attractions_page, methods=["GET"]),
    Route("/food", food_page, methods=["GET"]),
]
