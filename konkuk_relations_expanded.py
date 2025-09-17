"""
건국대 프로젝트용 확장된 관계 정의 (각 15개)
균등 분배를 위해 관계 수를 늘려서 데이터 부족 문제 해결
"""

# 사람(PERSON) 관련 관계 - 15개로 확장
PERSON_PROPS = [
    "P6",     # head of government (정부 수반)
    "P35",    # head of state (국가 원수)
    "P26",    # spouse (배우자)
    "P40",    # child (자녀)
    "P3373",  # sibling (형제자매)
    "P1037",  # director/manager (감독/관리자)
    "P22",    # father (아버지)
    "P25",    # mother (어머니)
    "P106",   # occupation (직업)
    "P39",    # position held (보직)
    "P27",    # country of citizenship (국적)
    "P69",    # educated at (교육 기관)
    "P108",   # employer (고용주)
    "P102",   # member of political party (정당)
    "P166",   # award received (수상)
]

# 장소(PLACE) 관련 관계 - 15개로 확장
PLACE_PROPS = [
    "P36",    # capital (수도)
    "P1376",  # capital of (~의 수도)
    "P17",    # country (국가)
    "P47",    # shares border with (~와 국경을 접함)
    "P19",    # place of birth (출생지)
    "P20",    # place of death (사망지)
    "P551",   # residence (거주지)
    "P30",    # continent (대륙)
    "P38",    # currency (통화)
    "P37",    # official language (공용어)
    "P131",   # located in the administrative territorial entity (행정구역)
    "P206",   # located in or next to body of water (수역)
    "P421",   # located in time zone (시간대)
    "P625",   # coordinate location (좌표)
    "P1082",  # population (인구)
]

# 엔티티 타입 정의
PERSON_TYPES = ["Q5"]  # human
PLACE_TYPES = ["Q515", "Q6256", "Q82794"]  # city, country, geographic region

# 관계 ID를 이름으로 매핑
RELATION_ID_TO_NAME = {
    # PERSON relations
    "P6": "head of government",
    "P35": "head of state",
    "P26": "spouse",
    "P40": "child",
    "P3373": "sibling",
    "P1037": "director",
    "P22": "father",
    "P25": "mother",
    "P106": "occupation",
    "P39": "position held",
    "P27": "country of citizenship",
    "P69": "educated at",
    "P108": "employer",
    "P102": "member of political party",
    "P166": "award received",
    
    # PLACE relations
    "P36": "capital",
    "P1376": "capital of",
    "P17": "country",
    "P47": "shares border with",
    "P19": "place of birth",
    "P20": "place of death",
    "P551": "residence",
    "P30": "continent",
    "P38": "currency",
    "P37": "official language",
    "P131": "located in administrative territorial entity",
    "P206": "located in or next to body of water",
    "P421": "located in time zone",
    "P625": "coordinate location",
    "P1082": "population",
}

# 프롬프트 템플릿
RELATION_PROMPTS = {
    # PERSON relations
    "P6": "The head of government of {subject} is",
    "P35": "The head of state of {subject} is",
    "P26": "The spouse of {subject} is",
    "P40": "The child of {subject} is",
    "P3373": "The sibling of {subject} is",
    "P1037": "The director of {subject} is",
    "P22": "The father of {subject} is",
    "P25": "The mother of {subject} is",
    "P106": "The occupation of {subject} is",
    "P39": "The position held by {subject} is",
    "P27": "The country of citizenship of {subject} is",
    "P69": "The educational institution of {subject} is",
    "P108": "The employer of {subject} is",
    "P102": "The political party of {subject} is",
    "P166": "The award received by {subject} is",
    
    # PLACE relations
    "P36": "The capital of {subject} is",
    "P1376": "{subject} is the capital of",
    "P17": "The country of {subject} is",
    "P47": "{subject} shares border with",
    "P19": "The place of birth associated with {subject} is",
    "P20": "The place of death associated with {subject} is",
    "P551": "The residence associated with {subject} is",
    "P30": "The continent of {subject} is",
    "P38": "The currency of {subject} is",
    "P37": "The official language of {subject} is",
    "P131": "The administrative territorial entity of {subject} is",
    "P206": "The body of water near {subject} is",
    "P421": "The time zone of {subject} is",
    "P625": "The coordinate location of {subject} is",
    "P1082": "The population of {subject} is",
}

# 업데이트된 기준 (2023-2025)
POPULAR_CRITERIA = {
    'min_sitelinks': 50,  # 더 엄격한 기준
    'min_statements': 100,
    'pageview_start': '2022-01-01',
    'pageview_end': '2025-09-17',
    'top_k': 1000
}

RECENT_CRITERIA = {
    'start_date': '2023-09-01',  # 2023년 9월부터
    'end_date': '2025-09-17',    # 현재까지
    'min_sitelinks': 20,
    'min_statements': 30
}

# 벤치마크 목표 (15개 관계 기준)
BENCHMARK_TARGETS = {
    'person_popular': 450,  # 15개 관계 * 30개씩
    'person_recent': 450,   # 15개 관계 * 30개씩
    'place_popular': 450,   # 15개 관계 * 30개씩
    'place_recent': 450,    # 15개 관계 * 30개씩
    'total': 1800
}

# 관계별 목표 개수
PER_RELATION_TARGET = 30  # 각 관계당 30개씩

print("Updated Konkuk Relations Configuration:")
print(f"PERSON relations: {len(PERSON_PROPS)} ({PERSON_PROPS})")
print(f"PLACE relations: {len(PLACE_PROPS)} ({PLACE_PROPS})")
print(f"Total target: {BENCHMARK_TARGETS['total']} triples")
print(f"Per relation target: {PER_RELATION_TARGET} triples")
print(f"Popular criteria: {POPULAR_CRITERIA}")
print(f"Recent criteria: {RECENT_CRITERIA}")