"""대표상품: 체코에서 사 갈 만한 상품을 종류별로 정리하고, 각 상품을 파는 프라하 현지 가게를 연결합니다.

아래 CATEGORIES / SHOPS는 처음 한 번만 DB(product_categories, products, shops, product_shops)에
넣는 초기 데이터입니다. 그 뒤로는 관리자 화면(/admin/products)에서 추가·수정·삭제한 내용이 DB에 남고,
서버를 다시 켜도 덮어쓰지 않습니다.

가게 좌표는 주소를 기준으로 한 대략적인 위치입니다. 화면에는 정확한 길찾기를 위해
가게 이름과 주소로 검색하는 구글 지도 링크를 함께 보여줍니다.
"""
import json
import pathlib

from . import db as dbmod

# Free-licence photos (Wikimedia Commons) shipped in the repo: app/static/products/*.jpg + credits
PHOTOS_FILE = pathlib.Path(__file__).resolve().parent / "product_photos.json"

SEED_VERSION = "2026-12-03.1"

# id: (이름, 지역, 주소, 위도, 경도, 메모)
SHOPS = {
    "moser": ("Moser", "구시가지 · 나 프르지코페", "Na Příkopě 12, 110 00 Praha 1", 50.0853, 14.4247,
              "1857년부터 이어온 체코 대표 크리스탈 브랜드의 매장. 가격대가 높은 대신 품질 보증서가 나와요."),
    "erpet": ("Erpet Bohemia Crystal", "구시가지 광장", "Staroměstské náměstí 27, 110 00 Praha 1", 50.0871, 14.4220,
              "구시가지 광장에 있는 큰 크리스탈·가넷 매장. 종류가 많아 한 번에 비교해 보기 좋아요."),
    "granat": ("Granát Turnov", "구시가지 · 들로우하 거리", "Dlouhá 28, 110 00 Praha 1", 50.0898, 14.4245,
               "체코 가넷을 직접 캐고 가공하는 협동조합의 직영점. 원산지 증명서를 받을 수 있어요."),
    "truhlar": ("Truhlář Marionety", "말라스트라나 · 카를교 옆", "U Lužického semináře 5, 118 00 Praha 1", 50.0866, 14.4097,
                "공방에서 직접 만든 나무 마리오네트 전문점. 카를교 말라스트라나 쪽 끝에서 가까워요."),
    "manufaktura": ("Manufaktura", "구시가지 · 멜란트리호바 거리", "Melantrichova 17, 110 00 Praha 1", 50.0862, 14.4208,
                    "체코 천연 화장품(맥주·와인·온천 성분)과 나무 장난감, 수공예품을 파는 체코 브랜드."),
    "botanicus": ("Botanicus", "구시가지 · 운겔트 안뜰", "Týn 3, 110 00 Praha 1", 50.0880, 14.4240,
                  "체코 농장에서 키운 허브로 만든 비누·오일·화장품 가게. 틴 성당 뒤 운겔트 안뜰에 있어요."),
    "absintherie": ("Absintherie", "구시가지 · 일스카 거리", "Jilská 7, 110 00 Praha 1", 50.0849, 14.4190,
                    "체코 압생트를 맛보고 살 수 있는 바 겸 가게."),
    "pivni_galerie": ("Pivní Galerie", "홀레쇼비체", "U Průhonu 9, 170 00 Praha 7", 50.1040, 14.4493,
                      "체코 소규모 양조장 병맥주를 수백 종 갖춘 맥주 전문점. 시내 중심에서는 조금 떨어져 있어요."),
    "albert_palladium": ("Albert 슈퍼마켓 (Palladium)", "공화국 광장 · 팔라디움 쇼핑몰", "náměstí Republiky 1, 110 00 Praha 1", 50.0893, 14.4290,
                         "팔라디움 쇼핑몰 지하의 대형 슈퍼마켓. 베헤로프카, 맥주, 온천 웨하스 같은 먹거리 기념품을 한 번에 사기 좋아요."),
    "kubista": ("Kubista", "구시가지 · 검은 성모의 집", "Ovocný trh 19, 110 00 Praha 1", 50.0870, 14.4263,
                "체코 큐비즘 건축 '검은 성모의 집' 1층의 디자인 숍. 큐비즘 도자기·유리·가구 복제품을 팔아요."),
}

