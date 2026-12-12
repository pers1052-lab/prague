"""추천관광지: 유적지·촬영지·명소·쇼핑으로 나눈 프라하(와 근교) 추천 장소.

아래 PLACES는 처음 한 번만 DB(attractions)에 넣는 초기 데이터입니다. 그 뒤로는 관리자 화면
(/admin/attractions)에서 고친 내용이 남습니다. 평점은 '가족 추천 평점'(5점 만점)이고,
운영시간은 계절·행사에 따라 바뀌므로 화면에 '방문 전 확인' 안내를 함께 보여줍니다.

대표 사진은 가족이 직접 찍은 여행일지 사진을 먼저 쓰고, 없는 곳은 Wikimedia Commons의
자유 이용 사진(app/static/attractions/, 출처는 app/attraction_photos.json)을 씁니다.
"""
import json
import pathlib

from . import db as dbmod

CATEGORIES = [
    ("heritage", "유적지", "천 년 역사를 품은 성, 성당, 다리와 옛 거리"),
    ("filming", "촬영지", "영화·드라마에 나온 장소를 직접 걸어보세요"),
    ("sights", "명소", "전망대, 공원, 랜드마크처럼 꼭 들러볼 만한 곳"),
    ("shopping", "쇼핑", "쇼핑 거리, 쇼핑몰, 시장"),
]
CATEGORY_NAMES = {cid: name for cid, name, _ in CATEGORIES}
MAX_PER_CATEGORY = 10

FAMILY_CREDIT = ("프라하 가족여행 여행일지", "", "/journal")
PHOTOS_FILE = pathlib.Path(__file__).resolve().parent / "attraction_photos.json"


def J(name):
    """A photo from the family's own journal."""
    return (f"/static/journal/media/{name}",) + FAMILY_CREDIT


