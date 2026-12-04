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

# 국제배송(한국으로 보내기) 정보: 상품 id → (가능 여부, 배송 방법, 예상 비용)
# 예상 비용은 체코→한국 국제특송(DHL Express) 참고 요금(가격 비교 사이트, 2026년 12월 기준)을
# 원화로 바꾼 대략값이에요. 환율은 2026년 11월에 확인한 일별 환율의 평균(1 Kč ≈ 60.4원)입니다.
SHIP_STATUSES = {"ok": "국제배송 가능", "limited": "조건부 가능", "no": "배송 어려움"}
SHIPPING_AS_OF = "2026년 12월"
KRW_PER_CZK = 60.4
FX_PERIOD = "2026년 11월"
# 무게별 국제특송 참고 요금 (kg, Kč, 예시)
SHIP_RATES = [
    (2, 1650, "가넷 주얼리, 화장품 몇 개, 작은 나무 장난감"),
    (5, 2540, "크리스탈 잔 세트, 중간 크기 마리오네트"),
    (10, 3880, "큰 화병·디캔터, 큰 마리오네트"),
]

# 배송 방법 (상품마다 추천 방법을 골라 페이지 아래 사이트 목록으로 연결)
SHIP_WAYS = {"shop": "매장 해외배송", "post": "체코 우체국", "express": "국제특송", "luggage": "직접 들고 오기"}
# 상품 id → (추천 방법, 예상 상자 무게)
SHIP_DETAILS = {
    "crystal_glass": ("shop,express", "2~5kg"),
    "garnet_jewelry": ("luggage,express,post", "2kg 이하"),
    "marionette": ("shop,express", "5~10kg (부피무게)"),
    "wooden_toys": ("post,express", "2kg 안팎"),
    "beer_cosmetics": ("luggage,express", "2kg 안팎"),
    "herbal_cosmetics": ("post,express", "2kg 안팎"),
    "becherovka": ("luggage", ""),
    "czech_beer": ("luggage", ""),
    "absinthe": ("luggage", ""),
    "spa_wafers": ("luggage,post", "2kg 안팎"),
    "cubist_design": ("shop,express", "2~5kg"),
}
# 택배사·우체국·세관 사이트 (방법 코드 → [(이름, 설명, 주소)])
SHIP_SITES = {
    "post": [("Česká pošta · EMS 국제", "체코 우체국 국제 EMS 안내와 요금표", "https://www.ceskaposta.cz/en/sluzby/zasilky-zahranici/ostatni-zasilky/ems-do-zahranici")],
    "express": [("DHL Express (체코)", "온라인 견적·발송 예약, 가까운 DHL 서비스 포인트 찾기", "https://www.dhl.com/cz-en/home/express/shipping-and-tracking/shipping.html"),
                ("FedEx (체코)", "요금·배송 기간 조회, 계정 없이 발송", "https://www.fedex.com/en-cz/online/rating.html")],
}
CUSTOMS_SITE = ("관세청 해외직구 예상세액 조회", "보낸 물건에 붙을 관세·부가세를 미리 계산", "https://www.customs.go.kr/kcs/ad/tax/BuyTaxCalculation.do?mi=2853")
# 가게 공식 사이트 (처음 한 번만 넣고, 이후 관리자 화면에서 수정)
SHOP_WEBSITES = {
    "moser": "https://www.moser.com/en/",
    "granat": "https://granat.cz/en/",
    "manufaktura": "https://www.manufaktura.cz/",
    "botanicus": "https://www.botanicus.cz/",
}


def won(kc):
    """Koruna → won at the month's average rate, rounded to 1,000."""
    return round(kc * KRW_PER_CZK / 1000) * 1000