# (id, 종류 이름, 소개, [(상품 id, 상품명, 현지 이름, 설명, 살 때 팁, [가게 id...])])
CATEGORIES = [
    ("crystal", "보헤미안 크리스탈·유리", "보헤미아 지방은 수백 년 전부터 유리 공예로 유명해요. 체코 여행 기념품 1순위.", [
        ("crystal_glass", "크리스탈 잔·화병", "Český křišťál",
         "맑고 무게감 있는 보헤미안 크리스탈. 와인잔, 디캔터, 화병이 인기예요.",
         "깨지기 쉬우니 매장에서 포장(뽁뽁이)을 꼭 부탁하고, 기내에 들고 타세요.",
         ["moser", "erpet"]),
    ]),
    ("garnet", "체코 가넷 주얼리", "체코 북부에서 나는 작고 진한 붉은 석류석(보헤미안 가넷)으로 만든 장신구예요.", [
        ("garnet_jewelry", "가넷 반지·귀걸이·목걸이", "Český granát",
         "19세기 유럽 귀족에게 사랑받은 진홍색 보석. 작은 알을 촘촘히 박은 전통 디자인이 특징이에요.",
         "관광지에는 유리 모조품도 있어요. 원산지 증명서(Certifikát)를 주는 곳에서 사세요.",
         ["granat", "erpet"]),
    ]),
    ("marionette", "마리오네트·나무 장난감", "체코는 인형극의 나라예요. 손으로 깎은 나무 인형과 장난감이 많아요.", [
        ("marionette", "마리오네트", "Marionety",
         "줄로 움직이는 나무 인형. 마녀, 기사, 광대 같은 전통 캐릭터가 많아요.",
         "공장에서 찍어낸 싼 인형과 공방 수제품은 가격·품질 차이가 커요. 얼굴 조각과 관절을 살펴보세요.",
         ["truhlar"]),
        ("wooden_toys", "나무 장난감", "Dřevěné hračky",
         "체코 전통 방식으로 만든 나무 블록·팽이·인형. 아이 선물로 좋아요.",
         None,
         ["manufaktura"]),
    ]),
    ("cosmetics", "천연 화장품", "맥주, 와인, 온천수, 허브처럼 체코다운 재료로 만든 화장품이에요.", [
        ("beer_cosmetics", "맥주·온천 성분 화장품", "Pivní kosmetika",
         "맥주 효모 샴푸, 와인 핸드크림, 카를로비바리 온천 소금 등. 가볍고 부피가 작아 선물용으로 인기예요.",
         "액체류는 기내 반입 용량(100ml)을 확인하세요.",
         ["manufaktura"]),
        ("herbal_cosmetics", "허브 비누·오일", "Bylinná kosmetika",
         "체코 농장에서 키운 라벤더·장미 등으로 만든 비누와 오일.",
         None,
         ["botanicus"]),
    ]),
    ("drinks", "술", "체코는 1인당 맥주 소비량 세계 1위예요. 맥주 말고도 독특한 술이 많아요.", [
        ("becherovka", "베헤로프카", "Becherovka",
         "카를로비바리에서 만든 허브 리큐어. 체코 사람들이 소화제처럼 마시는 '국민 술'이에요.",
         "공항 면세점보다 시내 슈퍼마켓이 보통 더 저렴해요.",
         ["albert_palladium"]),
        ("czech_beer", "체코 맥주", "České pivo",
         "필스너 우르켈, 코젤, 부드바르 같은 유명 맥주부터 소규모 양조장 맥주까지.",
         "병맥주는 깨지지 않게 옷 사이에 싸서 위탁 수하물로 보내세요.",
         ["pivni_galerie", "albert_palladium"]),
        ("absinthe", "압생트", "Absinth",
         "도수가 높은 녹색 허브 술. 체코는 압생트를 자유롭게 파는 몇 안 되는 나라였어요.",
         "도수가 70% 안팎이라 항공 위탁 규정(알코올 70% 이하)을 꼭 확인하세요.",
         ["absintherie"]),
    ]),
    ("snacks", "간식", "가볍게 나눠 줄 만한 체코 과자예요.", [
        ("spa_wafers", "온천 웨하스", "Lázeňské oplatky",
         "카를로비바리 온천 마을의 동그랗고 얇은 웨하스. 바닐라·초콜릿·헤이즐넛 맛이 있어요.",
         "부서지기 쉬우니 캐리어 위쪽에 넣으세요.",
         ["albert_palladium"]),
    ]),
    ("design", "체코 디자인 소품", "20세기 초 체코에서만 꽃핀 '큐비즘' 디자인을 담은 소품이에요.", [
        ("cubist_design", "큐비즘 도자기·유리 소품", "Kubistický design",
         "각진 기하학 무늬의 찻잔, 화병, 접시. 체코 큐비즘 디자이너 작품의 공식 복제품이에요.",
         None,
         ["kubista"]),
    ]),
]


