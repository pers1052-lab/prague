"""첫 페이지 소개 카드에 넣을 실제 숫자와 대표 항목 (DB와 여행일지에서 바로 뽑아서 데이터가 바뀌면 함께 바뀝니다)."""
from . import db as dbmod
from .i18n import localize_rows
from .attractions_data import CATEGORIES as ATTRACTION_CATEGORIES, FOOD_CATEGORIES
from .food_data import DISHES
from .itinerary_data import COURSES
from .journal_data import DAYS


def _journal():
    segments = [b for d in DAYS for b in d["blocks"] if b["type"] == "segment"]
    photos = sum(1 + len(b["photos"]) for b in segments)
    clips = sum(1 for d in DAYS for b in d["blocks"] if b["type"] == "clip")
    return {"days": len(DAYS), "segments": len(segments), "photos": photos, "clips": clips}


def _rows(conn, sql, params=()):
    return [dict(r) for r in conn.execute(sql, params).fetchall()]


def stats(lang="ko"):
    out = {"journal": _journal(), "courses": [(c[0], c[1], c[2]) for c in COURSES], "food": None}
    conn = dbmod.get_conn()
    try:
        # Each block on its own, so one missing table never breaks the home page
        try:
            counts = {r["category"]: r["n"] for r in _rows(conn, "SELECT category, COUNT(*) AS n FROM attractions GROUP BY category")}
            top = localize_rows(_rows(conn, "SELECT id, name FROM attractions WHERE rating IS NOT NULL ORDER BY rating DESC, sort_order LIMIT 4"),
                                "attraction", ["name"], lang)
            out["food"] = {"places": sum(counts.get(cid, 0) for cid, _, _ in FOOD_CATEGORIES), "dishes": len(DISHES)}
            out["attractions"] = {
                "total": sum(counts.get(cid, 0) for cid, _, _ in ATTRACTION_CATEGORIES),
                "categories": [(cid, name, counts.get(cid, 0)) for cid, name, _ in ATTRACTION_CATEGORIES if counts.get(cid)],
                "top": [r["name"] for r in top],
            }
        except Exception:
            out["attractions"] = None
        try:
            routes = _rows(conn, "SELECT mode, night, COUNT(*) AS n FROM transit_routes GROUP BY mode, night")
            stops = _rows(conn, "SELECT COUNT(DISTINCT name) AS n FROM transit_stops")[0]["n"]
            tram = sum(r["n"] for r in routes if r["mode"] == "tram")
            out["transit"] = {"tram": tram, "night": sum(r["n"] for r in routes if r["mode"] == "tram" and r["night"]),
                              "metro": sum(r["n"] for r in routes if r["mode"] == "metro"), "stops": stops} if tram else None
        except Exception:
            out["transit"] = None
        try:
            cats = localize_rows(_rows(conn, "SELECT id, name FROM product_categories ORDER BY sort_order"), "product_category", ["name"], lang)
            out["products"] = {
                "categories": [r["name"] for r in cats],
                "products": _rows(conn, "SELECT COUNT(*) AS n FROM products")[0]["n"],
                "shops": _rows(conn, "SELECT COUNT(*) AS n FROM shops")[0]["n"],
                "photos": _rows(conn, "SELECT COUNT(*) AS n FROM product_images")[0]["n"],
            }
        except Exception:
            out["products"] = None
        try:
            out["places"] = {"places": _rows(conn, "SELECT COUNT(*) AS n FROM places")[0]["n"],
                             "reviews": _rows(conn, "SELECT COUNT(*) AS n FROM place_reviews")[0]["n"]}
        except Exception:
            out["places"] = None
    finally:
        conn.close()
    return out
