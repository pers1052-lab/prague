"""관리자 전용: 시즌 행사·축제 추가/수정/삭제 (대표 사진 1장). 모든 핸들러가 관리자 여부를 확인합니다."""
import uuid

from starlette.responses import RedirectResponse
from starlette.routing import Route

from . import db as dbmod
from . import events_data
from . import i18n
from . import storage
from .admin_products_router import MAX_IMAGE_BYTES, _order, _text
from .admin_router import require_admin
from .attractions_data import grouped
from .templating import templates

BASE = "/admin/events"
MESSAGES = {"saved": "저장했습니다.", "deleted": "삭제했습니다."}


def _url(form, key):
    value = _text(form, key, 300)
    return value if value.startswith(("http://", "https://")) else ""


async def overview(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    on = events_data.today()
    events = events_data.all_events()
    for ev in events:
        ev["state"], ev["days"] = events_data.status(ev, on)
        start, end = events_data.parse_date(ev["start_date"]), events_data.parse_date(ev["end_date"])
        ev["range"] = events_data.date_range(start, end)
        ev["past"] = bool(end and end < on)  # dates passed: the admin should enter next year's
    return templates.TemplateResponse(request, "admin_events.html", {
        "active": "admin", "user": user, "events": events, "flash": MESSAGES.get(request.query_params.get("msg")),
    })


async def event_form(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    eid = request.path_params.get("eid")
    conn = dbmod.get_conn()
    try:
        event = conn.execute("SELECT * FROM events WHERE id=?", (eid,)).fetchone() if eid else None
        if eid and not event:
            return RedirectResponse(url=BASE, status_code=303)
        if event:
            values = dict(event)
        else:
            last = conn.execute("SELECT MAX(sort_order) AS m FROM events").fetchone()["m"]
            values = {c: "" for c in events_data.COLS}
            values.update(photo_path=None, sort_order=(last if last is not None else -1) + 1)
        places = [(p["id"], p["name"]) for _, _, _, ps in grouped() for p in ps]
        ctx = {"active": "admin", "user": user, "event": event, "values": values, "places": places,
               "month_set": set(events_data.parse_months(values.get("months"))),
               "place_set": set((values.get("place_ids") or "").split(",")),
               **i18n.en_form_context(conn, "event", eid)}
        if request.method == "POST":
            form = await request.form()
            known = {pid for pid, _ in places}
            months = sorted({int(m) for m in form.getlist("months") if m.isdigit() and 1 <= int(m) <= 12})
            start_raw, end_raw = _text(form, "start_date", 10), _text(form, "end_date", 10)
            start, end = events_data.parse_date(start_raw), events_data.parse_date(end_raw)
            new = {
                "name": _text(form, "name", 80), "name_local": _text(form, "name_local", 80), "emoji": _text(form, "emoji", 8),
                "months": ",".join(str(m) for m in months),
                "start_date": start.isoformat() if start else "", "end_date": end.isoformat() if end else "",
                "season": _text(form, "season", 120), "venue": _text(form, "venue", 120), "address": _text(form, "address", 200),
                "place_ids": ",".join(p for p in form.getlist("place_ids") if p in known),
                "description": _text(form, "description", 1200), "tip": _text(form, "tip", 600),
                "transit": _text(form, "transit", 500), "hours": _text(form, "hours", 200), "price": _text(form, "price", 200),
                "website": _url(form, "website"),
                "photo_credit": _text(form, "photo_credit", 120), "photo_license": _text(form, "photo_license", 60),
                "photo_source": _text(form, "photo_source", 300), "sort_order": _order(form, values["sort_order"]),
                "photo_path": values.get("photo_path"),
            }
            ctx.update(values=new, month_set=set(months), place_set=set(new["place_ids"].split(",")))
            ctx["en"] = en = i18n.read_en_form(form, "event")
            photo = form.get("photo")
            content = await photo.read() if getattr(photo, "filename", None) else None
            ext = storage.image_ext(content) if content else None
            error = ("행사 이름을 입력해주세요." if not new["name"]
                     else "캘린더에 보일 달을 하나 이상 골라주세요." if not months
                     else "날짜는 YYYY-MM-DD 형식으로 입력해주세요." if (start_raw and not start) or (end_raw and not end)
                     else "시작일과 종료일을 함께 입력하거나 둘 다 비워주세요." if bool(start) != bool(end)
                     else "종료일이 시작일보다 빨라요." if start and end and end < start
                     else "날짜가 없으면 예년 기준 시기를 적어주세요." if not start and not new["season"]
                     else "공식 사이트는 http:// 또는 https:// 로 시작하는 주소만 넣을 수 있어요." if form.get("website") and not new["website"]
                     else "사진은 JPG, PNG, WebP만 올릴 수 있어요." if content and not ext
                     else "사진이 너무 커요. 10MB까지 올릴 수 있어요." if content and len(content) > MAX_IMAGE_BYTES
                     else None)
            if error:
                ctx.update(flash=error, flash_type="error")
                return templates.TemplateResponse(request, "admin_event_form.html", ctx)
            old_photo = event["photo_path"] if event else None
            if content:
                new["photo_path"] = storage.save_photo(content, f"{uuid.uuid4().hex[:12]}{ext}", kind="events")
                if not form.get("photo_credit"):
                    new["photo_credit"], new["photo_license"], new["photo_source"] = "", "", ""
            elif form.get("remove_photo"):
                new["photo_path"] = None
                new["photo_credit"], new["photo_license"], new["photo_source"] = "", "", ""
            cols = events_data.COLS
            row = tuple(new[c] if new[c] != "" else None for c in cols)
            if event:
                conn.execute(f"UPDATE events SET {', '.join(c + '=?' for c in cols)} WHERE id=?", (*row, eid))
            else:
                eid = f"event_{uuid.uuid4().hex[:10]}"
                conn.execute(f"INSERT INTO events (id, {', '.join(cols)}) VALUES (?{',?' * len(cols)})", (eid, *row))
            i18n.set_texts(conn, "event", eid, "en", en)
            conn.commit()
            if old_photo and old_photo != new["photo_path"]:
                storage.delete_photo(old_photo)  # only removes uploads; bundled photos stay
            return RedirectResponse(url=f"{BASE}?msg=saved", status_code=303)
    finally:
        conn.close()
    return templates.TemplateResponse(request, "admin_event_form.html", ctx)


async def event_delete(request):
    user, deny = require_admin(request)
    if deny:
        return deny
    eid = request.path_params["eid"]
    conn = dbmod.get_conn()
    try:
        row = conn.execute("SELECT photo_path FROM events WHERE id=?", (eid,)).fetchone()
        conn.execute("DELETE FROM events WHERE id=?", (eid,))
        i18n.delete_texts(conn, "event", eid)
        conn.commit()
    finally:
        conn.close()
    if row:
        storage.delete_photo(row["photo_path"])
    return RedirectResponse(url=f"{BASE}?msg=deleted", status_code=303)


routes = [
    Route(BASE, overview, methods=["GET"]),
    Route(f"{BASE}/new", event_form, methods=["GET", "POST"]),
    Route(f"{BASE}/{{eid}}/edit", event_form, methods=["GET", "POST"]),
    Route(f"{BASE}/{{eid}}/delete", event_delete, methods=["POST"]),
]
