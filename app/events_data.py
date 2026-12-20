"""시즌 행사·축제 캘린더 (추천관광지 화면의 「행사·축제」 탭, 맨 위 배너, 관광지 카드 배지).

아래 EVENTS는 처음 한 번만 DB(events)에 넣는 초기 데이터입니다. 그 뒤로는 관리자 화면
(/admin/events)에서 고친 내용이 남습니다.

날짜는 두 가지로 저장합니다.
- start_date / end_date: 다음(또는 지금 진행 중인) 회차의 확정 날짜 (YYYY-MM-DD). 모르면 비워 둡니다.
- season: 예년 기준 시기 (예: "매년 11월 말 ~ 1월 6일"). 확정 날짜가 없거나 지났을 때 보여줍니다.
months는 월별 캘린더에서 이 행사가 보일 달(예: "11,12,1")입니다. 날짜 계산은 프라하 현지 날짜 기준입니다.
"""
import datetime
import json

from . import db as dbmod

try:
    from zoneinfo import ZoneInfo
    PRAGUE_TZ = ZoneInfo("Europe/Prague")
except Exception:  # no tz database: Central European Time without DST is close enough for dates
    PRAGUE_TZ = datetime.timezone(datetime.timedelta(hours=1))

BANNER_SOON_DAYS = 30  # next to events on now, banners also list ones starting within this many days
SOON_DAYS = 60  # attraction-card badges show "D-n" for events starting within this many days
PHOTO_PREFIX = "ev_"  # event photos share the attraction photo manifest; their ids start with this

COLS = ("name", "name_local", "emoji", "months", "start_date", "end_date", "season", "venue", "address",
        "place_ids", "description", "tip", "transit", "hours", "price", "website",
        "photo_path", "photo_credit", "photo_license", "photo_source", "sort_order")

