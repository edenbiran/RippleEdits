"""
건국대 프로젝트용 데이터 추출기 (수정 버전)
목표: PERSON 400개 (Popular) + 400개 (Recent) = 800개
     PLACE 300개 (Popular) + 300개 (Recent) = 600개
     총 1,400개 트리플
"""

import json
from collections import defaultdict, Counter
from typing import Dict, List, Set
import os
from datetime import datetime

from konkuk_relations import PERSON_PROPS, PLACE_PROPS, RELATION_ID_TO_NAME


def load_rippleedits_data(file_path: str) -> List[Dict]:
    """RippleEdits 데이터 로드"""
    print(f"Loading {file_path}...")
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    print(f"Loaded {len(data)} examples")
    return data


def extract_konkuk_data_balanced():
    """건국대 요구사항에 맞게 균등 분배하여 데이터 추출"""
    
    # RippleEdits 관계명을 Wikidata Property ID로 매핑
    ripple_to_wikidata = {
        'COUNTRY_OF_CITIZENSHIP': 'P27',
        'SPOUSE': 'P26',
        'CHILD': 'P40',
        'SIBLING': 'P3373',
        'FATHER': 'P22',
        'MOTHER': 'P25',
        'OCCUPATION': 'P106',
        'POSITION_HELD': 'P39',
        'HEAD_OF_GOVERNMENT': 'P6',
        'HEAD_OF_STATE': 'P35',
        'DIRECTOR': 'P1037',
        
        'CAPITAL': 'P36',
        'CAPITAL_OF': 'P1376',
        'COUNTRY': 'P17',
        'PLACE_OF_BIRTH': 'P19',
        'PLACE_OF_DEATH': 'P20',
        'CONTINENT': 'P30',
        'CURRENCY': 'P38',
        'OFFICIAL_LANGUAGE': 'P37',
        'SHARES_BORDER_WITH': 'P47',  # RippleEdits에 없을 수 있음
        'RESIDENCE': 'P551',  # RippleEdits에 없을 수 있음
    }
    
    # 데이터 로드
    base_path = "/workspace/project/RippleEdits/data/benchmark"
    popular_data = load_rippleedits_data(os.path.join(base_path, "popular.json"))
    recent_data = load_rippleedits_data(os.path.join(base_path, "recent.json"))
    
    # 목표 수량 설정
    targets = {
        'person_popular': 400,  # 각 관계당 40개
        'person_recent': 400,   # 각 관계당 40개
        'place_popular': 300,   # 각 관계당 30개
        'place_recent': 300     # 각 관계당 30개
    }
    
    per_relation_targets = {
        'person_popular': targets['person_popular'] // len(PERSON_PROPS),  # 40개
        'person_recent': targets['person_recent'] // len(PERSON_PROPS),    # 40개
        'place_popular': targets['place_popular'] // len(PLACE_PROPS),     # 30개
        'place_recent': targets['place_recent'] // len(PLACE_PROPS)        # 30개
    }
    
    print(f"Target per relation: {per_relation_targets}")
    
    # 데이터 분류 및 추출
    result = {
        'person_popular': defaultdict(list),
        'person_recent': defaultdict(list),
        'place_popular': defaultdict(list),
        'place_recent': defaultdict(list)
    }
    
    # Popular 데이터 처리
    print("\nProcessing Popular data...")
    for example in popular_data:
        relation = example['edit']['relation']
        wikidata_prop = ripple_to_wikidata.get(relation)
        
        if wikidata_prop in PERSON_PROPS:
            if len(result['person_popular'][wikidata_prop]) < per_relation_targets['person_popular']:
                result['person_popular'][wikidata_prop].append({
                    'subject_id': example['edit']['subject_id'],
                    'relation': relation,
                    'relation_id': wikidata_prop,
                    'target_id': example['edit']['target_id'],
                    'original_target_id': example['edit'].get('original_fact', {}).get('target_id'),
                    'criteria_type': 'POPULAR',
                    'entity_type': 'PERSON'
                })
        elif wikidata_prop in PLACE_PROPS:
            if len(result['place_popular'][wikidata_prop]) < per_relation_targets['place_popular']:
                result['place_popular'][wikidata_prop].append({
                    'subject_id': example['edit']['subject_id'],
                    'relation': relation,
                    'relation_id': wikidata_prop,
                    'target_id': example['edit']['target_id'],
                    'original_target_id': example['edit'].get('original_fact', {}).get('target_id'),
                    'criteria_type': 'POPULAR',
                    'entity_type': 'PLACE'
                })
    
    # Recent 데이터 처리
    print("Processing Recent data...")
    for example in recent_data:
        relation = example['edit']['relation']
        wikidata_prop = ripple_to_wikidata.get(relation)
        
        if wikidata_prop in PERSON_PROPS:
            if len(result['person_recent'][wikidata_prop]) < per_relation_targets['person_recent']:
                result['person_recent'][wikidata_prop].append({
                    'subject_id': example['edit']['subject_id'],
                    'relation': relation,
                    'relation_id': wikidata_prop,
                    'target_id': example['edit']['target_id'],
                    'original_target_id': example['edit'].get('original_fact', {}).get('target_id'),
                    'criteria_type': 'RECENT',
                    'entity_type': 'PERSON'
                })
        elif wikidata_prop in PLACE_PROPS:
            if len(result['place_recent'][wikidata_prop]) < per_relation_targets['place_recent']:
                result['place_recent'][wikidata_prop].append({
                    'subject_id': example['edit']['subject_id'],
                    'relation': relation,
                    'relation_id': wikidata_prop,
                    'target_id': example['edit']['target_id'],
                    'original_target_id': example['edit'].get('original_fact', {}).get('target_id'),
                    'criteria_type': 'RECENT',
                    'entity_type': 'PLACE'
                })
    
    # 결과 통계
    print("\n=== Extraction Results ===")
    total_collected = 0
    
    for category, data in result.items():
        category_total = sum(len(relations) for relations in data.values())
        total_collected += category_total
        print(f"{category}: {category_total} (target: {targets[category]})")
        
        # 관계별 상세 통계
        for prop_id in (PERSON_PROPS if 'person' in category else PLACE_PROPS):
            count = len(data[prop_id])
            target = per_relation_targets[category]
            relation_name = RELATION_ID_TO_NAME.get(prop_id, prop_id)
            print(f"  {prop_id} ({relation_name}): {count}/{target}")
    
    print(f"\nTotal collected: {total_collected} (target: 1400)")
    
    # 플랫 리스트로 변환
    all_triples = []
    for category, data in result.items():
        for prop_id, triples in data.items():
            all_triples.extend(triples)
    
    return all_triples, result


