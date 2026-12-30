"""화면 움직임(모션) 설정: 디자인은 그대로 두고 움직임만 바꾸는 13가지 효과.

사이트 기본값은 site_meta의 motion_default에 있고 관리자가 /motion 화면에서 바꿉니다.
방문자는 같은 화면에서 자기 브라우저에만 따로 켜고 끌 수 있어요 (localStorage).
"""
import json

from . import db as dbmod

# (id, 이름, 이 사이트에서 어떻게 움직이는지, 적용되는 곳)
ITEMS = [
    ("01", "버튼 눌림", "버튼과 탭을 누르는 순간 살짝 눌려 들어가서, 눌렀다는 느낌이 손끝에 남아요.", "모든 버튼·탭·월 선택"),
    ("02", "탭 밑줄", "위쪽 메뉴의 빨간 밑줄이 마우스를 따라 미끄러지듯 옮겨 가요. 손을 떼면 지금 페이지로 돌아와요.", "위쪽 메뉴"),
    ("03", "숫자 카운트", "개수와 금액이 0에서부터 올라가며 나타나요. 경비 계산기는 값을 바꿀 때마다 새 금액으로 굴러가요.", "탭 옆 개수 · 경비 계산기"),
    ("04", "카드 펼치기", "장소·음식 카드가 화면에 들어올 때 차례로 떠오르며 나타나요.", "추천관광지 · 음식·맛집 · 추천일정 · 여행준비 · 홈"),
    ("05", "자석 버튼", "마우스를 버튼 가까이 가져가면 버튼이 마우스 쪽으로 살짝 끌려와요.", "주요 버튼 (마우스를 쓸 때만)"),
    ("06", "마우스 조명", "카드 위에서 마우스를 움직이면 그 자리만 은은하게 밝아져요.", "장소·음식·안내 카드 (마우스를 쓸 때만)"),
    ("07", "아이콘 변신", "메뉴 버튼의 세 줄이 X로 바뀌며 메뉴가 열리고, 체크 표시는 톡 튀어나오며 그려져요.", "왼쪽 위 메뉴 버튼 · 체크박스"),
    ("08", "펼쳐지는 버튼", "아래로 내려가면 오른쪽 아래에 ↑ 버튼이 생기고, 마우스를 올리면 '맨 위로' 글자가 펼쳐져요.", "모든 페이지 오른쪽 아래"),
    ("09", "넘김 방향", "탭을 바꾸면 오른쪽 탭은 오른쪽에서, 왼쪽 탭은 왼쪽에서 내용이 밀려 들어와요. 어디로 이동했는지 방향이 보여요.", "종류 탭 · 일정 탭 · 여행준비 탭 · 월 선택"),
    ("10", "정렬 이동", "탭을 바꿔 카드 배치가 달라질 때, 카드가 순간 이동하지 않고 새 자리로 미끄러져 가요.", "추천관광지 · 음식·맛집 카드"),
    ("11", "드래그 비켜주기", "체크리스트 항목을 ⋮⋮ 손잡이로 끌어 순서를 바꿀 수 있고, 다른 항목이 자리를 비켜 줘요.", "여행준비 › 준비물 체크리스트"),
    ("12", "중간에 되돌리기", "메뉴가 열리는 도중에 닫으면 끝까지 기다리지 않고 그 자리에서 부드럽게 되돌아가요. 닫힐 때도 미끄러져 들어가요.", "왼쪽 전체 메뉴"),
    ("13", "삭제 되돌리기", "체크리스트를 '모두 해제'하면 몇 초 동안 '되돌리기' 버튼이 떠서 실수해도 바로 살릴 수 있어요.", "여행준비 › 준비물 체크리스트"),
]
IDS = [i[0] for i in ITEMS]
# 처음 기본값: 은은하고 쓸모 있는 것은 켜고, 눈에 띄는 효과(자석·조명·떠 있는 버튼·드래그)는 꺼 둡니다.
FIRST_DEFAULT = ["01", "02", "03", "04", "07", "09", "10", "12", "13"]
KEY = "motion_default"

_cache = None


def site_default():
    """The site-wide list of switched-on effects (cached; set_site_default refreshes it)."""
    global _cache
    if _cache is None:
        try:
            conn = dbmod.get_conn()
            try:
                row = conn.execute("SELECT value FROM site_meta WHERE key=?", (KEY,)).fetchone()
            finally:
                conn.close()
            _cache = clean(json.loads(row["value"])) if row else list(FIRST_DEFAULT)
        except Exception:
            return list(FIRST_DEFAULT)
    return list(_cache)


def clean(ids):
    return [i for i in IDS if i in set(map(str, ids or []))]


def set_site_default(ids):
    global _cache
    ids = clean(ids)
    conn = dbmod.get_conn()
    try:
        conn.execute("DELETE FROM site_meta WHERE key=?", (KEY,))
        conn.execute("INSERT INTO site_meta (key, value) VALUES (?, ?)", (KEY, json.dumps(ids)))
        conn.commit()
    finally:
        conn.close()
    _cache = ids
    return ids
