"""DB access layer. DATABASE_URL이 있으면 PostgreSQL(배포용, 예: Neon 무료 DB),
없으면 로컬 SQLite 파일을 씁니다. 라우터 코드는 두 경우 모두 `?` 자리표시자와
row["컬럼"] 접근을 그대로 사용합니다."""
import os
import sqlite3
import pathlib
import datetime

DATABASE_URL = os.environ.get("DATABASE_URL")

DB_PATH = pathlib.Path(__file__).resolve().parent.parent / "data" / "app.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    salt TEXT NOT NULL,
    nickname TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS places (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    description TEXT,
    photo_path TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS place_reviews (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    place_id INTEGER NOT NULL REFERENCES places(id),
    user_id INTEGER NOT NULL REFERENCES users(id),
    rating INTEGER NOT NULL CHECK(rating BETWEEN 1 AND 5),
    comment TEXT,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS favorites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL REFERENCES users(id),
    place_id INTEGER NOT NULL REFERENCES places(id),
    created_at TEXT NOT NULL,
    UNIQUE(user_id, place_id)
);

-- 여행준비 체크리스트: 로그인한 사람이 체크한 준비물 (비로그인은 브라우저에만 저장)
CREATE TABLE IF NOT EXISTS user_checklist (
    user_id INTEGER NOT NULL REFERENCES users(id),
    item_id TEXT NOT NULL,
    PRIMARY KEY (user_id, item_id)
);

-- Tram/metro lines imported from app/static/data/trams.json (PID GTFS, refreshed weekly)
CREATE TABLE IF NOT EXISTS transit_routes (
    id TEXT PRIMARY KEY,
    mode TEXT NOT NULL,
    name TEXT NOT NULL,
    long_name TEXT,
    color TEXT NOT NULL,
    night INTEGER NOT NULL DEFAULT 0,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS transit_directions (
    route_id TEXT NOT NULL REFERENCES transit_routes(id),
    direction INTEGER NOT NULL,
    headsign TEXT NOT NULL,
    headsign_ko TEXT,
    path TEXT NOT NULL,
    PRIMARY KEY (route_id, direction)
);

CREATE TABLE IF NOT EXISTS transit_stops (
    route_id TEXT NOT NULL REFERENCES transit_routes(id),
    direction INTEGER NOT NULL,
    seq INTEGER NOT NULL,
    name TEXT NOT NULL,
    name_ko TEXT,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    search TEXT NOT NULL,
    PRIMARY KEY (route_id, direction, seq)
);

CREATE TABLE IF NOT EXISTS transit_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

-- 대표상품: 종류 > 상품 > 파는 가게 (상품과 가게는 여러 대 여러 관계)
CREATE TABLE IF NOT EXISTS product_categories (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    intro TEXT,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS products (
    id TEXT PRIMARY KEY,
    category_id TEXT NOT NULL REFERENCES product_categories(id),
    name TEXT NOT NULL,
    name_local TEXT,
    description TEXT,
    tip TEXT,
    sort_order INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS product_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id TEXT NOT NULL REFERENCES products(id),
    path TEXT NOT NULL,
    sort_order INTEGER NOT NULL,
    credit TEXT,
    license TEXT,
    license_url TEXT,
    source_url TEXT
);

CREATE TABLE IF NOT EXISTS shops (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    area TEXT,
    address TEXT NOT NULL,
    lat REAL NOT NULL,
    lng REAL NOT NULL,
    note TEXT
);

CREATE TABLE IF NOT EXISTS product_shops (
    product_id TEXT NOT NULL REFERENCES products(id),
    shop_id TEXT NOT NULL REFERENCES shops(id),
    PRIMARY KEY (product_id, shop_id)
);

-- 추천관광지: 유적지·촬영지·명소·쇼핑 (카테고리마다 최대 10곳, 대표 사진 1장)
CREATE TABLE IF NOT EXISTS attractions (
    id TEXT PRIMARY KEY,
    category TEXT NOT NULL,
    name TEXT NOT NULL,
    name_local TEXT,
    description TEXT,
    transit TEXT,
    hours TEXT,
    rating REAL,
    address TEXT,
    photo_path TEXT,
    photo_credit TEXT,
    photo_license TEXT,
    photo_source TEXT,
    sort_order INTEGER NOT NULL
);

-- 시즌 행사·축제 (추천관광지 화면의 행사·축제 탭). 날짜는 YYYY-MM-DD 문자열, months는 "11,12,1"
CREATE TABLE IF NOT EXISTS events (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    name_local TEXT,
    emoji TEXT,
    months TEXT,
    start_date TEXT,
    end_date TEXT,
    season TEXT,
    venue TEXT,
    address TEXT,
    place_ids TEXT,
    description TEXT,
    tip TEXT,
    transit TEXT,
    hours TEXT,
    price TEXT,
    website TEXT,
    photo_path TEXT,
    photo_credit TEXT,
    photo_license TEXT,
    photo_source TEXT,
    sort_order INTEGER NOT NULL
);

-- Translations of DB content (attractions, products, shops, ...) per language
CREATE TABLE IF NOT EXISTS i18n_text (
    entity TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    field TEXT NOT NULL,
    lang TEXT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (entity, entity_id, field, lang)
);

CREATE TABLE IF NOT EXISTS site_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS inquiries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL,
    message TEXT NOT NULL,
    created_at TEXT NOT NULL,
    email_sent INTEGER NOT NULL DEFAULT 0
);
"""


class _PgConn:
    """Wraps a psycopg connection so callers can keep sqlite-style `?` placeholders."""

    def __init__(self):
        import psycopg
        from psycopg.rows import dict_row
        self._conn = psycopg.connect(DATABASE_URL, row_factory=dict_row)

    def execute(self, sql, params=()):
        return self._conn.execute(sql.replace("?", "%s"), params)

    def executemany(self, sql, rows):
        # psycopg pipelines executemany, so bulk imports to a remote DB stay fast
        with self._conn.cursor() as cur:
            cur.executemany(sql.replace("?", "%s"), rows)

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()


def get_conn():
    if DATABASE_URL:
        return _PgConn()
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_conn()
    if DATABASE_URL:
        schema = (SCHEMA.replace("INTEGER PRIMARY KEY AUTOINCREMENT", "SERIAL PRIMARY KEY")
                  .replace(" REAL ", " DOUBLE PRECISION "))
        for stmt in schema.split(";"):
            if stmt.strip():
                conn.execute(stmt)
    else:
        conn.executescript(SCHEMA)
    # Columns added after a table already existed in production (CREATE TABLE IF NOT EXISTS skips them)
    for table, column in ADDED_COLUMNS:
        if column not in _columns(conn, table):
            conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} TEXT")
    conn.commit()
    conn.close()


ADDED_COLUMNS = [
    ("product_images", "credit"), ("product_images", "license"),
    ("product_images", "license_url"), ("product_images", "source_url"),
    ("products", "ship_status"), ("products", "ship_method"), ("products", "ship_cost"),
    ("products", "ship_ways"), ("products", "ship_weight"), ("shops", "website"),
    ("attractions", "price"), ("attractions", "visitor_pass"), ("attractions", "lat"), ("attractions", "lng"),
]


def _columns(conn, table):
    if DATABASE_URL:
        rows = conn.execute("SELECT column_name FROM information_schema.columns WHERE table_name=?", (table,)).fetchall()
        return {r["column_name"] for r in rows}
    return {r["name"] for r in conn.execute(f"PRAGMA table_info({table})").fetchall()}


def now() -> str:
    return datetime.datetime.utcnow().isoformat(timespec="seconds")