# (fields...) in display order. Dates checked in Dec 2026 (prague.eu, festival sites, Czech news).
EVENTS = [
    {"id": "ev_christmas_markets", "emoji": "🎄", "name": "크리스마스 마켓", "name_local": "Vánoční trhy",
     "months": "11,12,1", "start_date": "2026-11-28", "end_date": "2027-01-06", "season": "매년 11월 말 ~ 1월 6일",
     "venue": "구시가지 광장 · 바츨라프 광장", "address": "Staroměstské náměstí, 110 00 Praha 1",
     "place_ids": "old_town_square,wenceslas_square",
     "description": "구시가지 광장 한가운데 커다란 크리스마스트리가 서고, 나무 오두막 상점에서 뜨르들로, 구운 햄, 따뜻한 와인(svařák)과 수공예 장식을 팔아요. 저녁마다 트리 조명이 켜지고 무대에서는 캐럴 공연이 열려요. 평화 광장(Náměstí Míru)과 공화국 광장의 작은 마켓은 12월 24일에 끝나요.",
     "tip": "저녁 5~8시가 가장 붐벼요. 아이와 함께라면 오전이나 이른 오후가 여유롭고, 아이용 따뜻한 펀치(dětský punč)를 찾아보세요. 사람이 많으니 소매치기를 조심하세요.",
     "transit": "지하철 A선 Staroměstská 역 또는 A·B선 Můstek 역에서 도보 5분",
     "hours": "매일 10:00–22:00", "price": "입장 무료 · 음식·기념품은 유료", "website": "https://www.prague.eu/en/whats-on/christmas-markets"},
    {"id": "ev_new_year", "emoji": "🥂", "name": "새해맞이 (실베스트르)", "name_local": "Silvestr",
     "months": "12,1", "start_date": "2026-12-31", "end_date": "2027-01-01", "season": "매년 12월 31일 밤",
     "venue": "구시가지 광장 · 블타바 강변", "address": "Staroměstské náměstí, 110 00 Praha 1",
     "place_ids": "old_town_square,vltava_cruise",
     "description": "12월 31일 밤 구시가지 광장에 무대가 서고 음악 공연과 함께 새해를 맞아요. 프라하시는 몇 년째 공식 불꽃놀이를 열지 않고, 도심 대부분 지역에서는 개인 폭죽도 금지돼 있어요. 강 위에서 새해를 맞는 블타바 강 크루즈도 인기예요.",
     "tip": "자정 무렵 광장과 카를교는 매우 붐비고 술 취한 사람도 많아요. 아이와 함께라면 미리 예약한 레스토랑이나 크루즈에서 맞는 걸 추천해요. 1월 1일에는 문을 닫는 가게가 많아요.",
     "transit": "지하철 A선 Staroměstská 역에서 도보 5분 (자정 전후로 지하철·트램이 매우 붐벼요)",
     "hours": "12월 31일 저녁 ~ 자정 넘어", "price": "광장은 무료 · 크루즈·공연은 유료", "website": "https://praha.eu/pyrotechnika_eng"},
    {"id": "ev_matejska", "emoji": "🎡", "name": "마테이 축제 놀이공원", "name_local": "Matějská pouť",
     "months": "2,3,4", "start_date": None, "end_date": None, "season": "매년 2월 말 ~ 4월 중순 (2026년은 2월 21일 ~ 4월 19일)",
     "venue": "프라하 전시장 (Výstaviště Praha, 홀레쇼비체)", "address": "Výstaviště 67, 170 00 Praha 7", "place_ids": "",
     "description": "16세기 말부터 이어져 온 체코에서 가장 오래되고 큰 이동 놀이공원이에요. 대관람차, 롤러코스터, 회전목마 같은 놀이기구 수십 대가 들어서고, 하트 모양 생강빵(perník)이 명물이에요.",
     "tip": "아이와 가기 가장 좋은 봄 행사예요. 주말 오후가 붐비니 평일이나 주말 이른 시간을 노리세요. 놀이기구는 기구마다 따로 표를 사요.",
     "transit": "트램 6·17번 Výstaviště 정류장 바로 앞 (지하철 C선 Nádraží Holešovice 역에서 도보 10분)",
     "hours": "매일 오후 ~ 밤 (요일마다 달라요)", "price": "입장 무료 · 놀이기구는 따로 요금", "website": "https://www.matejskapout.cz"},
    {"id": "ev_easter_markets", "emoji": "🐣", "name": "부활절 마켓", "name_local": "Velikonoční trhy",
     "months": "3,4", "start_date": "2027-03-13", "end_date": "2027-04-04", "season": "매년 부활절 전후 약 3주 (3월 중순 ~ 4월 초)",
     "venue": "구시가지 광장 · 바츨라프 광장", "address": "Staroměstské náměstí, 110 00 Praha 1",
     "place_ids": "old_town_square,wenceslas_square",
     "description": "구시가지 광장과 바츨라프 광장에 봄맞이 마켓이 열려요. 손으로 그린 부활절 달걀(kraslice), 버드나무 가지를 엮은 채찍(pomlázka), 양 모양 케이크(beránek) 같은 체코 부활절 전통 물건을 볼 수 있어요. 2027년 부활절 일요일은 3월 28일이에요.",
     "tip": "아이와 함께 달걀 그리기 같은 체험 부스를 찾아보세요. 부활절 금요일과 월요일(2027년 3월 26일·29일)은 공휴일이라 문을 닫는 가게가 많아요.",
     "transit": "지하철 A선 Staroměstská 역 또는 A·B선 Můstek 역에서 도보 5분",
     "hours": "매일 10:00–22:00", "price": "입장 무료", "website": "https://www.prague.eu/en/easter"},
    {"id": "ev_witches_night", "emoji": "🔥", "name": "마녀의 밤", "name_local": "Pálení čarodějnic",
     "months": "4", "start_date": "2027-04-30", "end_date": "2027-04-30", "season": "매년 4월 30일 저녁",
     "venue": "프라하 곳곳의 공원과 마을 광장", "address": "Praha", "place_ids": "",
     "description": "겨울을 보내고 봄을 맞는 체코 전통 행사예요. 4월 30일 저녁 공원과 마을마다 모닥불을 피우고 짚으로 만든 마녀 인형을 태우며 소시지를 구워 먹어요. 마녀 옷을 입고 오는 아이들도 많아요.",
     "tip": "가족 단위 행사가 많아 아이와 가기 좋아요. 장소마다 규모가 달라 그해 행사 목록(prague.eu)에서 가까운 곳을 찾아보세요. 다음 날 5월 1일에는 페트린 언덕 꽃나무 아래에서 연인들이 입을 맞추는 풍습도 있어요.",
     "transit": "장소마다 달라요", "hours": "4월 30일 저녁 ~ 밤", "price": "대부분 무료", "website": "https://www.prague.eu"},
    {"id": "ev_prague_spring", "emoji": "🎻", "name": "프라하의 봄 국제음악축제", "name_local": "Pražské jaro",
     "months": "5,6", "start_date": "2027-05-12", "end_date": "2027-06-02", "season": "매년 5월 12일 ~ 6월 초",
     "venue": "시민회관 스메타나 홀 · 루돌피눔 등", "address": "Náměstí Republiky 5, 110 00 Praha 1",
     "place_ids": "municipal_house",
     "description": "1946년에 시작한 체코 최고의 클래식 음악 축제예요. 스메타나가 세상을 떠난 5월 12일, 시민회관 스메타나 홀에서 그의 교향시 〈나의 조국〉으로 막을 올려요. 2027년은 베토벤 서거 200주년을 기념하는 프로그램으로 꾸며져요.",
     "tip": "인기 공연은 일찍 매진되니 공식 사이트에서 미리 예매하세요. 공연마다 관람 연령 제한이 있을 수 있으니 아이와 함께라면 확인하세요.",
     "transit": "지하철 B선 Náměstí Republiky 역 바로 앞 (시민회관)",
     "hours": "공연마다 달라요 (보통 저녁)", "price": "공연마다 유료 (예매 필요)", "website": "https://festival.cz"},
    {"id": "ev_museum_night", "emoji": "🏛️", "name": "프라하 박물관의 밤", "name_local": "Pražská muzejní noc",
     "months": "6", "start_date": None, "end_date": None, "season": "매년 6월 중순 토요일 저녁 (2026년은 6월 13일)",
     "venue": "국립 박물관 등 프라하 박물관·갤러리 60여 곳", "address": "Václavské náměstí 68, 110 00 Praha 1",
     "place_ids": "national_museum",
     "description": "1년에 하루, 프라하의 박물관·갤러리 60여 곳이 저녁 7시부터 자정 넘어까지 무료로 문을 여는 날이에요. 국립 박물관은 물론 평소 들어가기 어려운 건물도 공개되고, 박물관 사이를 잇는 무료 셔틀버스가 다녀요.",
     "tip": "인기 박물관은 줄이 길어요. 공식 사이트에서 가고 싶은 곳 2~3곳을 미리 정하고, 아이와 함께라면 초저녁에 시작하세요.",
     "transit": "지하철 A·C선 Muzeum 역 바로 앞 (국립 박물관 기준)",
     "hours": "토요일 19:00 ~ 새벽 1시 무렵", "price": "무료", "website": "https://www.prazskamuzejninoc.cz"},
    {"id": "ev_five_petalled_rose", "emoji": "🌹", "name": "다섯 꽃잎 장미 축제", "name_local": "Slavnosti pětilisté růže",
     "months": "6", "start_date": "2027-06-18", "end_date": "2027-06-20", "season": "매년 6월 셋째 주말",
     "venue": "체스키 크룸로프 구시가지", "address": "náměstí Svornosti, 381 01 Český Krumlov",
     "place_ids": "cesky_krumlov",
     "description": "체스키 크룸로프 전체가 르네상스 시대로 돌아가는 축제예요. 로젠베르크 가문을 상징하는 다섯 꽃잎 장미 깃발 아래 중세 의상을 입은 행렬, 기사 마상 시합, 불 쇼, 옛 장터가 펼쳐져요.",
     "tip": "축제 기간에는 구시가지 입장이 유료라 입장권을 미리 사두면 편해요. 숙소가 빨리 차니 1박할 생각이면 일찍 예약하세요.",
     "transit": "프라하에서 버스(RegioJet·FlixBus)로 약 3시간, 또는 기차로 약 3~4시간 (České Budějovice 환승)",
     "hours": "금~일, 낮부터 밤까지", "price": "구시가지 입장권 유료", "website": "https://www.slavnostipetilisteruze.cz/en/"},
    {"id": "ev_kviff", "emoji": "🎬", "name": "카를로비 바리 국제영화제", "name_local": "MFF Karlovy Vary",
     "months": "7", "start_date": "2027-07-02", "end_date": "2027-07-10", "season": "매년 7월 초 9일간",
     "venue": "카를로비 바리 호텔 테르말 · 그랜드호텔 풉", "address": "I. P. Pavlova 2, 360 01 Karlovy Vary",
     "place_ids": "grandhotel_pupp",
     "description": "1946년에 시작한 중부 유럽 최대 영화제예요. 레드카펫이 깔리는 호텔 테르말과 스타들이 묵는 그랜드호텔 풉 주변으로 세계 영화인이 모이고, 온천 도시 전체가 축제 분위기에 들떠요. 2027년은 제61회예요.",
     "tip": "영화를 보지 않아도 온천 콜로나다 산책과 레드카펫 구경만으로 즐거워요. 이 기간에는 숙박비가 크게 오르니 당일치기도 고려해 보세요.",
     "transit": "프라하 플로렌츠 버스터미널에서 버스로 약 2시간",
     "hours": "축제 기간 아침 ~ 밤", "price": "상영마다 유료 · 거리 행사는 무료", "website": "https://www.kviff.com"},
    {"id": "ev_letni_letna", "emoji": "🎪", "name": "레트니 레트나 서커스 축제", "name_local": "Letní Letná",
     "months": "8", "start_date": None, "end_date": None, "season": "매년 8월 중순 ~ 말 (2026년은 8월 12일 ~ 31일)",
     "venue": "레트나 공원", "address": "Letenské sady, 170 00 Praha 7", "place_ids": "letna",
     "description": "레트나 공원에 서커스 텐트가 여러 동 들어서는 국제 현대 서커스·연극 축제예요. 곡예, 공중 묘기, 거리 공연이 펼쳐지고 아이를 위한 공연과 놀이 공간도 있어요.",
     "tip": "아이용 공연은 일찍 매진될 수 있으니 미리 예매하세요. 공연 뒤에는 메트로놈 앞 전망대에서 프라하 야경을 볼 수 있어요.",
     "transit": "트램 17번 Čechův most 정류장에서 계단으로 도보 10분",
     "hours": "공연마다 달라요", "price": "공연은 유료 · 공원 프로그램 일부 무료", "website": "https://www.letniletna.cz"},
    {"id": "ev_signal", "emoji": "💡", "name": "시그널 빛 축제", "name_local": "Signal Festival",
     "months": "10", "start_date": None, "end_date": None, "season": "매년 10월 중순 4일간 (2026년은 10월 15일 ~ 18일)",
     "venue": "프라하 구시가지·도심 곳곳", "address": "Praha 1", "place_ids": "",
     "description": "성당과 건물 벽에 영상을 비추는 프로젝션 매핑과 빛 설치 작품이 도심 곳곳에 펼쳐지는 축제예요. 2013년에 시작해 해마다 수십만 명이 찾는 프라하의 대표 가을 행사가 됐어요.",
     "tip": "공식 사이트에서 작품 동선을 확인하고 걸어서 둘러보세요. 해가 진 직후가 덜 붐벼요.",
     "transit": "지하철 A선 Staroměstská·Můstek 역 주변에서 시작하면 편해요",
     "hours": "저녁 ~ 밤", "price": "야외 작품 대부분 무료 · 일부 유료 구역", "website": "https://www.signalfestival.com"},
]