# (id, 카테고리, 이름, 현지 이름, 설명, 교통, 운영시간, 평점, 주소, 사진 or None)
PLACES = [
    # ---------- 유적지 ----------
    ("prague_castle", "heritage", "프라하 성", "Pražský hrad",
     "9세기부터 이어진 세계 최대 규모의 고성 단지. 성 비투스 대성당, 구 왕궁, 황금소로(골든 레인)까지 한 번에 둘러볼 수 있어요. 성벽에서 내려다보는 시내 전망이 일품이에요.",
     "트램 22·23번 Pražský hrad 정류장에서 도보 5분 (또는 지하철 A선 Malostranská 역에서 언덕길 도보 15분)",
     "성 단지 06:00–22:00 · 내부 관람 09:00–17:00 (11~3월은 16:00까지)",
     4.9, "Hradčany, 119 08 Praha 1", J("08d1b57d8daf.jpg")),
    ("old_town_square", "heritage", "구시가지 광장 & 천문시계", "Staroměstské náměstí · Orloj",
     "프라하 여행의 중심. 1410년에 만든 천문시계는 매시 정각 열두 사도 인형이 움직여요. 틴 성모 교회와 성 미쿨라셰 성당이 광장을 둘러싸고 있어요.",
     "지하철 A선 Staroměstská 역 또는 A·B선 Můstek 역에서 도보 5분",
     "광장 24시간 · 천문시계 인형극 매시 정각 09:00–23:00 · 구시청사 탑 전망대 약 09:00–21:00",
     4.8, "Staroměstské náměstí, 110 00 Praha 1", J("55f3f2b4a5ea.jpg")),
    ("charles_bridge", "heritage", "카를교", "Karlův most",
     "1357년에 짓기 시작한 블타바 강의 돌다리. 30개의 성인 조각상이 늘어서 있고, 다리 위에서 바라보는 프라하 성이 아름다워요. 이른 아침이나 해 질 무렵이 덜 붐벼요.",
     "트램 2·17·18번 Karlovy lázně 정류장 또는 지하철 A선 Staroměstská 역에서 도보 5분",
     "다리 24시간 · 구시가 다리탑 전망대 약 10:00–22:00",
     4.8, "Karlův most, 110 00 Praha 1", J("fd0a54722c8b.jpg")),
    ("tyn_church", "heritage", "틴 성모 교회", "Kostel Matky Boží před Týnem",
     "구시가지 광장 동쪽에 솟은 80m 높이의 고딕 쌍탑 교회. 동화 속 성 같은 뾰족한 탑이 프라하의 상징 중 하나예요.",
     "지하철 A선 Staroměstská 역에서 도보 5분 (구시가지 광장 동쪽)",
     "대체로 화–일 낮 시간 개방, 월요일 휴무 · 미사 중에는 관람 제한",
     4.6, "Staroměstské náměstí, 110 00 Praha 1", J("6509b059d687.jpg")),
    ("strahov", "heritage", "스트라호프 수도원", "Strahovský klášter",
     "1143년에 세운 수도원. 천장화가 화려한 바로크 도서관(신학의 방·철학의 방)과 금장 장식의 성당이 볼거리예요. 프라하 성과 묶어서 가기 좋아요.",
     "트램 22·23번 Pohořelec 정류장에서 도보 5분",
     "도서관 09:00–12:00, 13:00–17:00",
     4.7, "Strahovské nádvoří 1/132, 118 00 Praha 1", J("f2d040856558.jpg")),
    ("vysehrad", "heritage", "비셰흐라드", "Vyšehrad",
     "프라하의 전설이 시작된 언덕 위 성채. 성 베드로·바오로 성당과 스메타나·드보르자크가 잠든 묘지가 있고, 성벽에서 블타바 강 전망이 좋아요. 관광객이 적어 조용히 산책하기 좋아요.",
     "지하철 C선 Vyšehrad 역에서 도보 10분",
     "성채 구역 상시 개방 · 성 베드로·바오로 성당 약 10:00–18:00",
     4.6, "V Pevnosti 159/5b, 128 00 Praha 2", None),
    ("josefov", "heritage", "유대인 지구", "Josefov",
     "유럽에서 가장 오래된 유대인 묘지와 여섯 개의 회당이 남아 있는 지역. 핀카스 회당의 희생자 이름 벽이 깊은 울림을 줘요.",
     "지하철 A선 Staroměstská 역에서 도보 5분",
     "유대인 박물관 약 09:00–18:00 (겨울 16:30까지) · 토요일과 유대교 명절 휴관",
     4.6, "Maiselova 15, 110 00 Praha 1", None),
    ("hluboka", "heritage", "흘루보카 성", "Zámek Hluboká",
     "하얀 네오고딕 외벽이 아름다운 '백조의 성'. 사냥 트로피 전시실과 스테인드글라스 계단창, 넓은 정원이 볼거리예요. 체스키 크룸로프 가는 길에 들르기 좋아요.",
     "체스키 부데요비체에서 버스 약 20분 (프라하에서 약 2시간 30분)",
     "4~10월 대체로 화–일 09:00–17:00 · 계절별로 다르니 방문 전 확인",
     4.7, "Zámek 142, 373 41 Hluboká nad Vltavou", J("4f9cba62725d.jpg")),
    ("sedlec", "heritage", "세들레츠 납골당 (쿠트나 호라)", "Kostnice Sedlec",
     "약 4만 명의 유골로 샹들리에와 문장을 장식한 성당. 쿠트나 호라의 성 바르바라 성당과 함께 당일치기로 다녀오기 좋아요.",
     "프라하 중앙역에서 Kutná Hora 행 열차 약 1시간, Kutná Hora hl.n. 역에서 도보 10분",
     "약 09:00–17:00 (겨울에는 단축)",
     4.5, "Zámecká 279, 284 03 Kutná Hora", None),

    # ---------- 촬영지 ----------
    ("national_museum", "filming", "국립 박물관", "Národní muzeum",
     "바츨라프 광장 끝의 웅장한 건물. 영화 〈미션 임파서블〉(1996)에서 미국 대사관 외관으로 나왔어요. 유리돔 아트리움과 아치 로비 자체가 볼거리예요.",
     "지하철 A·C선 Muzeum 역 바로 앞",
     "10:00–18:00",
     4.6, "Václavské náměstí 68, 110 00 Praha 1", J("5219f6296d10.jpg")),
    ("estates_theatre", "filming", "스타보브스케 극장", "Stavovské divadlo",
     "1787년 모차르트가 오페라 〈돈 조반니〉를 직접 지휘해 초연한 극장. 영화 〈아마데우스〉(1984)의 오페라 장면을 이곳에서 찍었어요.",
     "지하철 A·B선 Můstek 역에서 도보 3분",
     "공연 시간에 따라 다름 · 공연 관람이나 가이드 투어로 들어갈 수 있어요",
     4.6, "Železná 11, 110 00 Praha 1", None),
    ("cesky_krumlov", "filming", "체스키 크룸로프", "Český Krumlov",
     "블타바 강이 휘감아 도는 동화 같은 마을. 영화 〈일루셔니스트〉(2006)의 배경이 된 곳으로, 성에서 내려다보는 붉은 지붕 풍경이 유명해요.",
     "프라하 Na Knížecí 또는 Florenc 버스터미널에서 버스 약 3시간",
     "마을 상시 · 성 내부 투어 대체로 4~10월 09:00–17:00 (월요일 휴무)",
     4.9, "Zámek 59, 381 01 Český Krumlov", J("abf21fbfb510.jpg")),
    ("grandhotel_pupp", "filming", "그랜드호텔 풉 (카를로비 바리)", "Grandhotel Pupp",
     "온천 도시 카를로비 바리의 대표 호텔. 영화 〈007 카지노 로얄〉(2006)에서 '호텔 스플렌디드'로 등장했어요. 베헤로프카와 온천 웨하스의 고향이기도 해요.",
     "프라하 Florenc 버스터미널에서 버스 약 2시간 15분",
     "호텔 로비·카페는 투숙객이 아니어도 이용 가능",
     4.4, "Mírové náměstí 2, 360 01 Karlovy Vary", None),
    ("pravcicka_brana", "filming", "프라브치츠카 브라나", "Pravčická brána",
     "유럽에서 가장 큰 천연 사암 아치. 영화 〈나니아 연대기: 캐스피언 왕자〉(2008)의 촬영지로, 체코 스위스 국립공원 안에 있어요.",
     "프라하에서 Děčín 행 열차 약 1시간 30분 → 버스로 Hřensko → 등산로 약 1시간",
     "4~10월 10:00–18:00 · 겨울에는 주말에만 개방",
     4.7, "Hřensko, 407 17 Hřensko", None),
    ("kutna_hora_remarried", "filming", "쿠트나호라 옛 거리 (재혼황후)", "Kutná Hora · Šultysova",
     "디즈니+ 드라마 〈재혼황후〉(2026)의 거리 장면을 찍은 중세 은광 도시. 2025년 여름 쉴티소바(Šultysova) 거리와 주변 골목에 한글 간판을 단 상점을 꾸며 촬영했어요. 성 바르바라 성당, 세들레츠 해골 성당과 묶어 하루 코스로 다녀오기 좋아요.",
     "프라하 중앙역(Praha hl.n.)에서 기차 약 1시간 → Kutná Hora hl.n. 역에서 Kutná Hora město 행 지역열차로 갈아타 약 10분 → 시내 중심까지 도보 약 10분. 시간표는 IDOS·České dráhy 앱에서 확인하세요",
     "거리는 언제든 걸어볼 수 있어요 · 상점·카페 영업시간은 가게마다 달라요",
     4.5, "Šultysova, 284 01 Kutná Hora", None),
    ("kromeriz_garden", "filming", "크로메르지시 꽃 정원 (재혼황후)", "Květná zahrada, Kroměříž",
     "17세기에 만든 바로크 정원으로 유네스코 세계유산이에요. 디즈니+ 〈재혼황후〉에서 나비에와 하인리가 만나는 정원 장면을 이곳에서 찍었어요. 기하학 무늬 화단, 조각상이 늘어선 긴 열주 회랑(콜로나다), 미로 정원이 볼거리예요.",
     "프라하 중앙역에서 기차 약 3시간 (Přerov나 Hulín에서 Kroměříž 행 지역열차로 갈아타기) → Kroměříž 역에서 정원까지 도보 약 15~20분. 거리가 멀어 브르노·올로모우츠와 묶어 1박하는 일정을 추천해요",
     "계절마다 달라요 · 겨울에는 단축 운영이나 휴무일이 있으니 방문 전 공식 안내를 확인하세요",
     4.7, "Květná zahrada, 767 01 Kroměříž", None),

    # ---------- 명소 ----------
    ("petrin", "sights", "페트린 전망대", "Petřínská rozhledna",
     "1891년 에펠탑을 본떠 세운 60m 높이의 전망대. 페트린 언덕 꼭대기에 있어 프라하 시내가 한눈에 들어와요. 거울 미로도 바로 옆에 있어요.",
     "트램 9·12·15·20·22·23번 Újezd 정류장 → 푸니쿨라(언덕 케이블카, 대중교통 티켓 사용) → 정상에서 도보 3분",
     "약 10:00–20:00 (계절별로 다름)",
     4.6, "Petřínské sady 633, 118 00 Praha 1", None),
    ("st_nicholas_mala", "sights", "말라스트라나 성 미쿨라셰 성당", "Kostel sv. Mikuláše",
     "프라하 바로크 건축의 걸작. 금장으로 뒤덮인 화려한 내부와 거대한 천장화가 압도적이에요. 저녁에는 클래식 공연도 열려요.",
     "트램 12·15·20·22·23번 Malostranské náměstí 정류장 바로 앞",
     "약 09:00–17:00 (11~2월은 16:00까지)",
     4.7, "Malostranské náměstí, 118 00 Praha 1", J("427530950a8e.jpg")),
    ("lennon_wall", "sights", "존 레논 벽", "Lennonova zeď",
     "1980년대 공산 정권 시절 존 레논을 추모하며 자유와 평화의 메시지를 적기 시작한 벽. 지금도 계속 새로운 그림과 글이 더해져요.",
     "트램 12·15·20·22·23번 Hellichova 정류장에서 도보 5분",
     "24시간",
     4.2, "Velkopřevorské náměstí, 118 00 Praha 1", J("a9bb868668a3.jpg")),
    ("riegrovy_sady", "sights", "리흐로비 공원", "Riegrovy sady",
     "잔디밭에 앉아 프라하 성까지 보이는 노을 파노라마를 감상할 수 있는 공원. 저녁이면 현지인들이 맥주를 들고 노을을 보러 모여요.",
     "지하철 A선 Jiřího z Poděbrad 역에서 도보 10분",
     "24시간 (노을 무렵 추천)",
     4.6, "Riegrovy sady, 120 00 Praha 2", J("42769f5452c1.jpg")),
    ("vltava_cruise", "sights", "블타바 강 야간 크루즈", "Plavba po Vltavě",
     "조명이 켜진 프라하 성과 카를교를 강 위에서 바라보는 크루즈. 저녁 식사가 포함된 배도 있어요.",
     "업체마다 승선 위치가 달라요 (대부분 Čechův most 또는 Rašínovo nábřeží 선착장)",
     "저녁 출항 (업체·계절별 시간표 확인)",
     4.7, "Dvořákovo nábřeží, 110 00 Praha 1", J("244da62a646c.jpg")),
    ("dancing_house", "sights", "댄싱 하우스", "Tančící dům",
     "춤추는 남녀를 닮은 곡선 건물. 프랭크 게리와 블라도 밀루니치가 설계해 1996년 완공했어요. 꼭대기 전망 바에서 강변 풍경을 볼 수 있어요.",
     "트램 5·17번 Jiráskovo náměstí 정류장 바로 앞",
     "외관 상시 · 꼭대기 전망 바는 영업시간 확인",
     4.3, "Jiráskovo náměstí 1981/6, 120 00 Praha 2", None),
    ("letna", "sights", "레트나 공원 & 메트로놈", "Letenské sady",
     "블타바 강 북쪽 언덕의 공원. 거대한 메트로놈 앞 전망대에서 강과 다리들이 겹겹이 보이는 풍경이 유명하고, 비어가든도 있어요.",
     "트램 17번 Čechův most 정류장에서 계단으로 도보 10분",
     "24시간",
     4.5, "Letenské sady, 170 00 Praha 7", None),
    ("wenceslas_square", "sights", "바츨라프 광장", "Václavské náměstí",
     "1989년 벨벳 혁명의 무대가 된 넓은 광장 겸 대로. 끝에 국립 박물관과 성 바츨라프 기마상이 있어요.",
     "지하철 A·B선 Můstek 역 또는 A·C선 Muzeum 역",
     "24시간",
     4.3, "Václavské náměstí, 110 00 Praha 1", None),
    ("municipal_house", "sights", "시민회관", "Obecní dům",
     "체코 아르누보 건축의 대표작. 알폰스 무하가 꾸민 방과 스메타나 홀이 있고, 1층 카페와 레스토랑도 아름다워요. 화약탑 바로 옆이에요.",
     "지하철 B선 Náměstí Republiky 역 바로 앞",
     "건물 약 10:00–20:00 · 내부 방은 가이드 투어로 관람",
     4.6, "náměstí Republiky 5, 111 21 Praha 1", None),

    # ---------- 쇼핑 ----------
    ("na_prikope", "shopping", "나 프르지코페 거리", "Na Příkopě",
     "바츨라프 광장과 공화국 광장을 잇는 프라하의 대표 쇼핑 거리. 유명 브랜드 매장과 쇼핑 아케이드, Moser 크리스탈 매장이 있어요.",
     "지하철 A·B선 Můstek 역 또는 B선 Náměstí Republiky 역",
     "상점 대부분 10:00–20:00",
     4.2, "Na Příkopě, 110 00 Praha 1", None),
    ("palladium", "shopping", "팔라디움 쇼핑센터", "Palladium",
     "옛 군 막사를 고친 시내 중심의 대형 쇼핑몰. 200여 개 매장과 지하 슈퍼마켓(Albert)이 있어 기념품·먹거리를 한 번에 사기 좋아요.",
     "지하철 B선 Náměstí Republiky 역과 바로 연결",
     "약 09:00–21:00 (목–토는 22:00까지)",
     4.3, "náměstí Republiky 1, 110 00 Praha 1", None),
    ("celetna", "shopping", "첼레트나 거리 & 화약탑", "Celetná · Prašná brána",
     "화약탑에서 구시가지 광장까지 이어지는 옛 왕의 길. 크리스탈, 마리오네트, 기념품 가게가 줄지어 있어요.",
     "지하철 B선 Náměstí Republiky 역에서 도보 3분",
     "상점 대체로 10:00–20:00 · 화약탑 전망대 약 10:00–18:00",
     4.2, "Celetná, 110 00 Praha 1", J("c2c1d84ce760.jpg")),
    ("havel_market", "shopping", "하벨 시장", "Havelské tržiště",
     "13세기부터 이어진 구시가지의 노천 시장. 과일, 수공예품, 마리오네트, 기념품을 파는 노점이 모여 있어요.",
     "지하철 A·B선 Můstek 역에서 도보 3분",
     "약 07:00–19:00",
     4.0, "Havelská, 110 00 Praha 1", None),
    ("parizska", "shopping", "파르지슈스카 거리", "Pařížská",
     "유대인 지구를 가로지르는 프라하의 명품 거리. 아르누보 건물 사이로 고급 브랜드 매장이 늘어서 있어요.",
     "지하철 A선 Staroměstská 역에서 도보 5분",
     "상점 대부분 10:00–19:00",
     4.1, "Pařížská, 110 00 Praha 1", None),
    ("naplavka", "shopping", "나플라브카 토요 파머스 마켓", "Náplavka",
     "블타바 강변에서 토요일 아침마다 열리는 농산물 시장. 체코 치즈, 빵, 소시지, 수제 맥주를 맛보며 강변을 산책하기 좋아요.",
     "트램 2·3·7·17번 Výtoň 정류장에서 도보 3분",
     "토요일 08:00–14:00",
     4.4, "Rašínovo nábřeží, 128 00 Praha 2", None),
]