def save_balanced_data(triples: List[Dict], detailed_result: Dict):
    """균등 분배된 데이터 저장"""
    
    # 메타데이터 생성
    metadata = {
        "collection_date": datetime.now().isoformat(),
        "data_source": "RippleEdits (popular.json + recent.json)",
        "total_triples": len(triples),
        "person_popular": len([t for t in triples if t['entity_type'] == 'PERSON' and t['criteria_type'] == 'POPULAR']),
        "person_recent": len([t for t in triples if t['entity_type'] == 'PERSON' and t['criteria_type'] == 'RECENT']),
        "place_popular": len([t for t in triples if t['entity_type'] == 'PLACE' and t['criteria_type'] == 'POPULAR']),
        "place_recent": len([t for t in triples if t['entity_type'] == 'PLACE' and t['criteria_type'] == 'RECENT']),
        "target_distribution": {
            "person_popular": 400,
            "person_recent": 400,
            "place_popular": 300,
            "place_recent": 300,
            "total_target": 1400
        },
        "relations_used": {
            "person": PERSON_PROPS,
            "place": PLACE_PROPS
        }
    }
    
    # 관계별 상세 통계
    relation_stats = {}
    for triple in triples:
        key = f"{triple['entity_type']}_{triple['criteria_type']}_{triple['relation_id']}"
        relation_stats[key] = relation_stats.get(key, 0) + 1
    
    metadata["relation_statistics"] = relation_stats
    
    # 데이터 구조
    data = {
        "metadata": metadata,
        "triples": triples
    }
    
    # 파일 저장
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"konkuk_balanced_data_{timestamp}.json"
    
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    
    print(f"\nBalanced data saved to {filename}")
    return filename


def main():
    """메인 실행 함수"""
    print("Konkuk Project - Balanced Data Extraction")
    print("=" * 50)
    
    # 균등 분배 데이터 추출
    triples, detailed_result = extract_konkuk_data_balanced()
    
    # 데이터 저장
    filename = save_balanced_data(triples, detailed_result)
    
    # 부족한 관계 확인
    print("\n=== Missing Relations Analysis ===")
    missing_relations = []
    
    for prop_id in PERSON_PROPS:
        popular_count = len(detailed_result['person_popular'][prop_id])
        recent_count = len(detailed_result['person_recent'][prop_id])
        relation_name = RELATION_ID_TO_NAME.get(prop_id, prop_id)
        
        if popular_count < 40 or recent_count < 40:
            missing_relations.append({
                'prop_id': prop_id,
                'relation_name': relation_name,
                'popular_count': popular_count,
                'recent_count': recent_count,
                'popular_needed': max(0, 40 - popular_count),
                'recent_needed': max(0, 40 - recent_count)
            })
    
    for prop_id in PLACE_PROPS:
        popular_count = len(detailed_result['place_popular'][prop_id])
        recent_count = len(detailed_result['place_recent'][prop_id])
        relation_name = RELATION_ID_TO_NAME.get(prop_id, prop_id)
        
        if popular_count < 30 or recent_count < 30:
            missing_relations.append({
                'prop_id': prop_id,
                'relation_name': relation_name,
                'popular_count': popular_count,
                'recent_count': recent_count,
                'popular_needed': max(0, 30 - popular_count),
                'recent_needed': max(0, 30 - recent_count)
            })
    
    if missing_relations:
        print("Relations that need more data:")
        for rel in missing_relations:
            print(f"  {rel['prop_id']} ({rel['relation_name']}):")
            print(f"    Popular: {rel['popular_count']} (need {rel['popular_needed']} more)")
            print(f"    Recent: {rel['recent_count']} (need {rel['recent_needed']} more)")
    else:
        print("All relations have sufficient data!")


if __name__ == "__main__":
    main()