def today():
    """Today's date in Prague."""
    return datetime.datetime.now(PRAGUE_TZ).date()


def parse_date(value):
    try:
        return datetime.date.fromisoformat((value or "").strip())
    except ValueError:
        return None


def parse_months(value):
    out = []
    for part in (value or "").replace(" ", "").split(","):
        if part.isdigit() and 1 <= int(part) <= 12 and int(part) not in out:
            out.append(int(part))
    return out


def date_range(start, end):
    """'2026.11.28 – 2027.1.6', or one date when they are the same day."""
    def f(d):
        return f"{d.year}.{d.month}.{d.day}"
    if not start or not end:
        return ""
    return f(start) if start == end else f"{f(start)} – {f(end)}"


def status(ev, on=None):
    """('live', days left) | ('soon', days until start) | ('tba', None) for the event dict."""
    on = on or today()
    start, end = parse_date(ev.get("start_date")), parse_date(ev.get("end_date"))
    if start and end and on <= end:
        return ("live", (end - on).days) if on >= start else ("soon", (start - on).days)
    return ("tba", None)


def _meta(conn, key):
    row = conn.execute("SELECT value FROM site_meta WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def _set_meta(conn, key, value):
    conn.execute("DELETE FROM site_meta WHERE key=?", (key,))
    conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", (key, value))


def seed():
    """Fill the events table the first time only. True when it wrote."""
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "events_seeded"):
            return False
        rows = []
        for i, ev in enumerate(EVENTS):
            vals = {**{c: None for c in COLS}, **ev, "sort_order": i}
            rows.append((ev["id"], *[vals[c] if vals[c] != "" else None for c in COLS]))
        conn.executemany(f"INSERT INTO events (id, {', '.join(COLS)}) VALUES (?{',?' * len(COLS)})", rows)
        _set_meta(conn, "events_seeded", "1")
        conn.commit()
        print(f"[events] seeded {len(rows)} events", flush=True)
        return True
    finally:
        conn.close()