def _meta(conn, key):
    row = conn.execute("SELECT value FROM site_meta WHERE key=?", (key,)).fetchone()
    return row["value"] if row else None


def _set_meta(conn, key, value):
    conn.execute("DELETE FROM site_meta WHERE key=?", (key,))
    conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", (key, value))


def seed():
    """Fill the attractions table the first time only. True when it wrote."""
    conn = dbmod.get_conn()
    try:
        if _meta(conn, "attractions_seeded"):
            return False
        order = {}
        rows = []
        for pid, cat, name, local, desc, transit, hours, rating, address, photo in PLACES:
            order[cat] = order.get(cat, -1) + 1
            path, credit, lic, src = photo or (None, None, None, None)
            rows.append((pid, cat, name, local, desc, transit, hours, rating, address, path, credit, lic or None, src, order[cat]))
        conn.executemany(
            """INSERT INTO attractions (id, category, name, name_local, description, transit, hours, rating, address,
                                        photo_path, photo_credit, photo_license, photo_source, sort_order)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""", rows)
        _set_meta(conn, "attractions_seeded", "1")
        conn.commit()
        print(f"[attractions] seeded {len(rows)} places", flush=True)
        return True
    finally:
        conn.close()


# Places added after the first seed: inserted once into existing databases (admins may delete them later)
ADDED_PLACES = ("kutna_hora_remarried", "kromeriz_garden")


