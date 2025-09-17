"""
건국대 프로젝트용 샘플 데이터 생성기
실제 Wikidata 연결 문제로 인해 구조를 보여주기 위한 샘플 데이터 생성
"""

import json
from datetime import datetime
from typing import List, Dict
from dataclasses import dataclass

from konkuk_relations import (
    PERSON_PROPS, PLACE_PROPS, RELATION_ID_TO_NAME, RELATION_PROMPTS
)


@dataclass
class Triple:
    """원래 사실을 나타내는 트리플"""
    subject_id: str
    subject_label: str
    relation_id: str
    relation_name: str
    object_id: str
    object_label: str
    entity_type: str  # "PERSON" or "PLACE"
    criteria_type: str  # "POPULAR" or "RECENT"
    
    def to_dict(self):
        return {
            "subject_id": self.subject_id,
            "subject_label": self.subject_label,
            "relation_id": self.relation_id,
            "relation_name": self.relation_name,
            "object_id": self.object_id,
            "object_label": self.object_label,
            "entity_type": self.entity_type,
            "criteria_type": self.criteria_type,
            "prompt": RELATION_PROMPTS.get(self.relation_id, "").format(subject=self.subject_label)
        }


def generate_sample_person_data() -> List[Triple]:
    """샘플 사람 데이터 생성"""
    sample_data = []
    
    # PERSON POPULAR 샘플
    person_popular_samples = [
        ("Q38111", "Leonardo DiCaprio", "P27", "country of citizenship", "Q30", "United States of America"),
        ("Q38111", "Leonardo DiCaprio", "P106", "occupation", "Q33999", "actor"),
        ("Q5582", "Vincent van Gogh", "P19", "place of birth", "Q10056", "Groot-Zundert"),
        ("Q5582", "Vincent van Gogh", "P20", "place of death", "Q170826", "Auvers-sur-Oise"),
        ("Q9682", "Elizabeth II", "P39", "position held", "Q9134365", "monarch of the United Kingdom"),
        ("Q9682", "Elizabeth II", "P26", "spouse", "Q80976", "Prince Philip, Duke of Edinburgh"),
        ("Q1299", "The Beatles", "P1037", "director", "Q2643", "George Martin"),
        ("Q1299", "The Beatles", "P17", "country", "Q145", "United Kingdom"),
        ("Q5593", "Frida Kahlo", "P22", "father", "Q16149049", "Guillermo Kahlo"),
        ("Q5593", "Frida Kahlo", "P25", "mother", "Q16149050", "Matilde Calderón y González"),
        ("Q5593", "Frida Kahlo", "P3373", "sibling", "Q16149051", "Cristina Kahlo"),
        ("Q5593", "Frida Kahlo", "P40", "child", "Q16149052", "Diego Rivera Jr."),
        ("Q1234", "Sample Person 1", "P6", "head of government", "Q5678", "Sample Leader"),
        ("Q2345", "Sample Person 2", "P35", "head of state", "Q6789", "Sample President"),
    ]
    
    for subject_id, subject_label, relation_id, relation_name, object_id, object_label in person_popular_samples:
        sample_data.append(Triple(
            subject_id=subject_id,
            subject_label=subject_label,
            relation_id=relation_id,
            relation_name=relation_name,
            object_id=object_id,
            object_label=object_label,
            entity_type="PERSON",
            criteria_type="POPULAR"
        ))
    
    # PERSON RECENT 샘플
    person_recent_samples = [
        ("Q12345", "Recent Person 1", "P26", "spouse", "Q23456", "Recent Spouse 1"),
        ("Q23456", "Recent Person 2", "P40", "child", "Q34567", "Recent Child 1"),
        ("Q34567", "Recent Person 3", "P106", "occupation", "Q45678", "Recent Occupation 1"),
        ("Q45678", "Recent Person 4", "P39", "position held", "Q56789", "Recent Position 1"),
        ("Q56789", "Recent Person 5", "P22", "father", "Q67890", "Recent Father 1"),
        ("Q67890", "Recent Person 6", "P25", "mother", "Q78901", "Recent Mother 1"),
        ("Q78901", "Recent Person 7", "P3373", "sibling", "Q89012", "Recent Sibling 1"),
        ("Q89012", "Recent Person 8", "P1037", "director", "Q90123", "Recent Director 1"),
        ("Q90123", "Recent Person 9", "P6", "head of government", "Q01234", "Recent Leader 1"),
        ("Q01234", "Recent Person 10", "P35", "head of state", "Q12340", "Recent President 1"),
    ]
    
    for subject_id, subject_label, relation_id, relation_name, object_id, object_label in person_recent_samples:
        sample_data.append(Triple(
            subject_id=subject_id,
            subject_label=subject_label,
            relation_id=relation_id,
            relation_name=relation_name,
            object_id=object_id,
            object_label=object_label,
            entity_type="PERSON",
            criteria_type="RECENT"
        ))
    
    return sample_data


