"""
건국대 프로젝트용 최신 데이터 수집기
- Recent: 2023년 9월 ~ 현재 수정된 트리플
- Popular: 2022-2025년 기준 인기 엔티티
- 각 타입당 15개 관계, 관계당 30개씩 균등 분배
"""

import json
import requests
import time
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from dataclasses import dataclass
from tqdm import tqdm
import random

from konkuk_relations_expanded import (
    PERSON_PROPS, PLACE_PROPS, PERSON_TYPES, PLACE_TYPES,
    POPULAR_CRITERIA, RECENT_CRITERIA, BENCHMARK_TARGETS,
    RELATION_ID_TO_NAME, RELATION_PROMPTS, PER_RELATION_TARGET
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


class LatestWikidataCollector:
    """최신 기준으로 Wikidata에서 데이터를 수집하는 클래스"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'KonkukProject-Latest/1.0 (https://example.com/contact)'
        })
        
    def sparql_query(self, query: str, max_retries: int = 3) -> Optional[Dict]:
        """SPARQL 쿼리 실행 (개선된 에러 처리)"""
        url = "https://query.wikidata.org/sparql"
        
        for attempt in range(max_retries):
            try:
                print(f"Executing SPARQL query (attempt {attempt + 1})...")
                response = self.session.get(
                    url,
                    params={'query': query, 'format': 'json'},
                    timeout=120  # 더 긴 타임아웃
                )
                response.raise_for_status()
                result = response.json()
                print(f"Query successful, got {len(result.get('results', {}).get('bindings', []))} results")
                return result
            except requests.exceptions.Timeout:
                print(f"Query timeout (attempt {attempt + 1})")
                if attempt < max_retries - 1:
                    time.sleep(10 * (attempt + 1))
            except requests.exceptions.RequestException as e:
                print(f"Query failed (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5 * (attempt + 1))
            except Exception as e:
                print(f"Unexpected error (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5 * (attempt + 1))
        
        print("All query attempts failed")
        return None
    
    def get_popular_people_2022_2025(self, limit: int = 1000) -> List[Dict]:
        """2022-2025년 기준 Popular 사람 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?sitelinks ?statements WHERE {{
          ?item wdt:P31 wd:Q5 ;
                wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          # 더 엄격한 Popular 기준 (2022-2025)
          FILTER(?sitelinks > {POPULAR_CRITERIA['min_sitelinks']})
          FILTER(?statements > {POPULAR_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?sitelinks) DESC(?statements)
        LIMIT {limit}
        """
        
        result = self.sparql_query(query)
        if not result:
            return []
            
        entities = []
        for binding in result['results']['bindings']:
            entities.append({
                'id': binding['item']['value'].split('/')[-1],
                'label': binding['itemLabel']['value'],
                'sitelinks': int(binding['sitelinks']['value']),
                'statements': int(binding['statements']['value'])
            })
        
        return entities
    
    def get_popular_places_2022_2025(self, limit: int = 1000) -> List[Dict]:
        """2022-2025년 기준 Popular 장소 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?sitelinks ?statements WHERE {{
          {{
            ?item wdt:P31/wdt:P279* wd:Q515 .  # city
          }} UNION {{
            ?item wdt:P31/wdt:P279* wd:Q6256 . # country
          }} UNION {{
            ?item wdt:P31/wdt:P279* wd:Q82794 . # geographic region
          }}
          
          ?item wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          # 더 엄격한 Popular 기준 (2022-2025)
          FILTER(?sitelinks > {POPULAR_CRITERIA['min_sitelinks']})
          FILTER(?statements > {POPULAR_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?sitelinks) DESC(?statements)
        LIMIT {limit}
        """
        
        result = self.sparql_query(query)
        if not result:
            return []
            
        entities = []
        for binding in result['results']['bindings']:
            entities.append({
                'id': binding['item']['value'].split('/')[-1],
                'label': binding['itemLabel']['value'],
                'sitelinks': int(binding['sitelinks']['value']),
                'statements': int(binding['statements']['value'])
            })
        
        return entities
    
    def get_recent_people_2023_2025(self, limit: int = 1000) -> List[Dict]:
        """2023년 9월 ~ 현재 수정된 사람 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?modified WHERE {{
          ?item wdt:P31 wd:Q5 ;
                schema:dateModified ?modified ;
                wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          # Recent 기준: 2023년 9월 이후 수정
          FILTER(?modified >= "2023-09-01T00:00:00Z"^^xsd:dateTime)
          FILTER(?modified <= "2025-09-17T23:59:59Z"^^xsd:dateTime)
          
          # 최소 품질 기준
          FILTER(?sitelinks > {RECENT_CRITERIA['min_sitelinks']})
          FILTER(?statements > {RECENT_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?modified)
        LIMIT {limit}
        """
        
        result = self.sparql_query(query)
        if not result:
            return []
            
        entities = []
        for binding in result['results']['bindings']:
            entities.append({
                'id': binding['item']['value'].split('/')[-1],
                'label': binding['itemLabel']['value'],
                'modified': binding['modified']['value']
            })
        
        return entities
    
    def get_recent_places_2023_2025(self, limit: int = 1000) -> List[Dict]:
        """2023년 9월 ~ 현재 수정된 장소 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?modified WHERE {{
          {{
            ?item wdt:P31/wdt:P279* wd:Q515 .  # city
          }} UNION {{
            ?item wdt:P31/wdt:P279* wd:Q6256 . # country
          }} UNION {{
            ?item wdt:P31/wdt:P279* wd:Q82794 . # geographic region
          }}
          
          ?item schema:dateModified ?modified ;
                wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          # Recent 기준: 2023년 9월 이후 수정
          FILTER(?modified >= "2023-09-01T00:00:00Z"^^xsd:dateTime)
          FILTER(?modified <= "2025-09-17T23:59:59Z"^^xsd:dateTime)
          
          # 최소 품질 기준
          FILTER(?sitelinks > {RECENT_CRITERIA['min_sitelinks']})
          FILTER(?statements > {RECENT_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?modified)
        LIMIT {limit}
        """
        
        result = self.sparql_query(query)
        if not result:
            return []
            
        entities = []
        for binding in result['results']['bindings']:
            entities.append({
                'id': binding['item']['value'].split('/')[-1],
                'label': binding['itemLabel']['value'],
                'modified': binding['modified']['value']
            })
        
        return entities
    
    def get_entity_relations_balanced(self, entity_id: str, relation_props: List[str], 
                                    target_per_relation: int = PER_RELATION_TARGET) -> Dict[str, List[Dict]]:
        """특정 엔티티의 관계들을 균등하게 가져오기"""
        relations_data = {}
        
        for prop in relation_props:
            query = f"""
            SELECT ?object ?objectLabel WHERE {{
              wd:{entity_id} wdt:{prop} ?object .
              SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
            }}
            LIMIT 5
            """
            
            result = self.sparql_query(query)
            if result and result['results']['bindings']:
                relations_data[prop] = []
                for binding in result['results']['bindings']:
                    relations_data[prop].append({
                        'relation_id': prop,
                        'relation_name': RELATION_ID_TO_NAME.get(prop, prop),
                        'object_id': binding['object']['value'].split('/')[-1],
                        'object_label': binding['objectLabel']['value']
                    })
                    
                    # 각 관계당 최대 3개까지만 (나중에 균등 분배)
                    if len(relations_data[prop]) >= 3:
                        break
            
            time.sleep(0.5)  # Rate limiting
        
        return relations_data


class KonkukLatestCollector:
    """건국대 프로젝트용 최신 데이터 수집기"""
    
    def __init__(self):
        self.wikidata = LatestWikidataCollector()
        self.collected_triples = []
    
    def collect_balanced_data(self) -> List[Triple]:
        """균등 분배된 최신 데이터 수집"""
        print("Starting latest data collection with balanced distribution...")
        
        all_triples = []
        
        # 1. PERSON POPULAR 수집
        print(f"\n=== Collecting PERSON POPULAR (target: {BENCHMARK_TARGETS['person_popular']}) ===")
        person_popular = self.collect_person_data_balanced("POPULAR", BENCHMARK_TARGETS['person_popular'])
        all_triples.extend(person_popular)
        
        # 2. PERSON RECENT 수집
        print(f"\n=== Collecting PERSON RECENT (target: {BENCHMARK_TARGETS['person_recent']}) ===")
        person_recent = self.collect_person_data_balanced("RECENT", BENCHMARK_TARGETS['person_recent'])
        all_triples.extend(person_recent)
        
        # 3. PLACE POPULAR 수집
        print(f"\n=== Collecting PLACE POPULAR (target: {BENCHMARK_TARGETS['place_popular']}) ===")
        place_popular = self.collect_place_data_balanced("POPULAR", BENCHMARK_TARGETS['place_popular'])
        all_triples.extend(place_popular)
        
        # 4. PLACE RECENT 수집
        print(f"\n=== Collecting PLACE RECENT (target: {BENCHMARK_TARGETS['place_recent']}) ===")
        place_recent = self.collect_place_data_balanced("RECENT", BENCHMARK_TARGETS['place_recent'])
        all_triples.extend(place_recent)
        
        print(f"\nTotal collected: {len(all_triples)} triples (target: {BENCHMARK_TARGETS['total']})")
        return all_triples
    
    def collect_person_data_balanced(self, criteria_type: str, target_count: int) -> List[Triple]:
        """사람 관련 데이터를 균등 분배로 수집"""
        print(f"Collecting PERSON data ({criteria_type})...")
        
        # 엔티티 수집
        if criteria_type == "POPULAR":
            entities = self.wikidata.get_popular_people_2022_2025(limit=target_count * 2)
        else:  # RECENT
            entities = self.wikidata.get_recent_people_2023_2025(limit=target_count * 2)
        
        if not entities:
            print("No entities found!")
            return []
        
        print(f"Found {len(entities)} candidate entities")
        
        # 관계별 수집 목표
        per_relation_target = target_count // len(PERSON_PROPS)
        print(f"Target per relation: {per_relation_target}")
        
        # 관계별 수집 카운터
        relation_counts = {prop: 0 for prop in PERSON_PROPS}
        triples = []
        
        # 엔티티를 섞어서 다양성 확보
        random.shuffle(entities)
        
        for entity in tqdm(entities, desc=f"Processing PERSON {criteria_type}"):
            if len(triples) >= target_count:
                break
                
            # 이 엔티티에서 부족한 관계들만 수집
            needed_relations = [prop for prop, count in relation_counts.items() 
                              if count < per_relation_target]
            
            if not needed_relations:
                continue
                
            relations_data = self.wikidata.get_entity_relations_balanced(
                entity['id'], needed_relations, per_relation_target
            )
            
            # 각 관계에서 하나씩만 선택 (균등 분배)
            for prop in needed_relations:
                if prop in relations_data and relations_data[prop]:
                    if relation_counts[prop] < per_relation_target:
                        rel = relations_data[prop][0]  # 첫 번째 관계만 선택
                        triple = Triple(
                            subject_id=entity['id'],
                            subject_label=entity['label'],
                            relation_id=rel['relation_id'],
                            relation_name=rel['relation_name'],
                            object_id=rel['object_id'],
                            object_label=rel['object_label'],
                            entity_type="PERSON",
                            criteria_type=criteria_type
                        )
                        triples.append(triple)
                        relation_counts[rel['relation_id']] += 1
            
            time.sleep(0.3)  # Rate limiting
        
        # 수집 결과 출력
        print(f"Collected {len(triples)} PERSON {criteria_type} triples")
        for prop, count in relation_counts.items():
            relation_name = RELATION_ID_TO_NAME.get(prop, prop)
            print(f"  {prop} ({relation_name}): {count}/{per_relation_target}")
        
        return triples
    
    def collect_place_data_balanced(self, criteria_type: str, target_count: int) -> List[Triple]:
        """장소 관련 데이터를 균등 분배로 수집"""
        print(f"Collecting PLACE data ({criteria_type})...")
        
        # 엔티티 수집
        if criteria_type == "POPULAR":
            entities = self.wikidata.get_popular_places_2022_2025(limit=target_count * 2)
        else:  # RECENT
            entities = self.wikidata.get_recent_places_2023_2025(limit=target_count * 2)
        
        if not entities:
            print("No entities found!")
            return []
        
        print(f"Found {len(entities)} candidate entities")
        
        # 관계별 수집 목표
        per_relation_target = target_count // len(PLACE_PROPS)
        print(f"Target per relation: {per_relation_target}")
        
        # 관계별 수집 카운터
        relation_counts = {prop: 0 for prop in PLACE_PROPS}
        triples = []
        
        # 엔티티를 섞어서 다양성 확보
        random.shuffle(entities)
        
        for entity in tqdm(entities, desc=f"Processing PLACE {criteria_type}"):
            if len(triples) >= target_count:
                break
                
            # 이 엔티티에서 부족한 관계들만 수집
            needed_relations = [prop for prop, count in relation_counts.items() 
                              if count < per_relation_target]
            
            if not needed_relations:
                continue
                
            relations_data = self.wikidata.get_entity_relations_balanced(
                entity['id'], needed_relations, per_relation_target
            )
            
            # 각 관계에서 하나씩만 선택 (균등 분배)
            for prop in needed_relations:
                if prop in relations_data and relations_data[prop]:
                    if relation_counts[prop] < per_relation_target:
                        rel = relations_data[prop][0]  # 첫 번째 관계만 선택
                        triple = Triple(
                            subject_id=entity['id'],
                            subject_label=entity['label'],
                            relation_id=rel['relation_id'],
                            relation_name=rel['relation_name'],
                            object_id=rel['object_id'],
                            object_label=rel['object_label'],
                            entity_type="PLACE",
                            criteria_type=criteria_type
                        )
                        triples.append(triple)
                        relation_counts[rel['relation_id']] += 1
            
            time.sleep(0.3)  # Rate limiting
        
        # 수집 결과 출력
        print(f"Collected {len(triples)} PLACE {criteria_type} triples")
        for prop, count in relation_counts.items():
            relation_name = RELATION_ID_TO_NAME.get(prop, prop)
            print(f"  {prop} ({relation_name}): {count}/{per_relation_target}")
        
        return triples
    
    def save_data(self, triples: List[Triple], filename: str):
        """데이터를 JSON 파일로 저장"""
        data = {
            "metadata": {
                "collection_date": datetime.now().isoformat(),
                "data_source": "Wikidata SPARQL (Latest 2023-2025)",
                "total_triples": len(triples),
                "person_popular": len([t for t in triples if t.entity_type == "PERSON" and t.criteria_type == "POPULAR"]),
                "person_recent": len([t for t in triples if t.entity_type == "PERSON" and t.criteria_type == "RECENT"]),
                "place_popular": len([t for t in triples if t.entity_type == "PLACE" and t.criteria_type == "POPULAR"]),
                "place_recent": len([t for t in triples if t.entity_type == "PLACE" and t.criteria_type == "RECENT"]),
                "criteria": {
                    "popular": POPULAR_CRITERIA,
                    "recent": RECENT_CRITERIA
                },
                "relations_used": {
                    "person": PERSON_PROPS,
                    "place": PLACE_PROPS
                },
                "targets": BENCHMARK_TARGETS
            },
            "triples": [triple.to_dict() for triple in triples]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Data saved to {filename}")


def main():
    """메인 실행 함수"""
    print("Konkuk Project - Latest Data Collection (2023-2025)")
    print("=" * 60)
    print(f"Target: {BENCHMARK_TARGETS['total']} triples")
    print(f"PERSON relations: {len(PERSON_PROPS)}")
    print(f"PLACE relations: {len(PLACE_PROPS)}")
    print(f"Per relation target: {PER_RELATION_TARGET}")
    
    collector = KonkukLatestCollector()
    
    # 최신 데이터 수집
    triples = collector.collect_balanced_data()
    
    # 데이터 저장
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"konkuk_latest_data_{timestamp}.json"
    collector.save_data(triples, filename)
    
    # 최종 통계
    print("\n=== Final Collection Statistics ===")
    print(f"Total triples: {len(triples)} (target: {BENCHMARK_TARGETS['total']})")
    
    for entity_type in ["PERSON", "PLACE"]:
        for criteria_type in ["POPULAR", "RECENT"]:
            count = len([t for t in triples if t.entity_type == entity_type and t.criteria_type == criteria_type])
            target = BENCHMARK_TARGETS[f"{entity_type.lower()}_{criteria_type.lower()}"]
            print(f"{entity_type} {criteria_type}: {count}/{target}")


if __name__ == "__main__":
    main()