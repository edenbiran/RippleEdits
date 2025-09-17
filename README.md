# 건국대 프로젝트 - 원래 사실(편집 대상) 수집

RippleEdits 기반 건국대학교 협업 프로젝트를 위한 데이터 수집 시스템

## 프로젝트 개요

건국대학교 연구팀과의 협업으로 진행하는 지식 편집 벤치마크 구축 프로젝트입니다. RippleEdits 논문의 방법론을 기반으로 Popular/Recent 기준을 적용하여 원래 사실(편집 대상) 데이터를 수집합니다.

## 목표

- **총 1,400개 트리플** 수집
  - PERSON POPULAR: 400개
  - PERSON RECENT: 400개
  - PLACE POPULAR: 300개
  - PLACE RECENT: 300개

## 파일 구조

### 📊 데이터 파일
- `konkuk_sample_data_*.json`: 구조 확인용 샘플 데이터 (45개)
- `rippleedits_konkuk_compatible.json`: RippleEdits에서 추출한 실제 데이터 (762개)

### 🔧 코드 파일
- `konkuk_relations.py`: 관계 정의 및 프롬프트 템플릿
- `konkuk_data_collector_v2.py`: Wikidata 직접 수집 코드
- `konkuk_sample_generator.py`: 샘플 데이터 생성기
- `rippleedits_analyzer.py`: RippleEdits 데이터 분석 및 추출

### 📋 문서 파일
- `konkuk_data_collection_guide.md`: 데이터 수집 상세 가이드
- `konkuk_final_report.md`: 최종 결과 보고서
- `README.md`: 프로젝트 개요 (현재 파일)

## 사용법

### 1. 환경 설정
```bash
pip install qwikidata requests tqdm pandas
```

### 2. 샘플 데이터 생성
```bash
python konkuk_sample_generator.py
```

### 3. RippleEdits 데이터 분석
```bash
python rippleedits_analyzer.py
```

### 4. Wikidata 직접 수집 (네트워크 환경 양호시)
```bash
python konkuk_data_collector_v2.py
```

## 데이터 구조

### 트리플 형식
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

## 관계 정의

### PERSON 관계 (10개)
- P6: head of government
- P35: head of state
- P26: spouse
- P40: child
- P3373: sibling
- P1037: director/manager
- P22: father
- P25: mother
- P106: occupation
- P39: position held

### PLACE 관계 (10개)
- P36: capital
- P1376: capital of
- P17: country
- P47: shares border with
- P19: place of birth
- P20: place of death
- P551: residence
- P30: continent
- P38: currency
- P37: official language

## Popular/Recent 기준

### Popular 기준
- sitelinks > 30 (Wikipedia 언어별 페이지 수)
- statements > 50 (Wikidata 명제 수)
- 2020-2022년 Wikipedia 조회수 상위 엔티티

### Recent 기준
- 최근 250일 이내 수정된 트리플
- 최소 품질: sitelinks > 10, statements > 20

## 현재 상태

### ✅ 완료
- RippleEdits 코드베이스 분석
- 관계 타입 확장 (각 10개)
- Popular/Recent 기준 구현
- 샘플 데이터 생성
- RippleEdits 데이터 추출 (762개)

### ⚠️ 부분 완료
- 목표 대비 54.4% 수집 완료
- 일부 관계의 데이터 부족

### ❌ 미완료
- 직접 Wikidata 수집 (연결 문제)
- 일부 관계 데이터 부족

## 다음 단계

1. **데이터 보완**: 부족한 관계 추가 수집
2. **품질 검증**: 중복 제거 및 유효성 검사
3. **Metric 정의**: QA 쌍 생성을 위한 평가 기준 설정
4. **QA 쌍 생성**: 건국대 연구팀과 협력

## 연락처

프로젝트 관련 문의사항이나 추가 지원이 필요하시면 언제든지 연락 주세요.

---

**최종 업데이트**: 2025년 9월 17일  
**프로젝트 상태**: 데이터 수집 완료 (54.4%), 품질 검증 진행 중