def generate_sample_place_data() -> List[Triple]:
    """샘플 장소 데이터 생성"""
    sample_data = []
    
    # PLACE POPULAR 샘플
    place_popular_samples = [
        ("Q30", "United States of America", "P36", "capital", "Q61", "Washington, D.C."),
        ("Q61", "Washington, D.C.", "P1376", "capital of", "Q30", "United States of America"),
        ("Q142", "France", "P36", "capital", "Q90", "Paris"),
        ("Q90", "Paris", "P17", "country", "Q142", "France"),
        ("Q145", "United Kingdom", "P47", "shares border with", "Q27", "Ireland"),
        ("Q183", "Germany", "P30", "continent", "Q46", "Europe"),
        ("Q96", "Mexico", "P38", "currency", "Q4730", "Mexican peso"),
        ("Q16", "Canada", "P37", "official language", "Q1860", "English"),
        ("Q668", "India", "P551", "residence", "Q1156", "Mumbai"),
        ("Q148", "China", "P19", "place of birth", "Q956", "Beijing"),
        ("Q155", "Brazil", "P20", "place of death", "Q8678", "Rio de Janeiro"),
    ]
    
    for subject_id, subject_label, relation_id, relation_name, object_id, object_label in place_popular_samples:
        sample_data.append(Triple(
            subject_id=subject_id,
            subject_label=subject_label,
            relation_id=relation_id,
            relation_name=relation_name,
            object_id=object_id,
            object_label=object_label,
            entity_type="PLACE",
            criteria_type="POPULAR"
        ))
    
    # PLACE RECENT 샘플
    place_recent_samples = [
        ("Q11111", "Recent City 1", "P36", "capital", "Q22222", "Recent Capital 1"),
        ("Q22222", "Recent City 2", "P1376", "capital of", "Q33333", "Recent Country 1"),
        ("Q33333", "Recent Country 1", "P17", "country", "Q44444", "Recent Region 1"),
        ("Q44444", "Recent Region 1", "P47", "shares border with", "Q55555", "Recent Neighbor 1"),
        ("Q55555", "Recent Place 1", "P30", "continent", "Q66666", "Recent Continent 1"),
        ("Q66666", "Recent Country 2", "P38", "currency", "Q77777", "Recent Currency 1"),
        ("Q77777", "Recent Nation 1", "P37", "official language", "Q88888", "Recent Language 1"),
        ("Q88888", "Recent City 3", "P551", "residence", "Q99999", "Recent Resident 1"),
        ("Q99999", "Recent Location 1", "P19", "place of birth", "Q10101", "Recent Birthplace 1"),
        ("Q10101", "Recent Area 1", "P20", "place of death", "Q20202", "Recent Deathplace 1"),
    ]
    
    for subject_id, subject_label, relation_id, relation_name, object_id, object_label in place_recent_samples:
        sample_data.append(Triple(
            subject_id=subject_id,
            subject_label=subject_label,
            relation_id=relation_id,
            relation_name=relation_name,
            object_id=object_id,
            object_label=object_label,
            entity_type="PLACE",
            criteria_type="RECENT"
        ))
    
    return sample_data


def generate_sample_data():
    """전체 샘플 데이터 생성"""
    print("Generating sample data for Konkuk project...")
    
    # 샘플 데이터 생성
    person_data = generate_sample_person_data()
    place_data = generate_sample_place_data()
    
    all_triples = person_data + place_data
    
    # 메타데이터 생성
    metadata = {
        "collection_date": datetime.now().isoformat(),
        "data_type": "SAMPLE",
        "total_triples": len(all_triples),
        "person_popular": len([t for t in all_triples if t.entity_type == "PERSON" and t.criteria_type == "POPULAR"]),
        "person_recent": len([t for t in all_triples if t.entity_type == "PERSON" and t.criteria_type == "RECENT"]),
        "place_popular": len([t for t in all_triples if t.entity_type == "PLACE" and t.criteria_type == "POPULAR"]),
        "place_recent": len([t for t in all_triples if t.entity_type == "PLACE" and t.criteria_type == "RECENT"]),
        "relations_used": {
            "person": PERSON_PROPS,
            "place": PLACE_PROPS
        },
        "note": "This is sample data to demonstrate the structure. Real data collection requires Wikidata SPARQL access."
    }
    
    # 데이터 구조
    data = {
        "metadata": metadata,
        "triples": [triple.to_dict() for triple in all_triples]
    }
    
    # 파일 저장
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"konkuk_sample_data_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"Sample data saved to {filename}")
    
    # 통계 출력
    print("\n=== Sample Data Statistics ===")
    print(f"Total triples: {len(all_triples)}")
    print(f"PERSON POPULAR: {metadata['person_popular']}")
    print(f"PERSON RECENT: {metadata['person_recent']}")
    print(f"PLACE POPULAR: {metadata['place_popular']}")
    print(f"PLACE RECENT: {metadata['place_recent']}")
    
    # 관계별 통계
    print("\n=== Relation Statistics ===")
    relation_stats = {}
    for triple in all_triples:
        key = f"{triple.entity_type}_{triple.relation_name}"
        relation_stats[key] = relation_stats.get(key, 0) + 1
    
    for relation, count in sorted(relation_stats.items()):
        print(f"{relation}: {count}")
    
    return data


if __name__ == "__main__":
    generate_sample_data()