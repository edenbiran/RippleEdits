# 건국대 프로젝트 데이터 수집 가이드

## 개요

이 문서는 건국대학교와의 협업 프로젝트를 위한 원래 사실(편집 대상) 데이터 수집 방법을 설명합니다. RippleEdits 논문의 방법론을 기반으로 하여 Popular/Recent 기준을 적용합니다.

## 목표 데이터 구조

### 벤치마크 규모
- **총 1,400개 트리플**
  - PERSON POPULAR: 400개
  - PERSON RECENT: 400개  
  - PLACE POPULAR: 300개
  - PLACE RECENT: 300개

### 관계 타입

#### PERSON 관계 (10개)
```python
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
```

#### PLACE 관계 (10개)
```python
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
```

## Popular/Recent 기준

### Popular 기준 (RippleEdits 방식)
- **sitelinks > 30**: Wikipedia 언어별 페이지 수가 30개 이상
- **statements > 50**: Wikidata 명제 수가 50개 이상
- **조회수 기반**: 2020-2022년 기간 동안 Wikipedia 조회수 상위 엔티티

### Recent 기준 (RippleEdits 방식)  
- **최근 250일 이내 수정**: 2022년 7월 이후 수정된 트리플
- **최소 품질 기준**: sitelinks > 10, statements > 20

## 데이터 수집 방법

### 1. RippleEdits 코드 활용

RippleEdits 저장소의 기존 코드를 활용하여 데이터를 수집할 수 있습니다:

```bash
cd RippleEdits/src
python build_benchmark.py
```

### 2. SPARQL 쿼리 예시

#### Popular 사람 엔티티 수집
```sparql
SELECT DISTINCT ?item ?itemLabel ?sitelinks ?statements WHERE {
  ?item wdt:P31 wd:Q5 ;
        wikibase:sitelinks ?sitelinks ;
        wikibase:statements ?statements .
  
  FILTER(?sitelinks > 30)
  FILTER(?statements > 50)
  
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY DESC(?sitelinks)
LIMIT 500
```

#### Recent 장소 엔티티 수집
```sparql
SELECT DISTINCT ?item ?itemLabel ?modified WHERE {
  {
    ?item wdt:P31/wdt:P279* wd:Q515 .  # city
  } UNION {
    ?item wdt:P31/wdt:P279* wd:Q6256 . # country
  } UNION {
    ?item wdt:P31/wdt:P279* wd:Q82794 . # geographic region
  }
  
  ?item schema:dateModified ?modified ;
        wikibase:sitelinks ?sitelinks ;
        wikibase:statements ?statements .
  
  BIND(NOW() - ?modified AS ?days_ago)
  FILTER(?days_ago < 250)
  
  FILTER(?sitelinks > 10)
  FILTER(?statements > 20)
  
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
ORDER BY DESC(?modified)
LIMIT 500
```

### 3. 관계 데이터 수집

각 엔티티에 대해 정의된 관계들을 수집:

```sparql
SELECT ?object ?objectLabel WHERE {
  wd:Q38111 wdt:P27 ?object .  # Leonardo DiCaprio의 국적
  SERVICE wikibase:label { bd:serviceParam wikibase:language "en". }
}
```

## 데이터 형식

### 트리플 구조
```json
{
  "subject_id": "Q38111",
  "subject_label": "Leonardo DiCaprio",
  "relation_id": "P27",
  "relation_name": "country of citizenship",
  "object_id": "Q30",
  "object_label": "United States of America",
  "entity_type": "PERSON",
  "criteria_type": "POPULAR",
  "prompt": "The country of citizenship of Leonardo DiCaprio is"
}
```

### 전체 데이터 구조
```json
{
  "metadata": {
    "collection_date": "2025-09-17T21:35:47.977998",
    "total_triples": 1400,
    "person_popular": 400,
    "person_recent": 400,
    "place_popular": 300,
    "place_recent": 300,
    "relations_used": {
      "person": ["P6", "P35", "P26", ...],
      "place": ["P36", "P1376", "P17", ...]
    }
  },
  "triples": [...]
}
```

## 구현 단계

### 1단계: 환경 설정
```bash
pip install qwikidata requests tqdm pandas
```

### 2단계: 엔티티 수집
- Popular 기준으로 사람/장소 엔티티 수집
- Recent 기준으로 사람/장소 엔티티 수집

### 3단계: 관계 데이터 수집
- 각 엔티티에 대해 정의된 관계들 조회
- 관계별로 균등하게 분배 (각 관계당 40개 정도)

### 4단계: 데이터 정제 및 검증
- 중복 제거
- 라벨 누락 데이터 제거
- 품질 검증

### 5단계: 최종 데이터 생성
- JSON 형식으로 저장
- 메타데이터 포함
- 통계 정보 생성

## 주의사항

1. **Rate Limiting**: Wikidata SPARQL 엔드포인트에 과도한 요청을 보내지 않도록 주의
2. **데이터 품질**: 라벨이 없거나 잘못된 데이터 필터링
3. **균등 분배**: 각 관계별로 데이터가 균등하게 분배되도록 조정
4. **언어 설정**: 영어 라벨 우선 사용

## 샘플 데이터

프로젝트 폴더의 `konkuk_sample_data_*.json` 파일에서 예시 데이터 구조를 확인할 수 있습니다.

## 다음 단계

1. **원본 지식 수집 완료** (현재 단계)
2. **편집 대상 객체 수집** (완료)
3. **Metric 설정** (진행 중)
4. **QA 쌍 생성** (건국대 담당)

## 연락처

데이터 수집 관련 문의사항이 있으시면 언제든지 연락 주세요.