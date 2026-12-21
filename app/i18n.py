"""다국어(한국어·영어). 화면 문구는 한국어 문장을 키로 쓰는 번역 사전(app/locales/<lang>.json)에서 찾고,
없으면 한국어 그대로 보여줍니다. 언어는 메뉴에서 고른 쿠키(lang)를 따르고, 없으면 한국어입니다.

- 템플릿: {{ _("여행일지") }}, 값이 들어가는 문장은 {{ _("{n}곳", n=3) }} (사전에도 "{n}곳": "{n} places")
- 파이썬: tr(request, "...")
- JS: base.html이 window.I18N(app/locales/<lang>_js.json)을 넣고, 각 스크립트가 T("...")로 찾습니다.
- DB 내용(관광지·상품 등)의 번역은 i18n_text 테이블에 있고 localize_rows()로 바꿔 끼웁니다.
"""
import json
import pathlib
from urllib.parse import urlsplit

from starlette.responses import RedirectResponse
from starlette.routing import Route

from . import db as dbmod

LANGS = {"ko": "한국어", "en": "English"}
DEFAULT_LANG = "ko"
COOKIE = "lang"
LOCALES = pathlib.Path(__file__).resolve().parent / "locales"


def _load(name):
    path = LOCALES / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


CATALOG = {lang: _load(f"{lang}.json") for lang in LANGS if lang != DEFAULT_LANG}
JS_CATALOG = {lang: _load(f"{lang}_js.json") for lang in LANGS if lang != DEFAULT_LANG}


def t(text, lang, **values):
    out = CATALOG.get(lang, {}).get(text, text) if lang != DEFAULT_LANG else text
    return out.format(**values) if values else out


def tr(request, text, **values):
    return t(text, lang_of(request), **values)


def lang_of(request):
    return getattr(request.state, "lang", DEFAULT_LANG)


def pick_lang(cookie_value, accept_language=None):
    """The language chosen with the menu switch, else Korean (the browser's language is not used)."""
    return cookie_value if cookie_value in LANGS else DEFAULT_LANG


def localize(obj, lang):
    """Deep copy of nested dicts/lists/tuples with every string swapped for its translation (journal data)."""
    if lang == DEFAULT_LANG:
        return obj
    table = CATALOG.get(lang, {})
    def walk(o):
        if isinstance(o, str):
            return table.get(o, o)
        if isinstance(o, dict):
            return {k: walk(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return type(o)(walk(v) for v in o)
        return o
    return walk(obj)


class LangMiddleware:
    """Puts the visitor's language on request.state.lang (pure ASGI, so streaming responses are untouched)."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = {k.decode("latin-1"): v.decode("latin-1") for k, v in scope.get("headers", [])}
            cookie = ""
            for part in headers.get("cookie", "").split(";"):
                name, _, value = part.strip().partition("=")
                if name == COOKIE:
                    cookie = value
            scope.setdefault("state", {})["lang"] = pick_lang(cookie, headers.get("accept-language"))
        await self.app(scope, receive, send)


# ---------- DB content translations ----------

def localize_rows(rows, entity, fields, lang, key="id"):
    """Overwrite fields of dict rows with their stored translation (i18n_text) for lang; missing ones stay Korean."""
    if lang == DEFAULT_LANG or not rows:
        return rows
    conn = dbmod.get_conn()
    try:
        found = conn.execute("SELECT entity_id, field, value FROM i18n_text WHERE entity=? AND lang=?", (entity, lang)).fetchall()
    finally:
        conn.close()
    table = {(r["entity_id"], r["field"]): r["value"] for r in found}
    for row in rows:
        for f in fields:
            v = table.get((str(row[key]), f))
            if v:
                row[f] = v
    return rows


def get_texts(conn, entity, entity_id, lang):
    rows = conn.execute("SELECT field, value FROM i18n_text WHERE entity=? AND entity_id=? AND lang=?", (entity, str(entity_id), lang)).fetchall()
    return {r["field"]: r["value"] for r in rows}


def set_texts(conn, entity, entity_id, lang, values):
    """Replace stored translations for one record (empty values are removed)."""
    for field, value in values.items():
        conn.execute("DELETE FROM i18n_text WHERE entity=? AND entity_id=? AND field=? AND lang=?", (entity, str(entity_id), field, lang))
        if value:
            conn.execute("INSERT INTO i18n_text (entity, entity_id, field, lang, value) VALUES (?,?,?,?,?)",
                         (entity, str(entity_id), field, lang, value))


def delete_texts(conn, entity, entity_id):
    conn.execute("DELETE FROM i18n_text WHERE entity=? AND entity_id=?", (entity, str(entity_id)))


# English fields shown on the admin forms: (field, Korean label, max length, multi-line)
EN_FIELDS = {
    "attraction": [("name", "장소명", 80, False), ("description", "장소 설명", 1200, True),
                   ("transit", "교통정보", 500, True), ("hours", "운영시간", 300, False), ("price", "입장료 · 가격대", 300, False)],
    "product_category": [("name", "종류 이름", 60, False), ("intro", "소개", 500, True)],
    "product": [("name", "상품 이름", 80, False), ("description", "설명", 1000, True), ("tip", "살 때 팁", 500, True),
                ("ship_method", "배송 방법", 500, True), ("ship_cost", "예상 비용", 200, False),
                ("ship_weight", "예상 상자 무게", 60, False)],
    "shop": [("name", "가게 이름", 80, False), ("area", "지역", 80, False), ("note", "메모", 500, True)],
    "event": [("name", "행사 이름", 80, False), ("venue", "장소", 120, False), ("season", "예년 기준 시기", 120, False),
              ("description", "설명", 1200, True), ("tip", "가족 팁", 600, True), ("transit", "교통정보", 500, True),
              ("hours", "운영시간", 200, False), ("price", "입장료", 200, False)],
}


def read_en_form(form, entity):
    """{field: text} from the form's en_<field> inputs (empty means 'no translation, show Korean')."""
    return {f: (form.get(f"en_{f}") or "").strip()[:limit] for f, _, limit, _ in EN_FIELDS[entity]}


def en_form_context(conn, entity, entity_id):
    return {"en_fields": EN_FIELDS[entity], "en": get_texts(conn, entity, entity_id, "en") if entity_id else {}}


def seed_texts(entity, lang, translations):
    """Insert bundled translations {entity_id: {field: value}} that are not stored yet (admin edits are kept)."""
    conn = dbmod.get_conn()
    try:
        have = {(r["entity_id"], r["field"]) for r in
                conn.execute("SELECT entity_id, field FROM i18n_text WHERE entity=? AND lang=?", (entity, lang)).fetchall()}
        rows = [(entity, str(eid), f, lang, v) for eid, fields in translations.items() for f, v in fields.items()
                if v and (str(eid), f) not in have]
        if rows:
            conn.executemany("INSERT INTO i18n_text (entity, entity_id, field, lang, value) VALUES (?,?,?,?,?)", rows)
            conn.commit()
        return len(rows)
    finally:
        conn.close()


async def switch_lang(request):
    lang = request.path_params["lang"]
    nxt = request.query_params.get("next") or "/"
    parts = urlsplit(nxt)
    if parts.scheme or parts.netloc or not nxt.startswith("/") or nxt.startswith("//"):
        nxt = "/"  # only same-site paths
    resp = RedirectResponse(url=nxt, status_code=303)
    if lang in LANGS:
        resp.set_cookie(COOKIE, lang, max_age=60 * 60 * 24 * 365, samesite="lax")
    return resp


routes = [Route("/lang/{lang}", switch_lang, methods=["GET"])]