def _meta(conn, key):
    row = conn.execute("SELECT value FROM site_meta WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def seed():
    """Fill the product tables the first time only; later the admin pages own the data. True when it wrote."""
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "products_seed_version"):
            return False
        for table in ("product_shops", "products", "product_categories", "shops"):
            conn.execute(f"DELETE FROM {table}")
        conn.executemany("INSERT INTO shops (id, name, area, address, lat, lng, note) VALUES (?,?,?,?,?,?,?)",
                         [(sid, *values) for sid, values in SHOPS.items()])
        cats, prods, links = [], [], []
        for ci, (cid, cname, intro, items) in enumerate(CATEGORIES):
            cats.append((cid, cname, intro, ci))
            for pi, (pid, name, local, desc, tip, shop_ids) in enumerate(items):
                prods.append((pid, cid, name, local, desc, tip, pi))
                links += [(pid, sid) for sid in shop_ids]
        conn.executemany("INSERT INTO product_categories (id, name, intro, sort_order) VALUES (?,?,?,?)", cats)
        conn.executemany("INSERT INTO products (id, category_id, name, name_local, description, tip, sort_order) VALUES (?,?,?,?,?,?,?)", prods)
        conn.executemany("INSERT INTO product_shops (product_id, shop_id) VALUES (?,?)", links)
        conn.execute("DELETE FROM site_meta WHERE key=?", ("products_seed_version",))
        conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", ("products_seed_version", SEED_VERSION))
        conn.commit()
        print(f"[products] seeded {len(cats)} categories, {len(prods)} products, {len(SHOPS)} shops", flush=True)
        return True
    finally:
        conn.close()


def seed_photos():
    """Once: give products that have no photos the bundled ones (admins can change them later). True when it wrote."""
    if not PHOTOS_FILE.exists():
        return False
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "product_photos_seeded"):
            return False
        photos = json.loads(PHOTOS_FILE.read_text(encoding="utf-8"))
        existing = {r["id"] for r in conn.execute("SELECT id FROM products").fetchall()}
        has_photos = {r["product_id"] for r in conn.execute("SELECT DISTINCT product_id FROM product_images").fetchall()}
        rows = []
        for pid, items in photos.items():
            if pid in existing and pid not in has_photos:
                rows += [(pid, f"/static/products/{it['file']}", i, it["credit"], it["license"], it.get("license_url", ""), it["source_url"])
                         for i, it in enumerate(items)]
        if rows:
            conn.executemany("INSERT INTO product_images (product_id, path, sort_order, credit, license, license_url, source_url) "
                             "VALUES (?,?,?,?,?,?,?)", rows)
        conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", ("product_photos_seeded", "1"))
        conn.commit()
        print(f"[products] added {len(rows)} bundled photos", flush=True)
        return True
    finally:
        conn.close()


def catalog():
    """Categories with their products, each product with the shops selling it (all from the DB)."""
    conn = dbmod.get_conn()
    try:
        cats = conn.execute("SELECT * FROM product_categories ORDER BY sort_order").fetchall()
        prods = conn.execute("SELECT * FROM products ORDER BY sort_order").fetchall()
        shops = {s["id"]: dict(s) for s in conn.execute("SELECT * FROM shops").fetchall()}
        links = conn.execute("SELECT product_id, shop_id FROM product_shops").fetchall()
        images = conn.execute("SELECT * FROM product_images ORDER BY sort_order, id").fetchall()
    finally:
        conn.close()
    shop_ids = {}
    for link in links:
        shop_ids.setdefault(link["product_id"], []).append(link["shop_id"])
    photos = {}
    for img in images:
        photos.setdefault(img["product_id"], []).append(dict(img))
    out = []
    for c in cats:
        items = []
        for p in prods:
            if p["category_id"] != c["id"]:
                continue
            item = dict(p)
            item["images"] = photos.get(p["id"], [])
            item["shops"] = sorted((shops[sid] for sid in shop_ids.get(p["id"], []) if sid in shops), key=lambda s: s["name"])
            items.append(item)
        out.append({**dict(c), "products": items})
    return out
