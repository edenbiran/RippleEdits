"""
건국대 프로젝트용 원래 사실(편집 대상) 데이터 수집기 v2
더 단순하고 안정적인 SPARQL 쿼리 사용
"""

import json
import requests
import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple, Optional
from dataclasses import dataclass
from tqdm import tqdm
import time

from konkuk_relations import (
    PERSON_PROPS, PLACE_PROPS, PERSON_TYPES, PLACE_TYPES,
    POPULAR_CRITERIA, RECENT_CRITERIA, BENCHMARK_TARGETS,
    RELATION_ID_TO_NAME, RELATION_PROMPTS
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


class WikidataCollector:
    """Wikidata에서 데이터를 수집하는 클래스"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'KonkukProject/1.0 (https://example.com/contact)'
        })
        
    def sparql_query(self, query: str, max_retries: int = 3) -> Optional[Dict]:
        """SPARQL 쿼리 실행"""
        url = "https://query.wikidata.org/sparql"
        
        for attempt in range(max_retries):
            try:
                response = self.session.get(
                    url,
                    params={'query': query, 'format': 'json'},
                    timeout=60
                )
                response.raise_for_status()
                return response.json()
            except Exception as e:
                print(f"SPARQL query failed (attempt {attempt + 1}): {e}")
                if attempt < max_retries - 1:
                    time.sleep(5 * (attempt + 1))  # longer backoff
                else:
                    return None
    
    def get_popular_people(self, limit: int = 500) -> List[Dict]:
        """Popular 기준으로 사람 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?sitelinks ?statements WHERE {{
          ?item wdt:P31 wd:Q5 ;
                wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          FILTER(?sitelinks > {POPULAR_CRITERIA['min_sitelinks']})
          FILTER(?statements > {POPULAR_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?sitelinks)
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
    
    def get_popular_places(self, limit: int = 500) -> List[Dict]:
        """Popular 기준으로 장소 엔티티 수집"""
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
          
          FILTER(?sitelinks > {POPULAR_CRITERIA['min_sitelinks']})
          FILTER(?statements > {POPULAR_CRITERIA['min_statements']})
          
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
        }}
        ORDER BY DESC(?sitelinks)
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
    
    def get_recent_people(self, limit: int = 500) -> List[Dict]:
        """Recent 기준으로 사람 엔티티 수집"""
        query = f"""
        SELECT DISTINCT ?item ?itemLabel ?modified WHERE {{
          ?item wdt:P31 wd:Q5 ;
                schema:dateModified ?modified ;
                wikibase:sitelinks ?sitelinks ;
                wikibase:statements ?statements .
          
          BIND(NOW() - ?modified AS ?days_ago)
          FILTER(?days_ago < {RECENT_CRITERIA['recent_days']})
          
          FILTER(?sitelinks > 10)
          FILTER(?statements > 20)
          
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
    
    def get_recent_places(self, limit: int = 500) -> List[Dict]:
        """Recent 기준으로 장소 엔티티 수집"""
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
          
          BIND(NOW() - ?modified AS ?days_ago)
          FILTER(?days_ago < {RECENT_CRITERIA['recent_days']})
          
          FILTER(?sitelinks > 10)
          FILTER(?statements > 20)
          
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
    
    def get_entity_relations(self, entity_id: str, relation_props: List[str]) -> List[Dict]:
        """특정 엔티티의 관계들 가져오기"""
        relations = []
        
        for prop in relation_props:
            query = f"""
            SELECT ?object ?objectLabel WHERE {{
              wd:{entity_id} wdt:{prop} ?object .
              SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en". }}
            }}
            LIMIT 3
            """
            
            result = self.sparql_query(query)
            if result and result['results']['bindings']:
                # 첫 번째 객체만 선택
                binding = result['results']['bindings'][0]
                relations.append({
                    'relation_id': prop,
                    'relation_name': RELATION_ID_TO_NAME.get(prop, prop),
                    'object_id': binding['object']['value'].split('/')[-1],
                    'object_label': binding['objectLabel']['value']
                })
                break  # 한 엔티티당 하나의 관계만
            
            time.sleep(0.2)  # Rate limiting
        
        return relations


class KonkukDataCollector:
    """건국대 프로젝트용 메인 데이터 수집기"""
    
    def __init__(self):
        self.wikidata = WikidataCollector()
        self.collected_triples = []
    
    def collect_person_data(self, criteria_type: str, target_count: int) -> List[Triple]:
        """사람 관련 데이터 수집"""
        print(f"Collecting PERSON data ({criteria_type})...")
        
        if criteria_type == "POPULAR":
            entities = self.wikidata.get_popular_people(limit=target_count * 3)
        else:  # RECENT
            entities = self.wikidata.get_recent_people(limit=target_count * 3)
        
        print(f"Found {len(entities)} candidate entities")
        
        triples = []
        relation_counts = {prop: 0 for prop in PERSON_PROPS}
        max_per_relation = max(1, target_count // len(PERSON_PROPS))
        
        for entity in tqdm(entities, desc=f"Processing PERSON {criteria_type}"):
            if len(triples) >= target_count:
                break
                
            relations = self.wikidata.get_entity_relations(entity['id'], PERSON_PROPS)
            
            for rel in relations:
                if relation_counts[rel['relation_id']] < max_per_relation:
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
                    break  # 한 엔티티당 하나의 관계만
            
            time.sleep(0.3)  # Rate limiting
        
        print(f"Collected {len(triples)} PERSON {criteria_type} triples")
        return triples
    
    def collect_place_data(self, criteria_type: str, target_count: int) -> List[Triple]:
        """장소 관련 데이터 수집"""
        print(f"Collecting PLACE data ({criteria_type})...")
        
        if criteria_type == "POPULAR":
            entities = self.wikidata.get_popular_places(limit=target_count * 3)
        else:  # RECENT
            entities = self.wikidata.get_recent_places(limit=target_count * 3)
        
        print(f"Found {len(entities)} candidate entities")
        
        triples = []
        relation_counts = {prop: 0 for prop in PLACE_PROPS}
        max_per_relation = max(1, target_count // len(PLACE_PROPS))
        
        for entity in tqdm(entities, desc=f"Processing PLACE {criteria_type}"):
            if len(triples) >= target_count:
                break
                
            relations = self.wikidata.get_entity_relations(entity['id'], PLACE_PROPS)
            
            for rel in relations:
                if relation_counts[rel['relation_id']] < max_per_relation:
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
                    break  # 한 엔티티당 하나의 관계만
            
            time.sleep(0.3)  # Rate limiting
        
        print(f"Collected {len(triples)} PLACE {criteria_type} triples")
        return triples
    
    def collect_sample_data(self) -> List[Triple]:
        """샘플 데이터 수집 (작은 규모로 테스트)"""
        print("Starting sample data collection...")
        
        all_triples = []
        
        # 작은 규모로 테스트
        sample_targets = {
            "person_popular": 50,
            "person_recent": 50,
            "place_popular": 30,
            "place_recent": 30
        }
        
        # PERSON data collection
        person_popular = self.collect_person_data("POPULAR", sample_targets["person_popular"])
        person_recent = self.collect_person_data("RECENT", sample_targets["person_recent"])
        
        # PLACE data collection  
        place_popular = self.collect_place_data("POPULAR", sample_targets["place_popular"])
        place_recent = self.collect_place_data("RECENT", sample_targets["place_recent"])
        
        all_triples.extend(person_popular)
        all_triples.extend(person_recent)
        all_triples.extend(place_popular)
        all_triples.extend(place_recent)
        
        print(f"Total collected: {len(all_triples)} triples")
        return all_triples
    
    def save_data(self, triples: List[Triple], filename: str):
        """데이터를 JSON 파일로 저장"""
        data = {
            "metadata": {
                "collection_date": datetime.now().isoformat(),
                "total_triples": len(triples),
                "person_popular": len([t for t in triples if t.entity_type == "PERSON" and t.criteria_type == "POPULAR"]),
                "person_recent": len([t for t in triples if t.entity_type == "PERSON" and t.criteria_type == "RECENT"]),
                "place_popular": len([t for t in triples if t.entity_type == "PLACE" and t.criteria_type == "POPULAR"]),
                "place_recent": len([t for t in triples if t.entity_type == "PLACE" and t.criteria_type == "RECENT"]),
                "relations_used": {
                    "person": PERSON_PROPS,
                    "place": PLACE_PROPS
                }
            },
            "triples": [triple.to_dict() for triple in triples]
        }
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        print(f"Data saved to {filename}")


def main():
    """메인 실행 함수"""
    collector = KonkukDataCollector()
    
    # 샘플 데이터 수집 (테스트용)
    triples = collector.collect_sample_data()
    
    # 데이터 저장
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"konkuk_sample_facts_{timestamp}.json"
    collector.save_data(triples, filename)
    
    # 통계 출력
    print("\n=== Collection Statistics ===")
    print(f"Total triples: {len(triples)}")
    
    for entity_type in ["PERSON", "PLACE"]:
        for criteria_type in ["POPULAR", "RECENT"]:
            count = len([t for t in triples if t.entity_type == entity_type and t.criteria_type == criteria_type])
            print(f"{entity_type} {criteria_type}: {count}")
    
    # 관계별 통계
    print("\n=== Relation Statistics ===")
    relation_stats = {}
    for triple in triples:
        key = f"{triple.entity_type}_{triple.relation_name}"
        relation_stats[key] = relation_stats.get(key, 0) + 1
    
    for relation, count in sorted(relation_stats.items()):
        print(f"{relation}: {count}")


if __name__ == "__main__":
    main()