SHIPPING = {
    "crystal_glass": ("ok",
        "크리스탈 매장에 구매 후 해외배송을 해주는지 먼저 물어보세요. 직접 보낸다면 국제특송(DHL·UPS)이 안전해요. 파손주의 이중 포장과 보험 가입을 권해요.",
        "잔·화병 세트 상자 2~5kg 기준 약 100,000~153,000원 (1,650~2,540 Kč, 특송, 보험·포장비 별도)"),
    "garnet_jewelry": ("ok",
        "작고 가벼워서 직접 들고 오는 게 가장 싸요. 보낸다면 물건값을 신고하고 보험이 되는 국제특송이나 우체국 등기 소포로 보내세요.",
        "작은 상자(2kg 이하) 약 100,000원 (1,650 Kč, 특송)"),
    "marionette": ("ok",
        "큰 인형은 실제 무게보다 상자 크기(부피무게)로 요금이 정해져요. 공방에 단단한 상자 포장을 부탁하고 국제특송으로 보내세요.",
        "중간 크기 인형 상자 약 153,000원(2,540 Kč) 안팎, 큰 인형은 234,000원(3,880 Kč) 이상 (특송 5~10kg 요금 기준)"),
    "wooden_toys": ("ok",
        "가볍고 잘 깨지지 않아 체코 우체국(Česká pošta) 국제소포로 보내도 무난해요. 빨리 받고 싶으면 국제특송.",
        "특송 2kg 약 100,000원 (1,650 Kč) · 우체국 소포는 보통 이보다 저렴해요 (창구에서 확인)"),
    "beer_cosmetics": ("limited",
        "액체·스프레이 제품은 택배사마다 접수를 제한하는 경우가 많아요. 크림·고체 비누 위주로 보내고, 액체류는 위탁 수하물에 넣어 오세요.",
        "특송 2kg 약 100,000원 (1,650 Kč)"),
    "herbal_cosmetics": ("limited",
        "고체 비누는 보내기 쉽지만 오일 같은 액체는 택배사 접수 제한이 있을 수 있어요. 보내기 전에 택배사에 물어보세요.",
        "특송 2kg 약 100,000원 (1,650 Kč)"),
    "becherovka": ("no",
        "개인이 술을 국제우편·특송으로 보내는 건 대부분 받아주지 않아요. 위탁 수하물로 가져오세요. 한국 입국 시 술은 2병(합계 2L, US$400 이하)까지 면세예요.",
        "배송 대신 위탁 수하물 (추가 비용 없음, 수하물 무게 한도 안에서)"),
    "czech_beer": ("no",
        "맥주도 개인 국제배송은 거의 받아주지 않아요. 옷 사이에 싸서 위탁 수하물로 가져오세요. 한국 면세는 술 2병(합계 2L, US$400 이하)까지예요.",
        "배송 대신 위탁 수하물"),
    "absinthe": ("no",
        "술이라 국제배송이 어렵고, 도수 70%가 넘는 술은 비행기 위탁 수하물로도 실을 수 없어요. 병에 적힌 도수를 꼭 확인하세요.",
        "배송 대신 위탁 수하물 (도수 70% 이하만)"),
    "spa_wafers": ("limited",
        "보낼 수는 있지만 배송비가 물건값보다 훨씬 비싸요. 캐리어 위쪽에 넣어 오는 걸 추천해요.",
        "특송 2kg 약 100,000원 (1,650 Kč, 웨하스 값의 몇 배)"),
    "cubist_design": ("ok",
        "도자기·유리라 파손주의 포장이 꼭 필요해요. 매장에 해외배송이 되는지 물어보고, 안 되면 국제특송으로 보내세요.",
        "상자 2~5kg 기준 약 100,000~153,000원 (1,650~2,540 Kč, 특송, 보험·포장비 별도)"),
}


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


def seed_shipping():
    """Once: fill shipping info for products that have none (admins can change it later). True when it wrote."""
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "product_shipping_seeded"):
            return False
        n = 0
        for pid, (status, method, cost) in SHIPPING.items():
            row = conn.execute("SELECT ship_status, ship_method, ship_cost FROM products WHERE id=?", (pid,)).fetchone()
            if row and not (row["ship_status"] or row["ship_method"] or row["ship_cost"]):
                conn.execute("UPDATE products SET ship_status=?, ship_method=?, ship_cost=? WHERE id=?", (status, method, cost, pid))
                n += 1
        conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", ("product_shipping_seeded", "1"))
        conn.commit()
        print(f"[products] added shipping info to {n} products", flush=True)
        return True
    finally:
        conn.close()


def seed_shipping_details():
    """Once: recommended shipping ways and box weight for products, and shop websites (only where empty)."""
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "product_shipping_details_seeded"):
            return False
        n = 0
        for pid, (ways, weight) in SHIP_DETAILS.items():
            row = conn.execute("SELECT ship_ways, ship_weight FROM products WHERE id=?", (pid,)).fetchone()
            if row and not (row["ship_ways"] or row["ship_weight"]):
                conn.execute("UPDATE products SET ship_ways=?, ship_weight=? WHERE id=?", (ways, weight or None, pid))
                n += 1
        for sid, url in SHOP_WEBSITES.items():
            conn.execute("UPDATE shops SET website=? WHERE id=? AND (website IS NULL OR website='')", (url, sid))
        conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", ("product_shipping_details_seeded", "1"))
        conn.commit()
        print(f"[products] added shipping ways to {n} products", flush=True)
        return True
    finally:
        conn.close()


def ways_of(product):
    return [w for w in (product.get("ship_ways") or "").split(",") if w in SHIP_WAYS]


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