def add_new_places():
    """Insert ADDED_PLACES that an existing database has never had (once each; deletions by admins stick)."""
    conn = dbmod.get_conn()
    try:
        done = set(json.loads(_meta(conn, "attractions_added") or "[]"))
        by_id = {p[0]: p for p in PLACES}
        count = 0
        for pid in ADDED_PLACES:
            if pid in done:
                continue
            done.add(pid)
            if conn.execute("SELECT 1 FROM attractions WHERE id=?", (pid,)).fetchone():
                continue
            _, cat, name, local, desc, transit, hours, rating, address, photo = by_id[pid]
            if conn.execute("SELECT COUNT(*) AS n FROM attractions WHERE category=?", (cat,)).fetchone()["n"] >= MAX_PER_CATEGORY:
                print(f"[attractions] {cat} is full, skipped {pid}", flush=True)
                continue
            last = conn.execute("SELECT MAX(sort_order) AS m FROM attractions WHERE category=?", (cat,)).fetchone()["m"]
            path, credit, lic, src = photo or (None, None, None, None)
            conn.execute(
                """INSERT INTO attractions (id, category, name, name_local, description, transit, hours, rating, address,
                                            photo_path, photo_credit, photo_license, photo_source, sort_order)
                   VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                (pid, cat, name, local, desc, transit, hours, rating, address, path, credit, lic, src, (last if last is not None else -1) + 1))
            count += 1
        _set_meta(conn, "attractions_added", json.dumps(sorted(done)))
        conn.commit()
        if count:
            print(f"[attractions] added {count} new places", flush=True)
        return count
    finally:
        conn.close()


def fill_photos():
    """Give places without a photo their bundled Commons photo, once per place (admin changes are kept)."""
    if not PHOTOS_FILE.exists():
        return 0
    photos = json.loads(PHOTOS_FILE.read_text(encoding="utf-8"))
    conn = dbmod.get_conn()
    try:
        done = set(json.loads(_meta(conn, "attraction_photos_filled") or "[]"))
        count = 0
        for pid, it in photos.items():
            if pid in done:
                continue
            row = conn.execute("SELECT photo_path FROM attractions WHERE id=?", (pid,)).fetchone()
            if row and not row["photo_path"]:
                conn.execute("UPDATE attractions SET photo_path=?, photo_credit=?, photo_license=?, photo_source=? WHERE id=?",
                             (f"/static/attractions/{it['file']}", it["credit"], it["license"], it["source_url"], pid))
                count += 1
            done.add(pid)
        _set_meta(conn, "attraction_photos_filled", json.dumps(sorted(done)))
        conn.commit()
        if count:
            print(f"[attractions] added {count} bundled photos", flush=True)
        return count
    finally:
        conn.close()


def grouped():
    """[(category id, name, intro, [place dict...])] in display order."""
    conn = dbmod.get_conn()
    try:
        rows = [dict(r) for r in conn.execute("SELECT * FROM attractions ORDER BY sort_order, name").fetchall()]
    finally:
        conn.close()
    return [(cid, name, intro, [r for r in rows if r["category"] == cid]) for cid, name, intro in CATEGORIES]