def fill_photos():
    """Give events without a photo their bundled Commons photo, once per event (admin changes are kept)."""
    from .attractions_data import PHOTOS_FILE
    if not PHOTOS_FILE.exists():
        return 0
    manifest = json.loads(PHOTOS_FILE.read_text(encoding="utf-8"))
    conn = dbmod.get_conn()
    try:
        done = set(json.loads(_meta(conn, "event_photos_filled") or "[]"))
        count = 0
        for pid, it in manifest.items():
            if not pid.startswith(PHOTO_PREFIX) or pid in done:
                continue
            row = conn.execute("SELECT photo_path FROM events WHERE id=?", (pid,)).fetchone()
            if row and not row["photo_path"]:
                conn.execute("UPDATE events SET photo_path=?, photo_credit=?, photo_license=?, photo_source=? WHERE id=?",
                             (f"/static/attractions/{it['file']}", it["credit"], it["license"], it["source_url"], pid))
                count += 1
            done.add(pid)
        _set_meta(conn, "event_photos_filled", json.dumps(sorted(done)))
        conn.commit()
        if count:
            print(f"[events] added {count} bundled photos", flush=True)
        return count
    finally:
        conn.close()


def all_events():
    conn = dbmod.get_conn()
    try:
        return [dict(r) for r in conn.execute("SELECT * FROM events ORDER BY sort_order, name").fetchall()]
    finally:
        conn.close()


