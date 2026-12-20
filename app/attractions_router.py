import calendar
from urllib.parse import quote

from starlette.routing import Route

from . import attractions_data, events_data
from .auth_router import get_current_user
from .templating import templates
from .i18n import lang_of, localize_rows, t

BANNER_SOON_DAYS = 30  # next to events on now, the banner also lists ones starting within this many days
EVENT_FIELDS = ["name", "venue", "season", "description", "tip", "transit", "hours", "price"]


def _maps_url(name, address):
    return "https://www.google.com/maps/search/?api=1&query=" + quote(f"{name}, {address or 'Praha'}")


def _event_view(places_by_id, lang, on):
    """Events with display fields, the banner list, and {place id: [badge...]} for the attraction cards."""
    events = localize_rows(events_data.all_events(), "event", EVENT_FIELDS, lang)
    for ev in events:
        ev["state"], ev["days"] = events_data.status(ev, on)
        start, end = events_data.parse_date(ev["start_date"]), events_data.parse_date(ev["end_date"])
        ev["range"] = events_data.date_range(start, end) if ev["state"] != "tba" else ""
        ev["start"] = start
        ev["month_list"] = events_data.parse_months(ev["months"])
        ev["places"] = [places_by_id[pid] for pid in (ev["place_ids"] or "").split(",") if pid in places_by_id]
        if not ev["photo_path"]:  # borrow the photo of the first linked attraction
            for p in ev["places"]:
                if p["photo_path"]:
                    ev.update(photo_path=p["photo_path"], photo_credit=p["photo_credit"],
                              photo_license=p["photo_license"], photo_source=p["photo_source"])
                    break
        ev["maps_url"] = _maps_url(ev["name_local"] or ev["name"], ev["address"])
    live = [e for e in events if e["state"] == "live"]
    upcoming = sorted((e for e in events if e["state"] == "soon"), key=lambda e: e["start"])
    near = [e for e in upcoming if e["days"] <= BANNER_SOON_DAYS]
    if live:  # what is on now, plus anything starting within a few weeks
        banner = {"kind": "live", "events": live + near, "mixed": bool(near)}
    else:
        banner = {"kind": "soon", "events": upcoming[:3], "mixed": False}
    badges = {}
    for ev in events:
        for p in ev["places"]:
            badges.setdefault(p["id"], []).append(ev)
    return events, banner, badges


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
    events, banner, badges = _event_view(places_by_id, lang, on)
    months = [{"num": m, "label": t("{m}월", lang, m=m) if lang == "ko" else calendar.month_abbr[m],
               "count": sum(1 for e in events if m in e["month_list"])} for m in range(1, 13)]
    return templates.TemplateResponse(request, "attractions.html", {
        "active": "attractions", "user": user, "groups": groups, "events": events, "banner": banner,
        "badges": badges, "months": months, "this_month": on.month, "soon_days": events_data.SOON_DAYS,
    })


routes = [Route("/attractions", attractions_page, methods=["GET"])]
