"""음식·맛집 화면의 고정 안내: 꼭 먹어볼 체코 음식과 식당 이용 팁.

식당 카드는 추천관광지와 같은 attractions 테이블(FOOD_CATEGORIES)에서 오고, 관리자 화면에서 고칩니다.
음식 사진은 attraction_photos.json 의 "dish_*" 항목(위키미디어 공용, GitHub Actions가 받아 둠)을 씁니다.
"""
import json

from . import attractions_data

# (id, 이모지, 이름, 현지 이름, 설명, 아이 입맛 메모)
DISHES = [
    ("dish_svickova", "🥩", "스비치코바", "Svíčková na smetaně",
     "소고기 등심을 채소와 크림 소스에 조린 체코 대표 요리. 빵처럼 썬 크네들리키(찐 경단)와 크랜베리, 휘핑크림을 곁들여요.",
     "달콤한 크림 소스라 아이들도 잘 먹어요"),
    ("dish_gulas", "🍲", "굴라시", "Hovězí guláš",
     "파프리카로 끓인 진한 소고기 스튜. 크네들리키를 소스에 찍어 먹어요. 맥줏집이라면 어디서나 있는 기본 메뉴예요.",
     "맵지 않아요 · 빵이 함께 나와요"),
    ("dish_veprove", "🍖", "꼴레뇨 (돼지 무릎 구이)", "Pečené vepřové koleno",
     "겉은 바삭, 속은 촉촉하게 구운 돼지 무릎. 한 개가 2~3인분이라 가족이 나눠 먹기 좋아요. 겨자·고추냉이를 곁들여요.",
     "양이 많아요 · 나눠 먹기 좋아요"),
    ("dish_vepro_knedlo", "🥟", "베프르조 크네들로 젤로", "Vepřo knedlo zelo",
     "돼지고기 구이 + 크네들리키 + 새콤달콤한 양배추 절임. 체코 사람들이 '국민 메뉴'라고 부르는 한 접시예요.", ""),
    ("dish_smazeny_syr", "🧀", "스마제니 시르 (치즈 튀김)", "Smažený sýr",
     "두툼한 에담 치즈를 튀긴 요리. 감자튀김과 타르타르소스를 곁들여요. 고기를 안 먹는 아이에게 좋아요.",
     "아이들이 가장 좋아하는 메뉴"),
    ("dish_kachna", "🦆", "오리 구이", "Pečená kachna",
     "오리를 통으로 구워 붉은 양배추 절임, 크네들리키와 함께 내요. 겨울과 성 마르틴 축일(11월) 무렵에 특히 많이 먹어요.", ""),
    ("dish_bramboraky", "🥔", "브람보라키 (감자전)", "Bramboráky",
     "마조람과 마늘을 넣은 감자 부침개. 한국의 감자전과 비슷해서 익숙한 맛이에요. 크리스마스 마켓 노점에도 있어요.",
     "간식으로 좋아요"),
    ("dish_cesnecka", "🧄", "체스네치카 (마늘 수프)", "Česnečka",
     "마늘·감자 수프에 크루통과 치즈를 얹어요. 추운 날, 해장국처럼 몸이 풀려요.", ""),
    ("dish_chlebicky", "🥪", "흘레비치키 (오픈 샌드위치)", "Chlebíčky",
     "작은 빵 위에 햄, 달걀, 감자 샐러드를 예쁘게 올린 한입 샌드위치. 관광 중 가볍게 먹기 좋아요.", "한 개씩 골라 사요"),
    ("dish_kolace", "🥮", "코라체 (과일 파이)", "Koláče",
     "양귀비씨, 커드 치즈, 자두잼을 올린 동그란 빵. 빵집(Pekárna)이나 카페에서 아침·간식으로 사 먹어요.", ""),
    ("dish_vetrnik", "🍰", "베트르니크 (캐러멜 슈크림)", "Větrník",
     "캐러멜 크림을 채운 큰 슈크림. 오래된 제과점의 대표 케이크예요. 메도브니크(꿀 케이크)도 함께 유명해요.",
     "디저트로 인기"),
    ("dish_trdelnik", "🌀", "뜨르델닉 (굴뚝빵)", "Trdelník",
     "막대에 감아 구운 원통형 빵. 체코 전통이라기보다 관광지 간식이지만, 아이스크림을 채운 것이 아이들에게 인기예요.",
     "관광지 간식 · 값이 비싼 편"),
]

TIPS = [
    ("💁", "자리와 주문", "대부분 직접 빈자리에 앉고 직원이 오면 주문해요. 'Reserved(Rezervováno)' 표가 놓인 자리는 피하세요."),
    ("💧", "물과 음료", "물을 달라고 하면 보통 유료 생수가 나와요. 수돗물은 마셔도 되지만 식당에서는 잘 주지 않아요. 맥주가 물보다 싼 곳도 많아요."),
    ("🍞", "빵과 안주", "자리에 놓인 빵·견과류·피클은 먹으면 계산서에 올라가요. 필요 없으면 치워 달라고 해도 돼요."),
    ("👶", "아이 메뉴", "'Dětské menu(어린이 메뉴)'가 있는 식당이 많아요. 치킨 너겟·슈니첼·감자튀김 위주이고 양도 적당해요."),
    ("🧾", "계산", "자리에서 'Zaplatím, prosím(계산할게요)' 하고 계산해요. 카드 결제는 거의 다 돼요. 카드 단말기에서 원화가 아니라 코루나(CZK)를 고르세요."),
    ("🙏", "팁", "만족했다면 10% 정도를 얹어 줘요. 계산서에 이미 서비스 요금(Servis)이 있으면 따로 안 줘도 돼요. 줄 때는 '총액 얼마로 해 주세요'라고 말하면 돼요."),
    ("🕐", "식사 시간", "점심은 11:30~14:00, 저녁은 18:00~21:00이 붐벼요. 인기 식당은 저녁 예약을 해 두면 편해요. 평일 점심에는 싼 '오늘의 메뉴(Polední menu)'가 있어요."),
]


def dishes():
    """Dish dicts with their bundled Commons photo, when one has been fetched."""
    photos = {}
    if attractions_data.PHOTOS_FILE.exists():
        photos = json.loads(attractions_data.PHOTOS_FILE.read_text(encoding="utf-8"))
    out = []
    for did, emoji, name, local, desc, kids in DISHES:
        it = photos.get(did)
        out.append({
            "id": did, "emoji": emoji, "name": name, "name_local": local, "description": desc, "kids": kids,
            "photo_path": f"/static/attractions/{it['file']}" if it else "",
            "photo_credit": it["credit"] if it else "", "photo_license": it["license"] if it else "",
            "photo_source": it["source_url"] if it else "",
        })
    return out