EVENT_FIELDS = ["name", "venue", "season", "description", "tip", "transit", "hours", "price"]


def view(lang, on=None, places_by_id=None):
    """(events with display fields, banner) for the attractions page and the home page.

    places_by_id: {attraction id: place dict} to link events to attraction cards and borrow their photo;
    loaded from the DB when not given."""
    from .i18n import localize_rows
    on = on or today()
    if places_by_id is None:
        conn = dbmod.get_conn()
        try:
            places_by_id = {r["id"]: dict(r) for r in conn.execute(
                "SELECT id, name, photo_path, photo_credit, photo_license, photo_source FROM attractions").fetchall()}
        finally:
            conn.close()
        localize_rows(list(places_by_id.values()), "attraction", ["name"], lang)
    events = localize_rows(all_events(), "event", EVENT_FIELDS, lang)
    for ev in events:
        ev["state"], ev["days"] = status(ev, on)
        start, end = parse_date(ev["start_date"]), parse_date(ev["end_date"])
        ev["range"] = date_range(start, end) if ev["state"] != "tba" else ""
        ev["start"] = start
        ev["month_list"] = parse_months(ev["months"])
        ev["places"] = [places_by_id[pid] for pid in (ev["place_ids"] or "").split(",") if pid in places_by_id]
        if not ev["photo_path"]:  # borrow the photo of the first linked attraction
            for p in ev["places"]:
                if p["photo_path"]:
                    ev.update(photo_path=p["photo_path"], photo_credit=p["photo_credit"],
                              photo_license=p["photo_license"], photo_source=p["photo_source"])
                    break
    live = [e for e in events if e["state"] == "live"]
    upcoming = sorted((e for e in events if e["state"] == "soon"), key=lambda e: e["start"])
    near = [e for e in upcoming if e["days"] <= BANNER_SOON_DAYS]
    if live:  # what is on now, plus anything starting within a few weeks
        banner = {"kind": "live", "events": live + near, "mixed": bool(near)}
    else:
        banner = {"kind": "soon", "events": upcoming[:3], "mixed": False}
    return events, banner
