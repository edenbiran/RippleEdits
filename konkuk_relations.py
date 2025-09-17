"""
건국대 프로젝트용 확장된 관계 정의
RippleEdits 기반으로 PERSON과 PLACE 관계를 확장
"""

# 사람(PERSON) 관련 관계 - 10개로 확장
PERSON_PROPS = [
    "P6",     # head of government
    "P35",    # head of state 
    "P26",    # spouse 
    "P40",    # child 
    "P3373",  # sibling
    "P1037",  # director / manager 
    "P22",    # father
    "P25",    # mother
    "P106",   # occupation
    "P39",    # position held
]

# 장소(PLACE) 관련 관계 - 10개로 확장
PLACE_PROPS = [
    "P36",    # capital 
    "P1376",  # capital of 
    "P17",    # country 
    "P47",    # shares border with 
    "P19",    # place of birth
    "P20",    # place of death
    "P551",   # residence 
    "P30",    # continent
    "P38",    # currency
    "P37",    # official language
]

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
}

# 관계 이름을 ID로 매핑
RELATION_NAME_TO_ID = {v: k for k, v in RELATION_ID_TO_NAME.items()}

# 관계별 프롬프트 템플릿
RELATION_PROMPTS = {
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
    
    "P36": "The capital of {subject} is",
    "P1376": "{subject} is the capital of",
    "P17": "The country of {subject} is",
    "P47": "{subject} shares border with",
    "P19": "The place of birth of {subject} is",
    "P20": "The place of death of {subject} is",
    "P551": "The residence of {subject} is",
    "P30": "The continent of {subject} is",
    "P38": "The currency of {subject} is",
    "P37": "The official language of {subject} is",
}

# 엔티티 타입 정의
PERSON_TYPES = ["Q5"]  # human
PLACE_TYPES = ["Q515", "Q6256", "Q82794"]  # city, country, geographic region

# Popular 기준 (RippleEdits 기준 적용)
POPULAR_CRITERIA = {
    "min_sitelinks": 30,
    "min_statements": 50
}

# Recent 기준 (RippleEdits 기준 적용)
RECENT_CRITERIA = {
    "recent_days": 250,  # 250일 이내
    "cutoff_date": "2022-07-01"  # 2022년 7월 이후
}

# 벤치마크 목표 규모
BENCHMARK_TARGETS = {
    "person_popular": 400,
    "person_recent": 400,
    "place_popular": 300,
    "place_recent": 300,
    "total": 1400
}