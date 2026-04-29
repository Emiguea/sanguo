import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import jieba
import jieba.posseg as pseg
from graph.knowledge_data import SanguoKnowledgeData
from graph.data_model import RELATIONSHIP_TYPES, ENTITY_TYPES

class QuestionParser:
    def __init__(self):
        self.knowledge_data = SanguoKnowledgeData()
        self._build_entity_dictionary()
        self._build_relationship_keywords()
        self._build_question_templates()
    
    def _build_entity_dictionary(self):
        self.entity_dict = {}
        
        for person in self.knowledge_data.persons:
            self.entity_dict[person['name']] = 'Person'
            if 'alias' in person:
                aliases = person['alias'].split('、')
                for alias in aliases:
                    self.entity_dict[alias] = 'Person'
        
        for battle in self.knowledge_data.battles:
            self.entity_dict[battle['name']] = 'Battle'
        
        for place in self.knowledge_data.places:
            self.entity_dict[place['name']] = 'Place'
        
        for event in self.knowledge_data.events:
            self.entity_dict[event['name']] = 'Event'
        
        for entity in self.entity_dict:
            jieba.add_word(entity)
    
    def _build_relationship_keywords(self):
        self.rel_keywords = {
            '父子': ['父亲', '儿子', '父子关系', '是谁的儿子', '是谁的父亲'],
            '兄弟': ['兄弟', '哥哥', '弟弟', '结拜兄弟'],
            '君臣': ['君主', '臣子', '部下', '手下', '主公', '丞相', '将军'],
            '敌对': ['敌人', '对手', '敌对', '攻打', '讨伐'],
            '盟友': ['盟友', '联盟', '联合', '孙刘联盟'],
            '参与': ['参加', '参与', '在', '中'],
            '指挥': ['指挥', '领导', '主帅', '主将'],
            '胜利方': ['胜利', '获胜', '赢了', '谁赢了'],
            '失败方': ['失败', '战败', '输了', '谁输了'],
            '出生地': ['出生', '出生地', '哪里人'],
            '活动地': ['活动', '居住', '都城'],
            '发生在': ['发生', '地点', '在哪里'],
            '导致': ['导致', '引发', '引起', '原因'],
            '引发': ['引发', '导致', '引起']
        }
        
        self.multi_hop_keywords = {
            'shortest_path': ['几层关系', '多少层关系', '隔了几层', '中间经过', '连接路径', '最短路径'],
            'chain_effect': ['影响了', '导致了', '引发了', '后续', '连锁反应', '影响哪些', '导致哪些'],
            'multi_path': ['路径', '经过哪些', '从...到', '到...经过']
        }
        
        for rel_type, keywords in self.rel_keywords.items():
            for keyword in keywords:
                jieba.add_word(keyword)
    
    def _build_question_templates(self):
        self.question_templates = [
            {
                'pattern': ['谁', '的', '什么'],
                'intent': 'entity_attribute',
                'description': '查询实体属性'
            },
            {
                'pattern': ['什么', '是', '谁'],
                'intent': 'entity_info',
                'description': '查询实体信息'
            },
            {
                'pattern': ['谁', '和', '谁', '关系'],
                'intent': 'person_relation',
                'description': '查询人物关系'
            },
            {
                'pattern': ['谁', '是', '谁', '的'],
                'intent': 'person_relation',
                'description': '查询人物关系'
            },
            {
                'pattern': ['谁', '参与', '什么'],
                'intent': 'battle_participant',
                'description': '查询战役参与者'
            },
            {
                'pattern': ['什么', '战役', '谁'],
                'intent': 'battle_info',
                'description': '查询战役信息'
            },
            {
                'pattern': ['谁', '赢了', '什么'],
                'intent': 'battle_victor',
                'description': '查询战役胜利方'
            },
            {
                'pattern': ['什么', '导致', '什么'],
                'intent': 'battle_cause_effect',
                'description': '查询战役因果关系'
            },
            {
                'pattern': ['谁', '的', '父亲'],
                'intent': 'person_father',
                'description': '查询人物父亲'
            },
            {
                'pattern': ['谁', '的', '兄弟'],
                'intent': 'person_brother',
                'description': '查询人物兄弟'
            },
            {
                'pattern': ['谁', '的', '主公'],
                'intent': 'person_ruler',
                'description': '查询人物主公'
            },
            {
                'pattern': ['谁', '的', '部下'],
                'intent': 'person_subject',
                'description': '查询人物部下'
            },
            {
                'pattern': ['什么', '地方', '发生', '什么'],
                'intent': 'place_event',
                'description': '查询地点发生的事件'
            },
            {
                'pattern': ['什么', '事件', '发生', '在'],
                'intent': 'event_place',
                'description': '查询事件发生地点'
            }
        ]
    
    def extract_entities(self, question):
        entities = []
        
        words = pseg.cut(question)
        for word, flag in words:
            if word in self.entity_dict:
                entities.append({
                    'word': word,
                    'type': self.entity_dict[word]
                })
        
        return entities
    
    def extract_relationships(self, question):
        relationships = []
        
        for rel_type, keywords in self.rel_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    relationships.append({
                        'type': rel_type,
                        'keyword': keyword
                    })
                    break
        
        return relationships
    
    def detect_multi_hop(self, question):
        multi_hop_type = None
        for hop_type, keywords in self.multi_hop_keywords.items():
            for keyword in keywords:
                if keyword in question:
                    multi_hop_type = hop_type
                    break
            if multi_hop_type:
                break
        return multi_hop_type
    
    def determine_intent(self, question, entities, relationships):
        intent = {
            'type': 'unknown',
            'entities': entities,
            'relationships': relationships,
            'query_type': None,
            'multi_hop': None
        }
        
        multi_hop_type = self.detect_multi_hop(question)
        if multi_hop_type:
            intent['multi_hop'] = multi_hop_type
            
            if multi_hop_type == 'shortest_path' and len(entities) >= 2:
                intent['type'] = 'shortest_path'
                return intent
            elif multi_hop_type == 'chain_effect' and len(entities) >= 1:
                intent['type'] = 'chain_effect'
                return intent
            elif multi_hop_type == 'multi_path' and len(entities) >= 2:
                intent['type'] = 'multi_path'
                return intent
        
        if len(entities) == 0:
            intent['type'] = 'no_entity'
            return intent
        
        if len(relationships) > 0:
            rel_type = relationships[0]['type']
            
            if rel_type in ['父子', '兄弟', '君臣', '敌对', '盟友']:
                intent['type'] = 'person_relation'
                intent['query_type'] = rel_type
            elif rel_type in ['参与', '指挥']:
                intent['type'] = 'battle_relation'
                intent['query_type'] = rel_type
            elif rel_type in ['胜利方', '失败方']:
                intent['type'] = 'battle_result'
                intent['query_type'] = rel_type
            elif rel_type in ['导致', '引发']:
                intent['type'] = 'cause_effect'
                intent['query_type'] = rel_type
            elif rel_type in ['出生地', '活动地']:
                intent['type'] = 'place_relation'
                intent['query_type'] = rel_type
            elif rel_type == '发生在':
                intent['type'] = 'event_place'
                intent['query_type'] = rel_type
        
        else:
            if len(entities) == 1:
                entity = entities[0]
                if entity['type'] == 'Person':
                    intent['type'] = 'person_info'
                elif entity['type'] == 'Battle':
                    intent['type'] = 'battle_info'
                elif entity['type'] == 'Place':
                    intent['type'] = 'place_info'
                elif entity['type'] == 'Event':
                    intent['type'] = 'event_info'
            elif len(entities) >= 2:
                entity_types = [e['type'] for e in entities]
                if all(t == 'Person' for t in entity_types):
                    intent['type'] = 'person_relation'
                elif 'Battle' in entity_types:
                    intent['type'] = 'battle_relation'
        
        return intent
    
    def parse(self, question):
        entities = self.extract_entities(question)
        relationships = self.extract_relationships(question)
        intent = self.determine_intent(question, entities, relationships)
        
        return {
            'original_question': question,
            'entities': entities,
            'relationships': relationships,
            'intent': intent
        }

if __name__ == "__main__":
    parser = QuestionParser()
    
    test_questions = [
        "刘备和关羽是什么关系？",
        "谁参与了赤壁之战？",
        "官渡之战的胜利方是谁？",
        "关羽是谁的部下？",
        "刘备的父亲是谁？",
        "诸葛亮的介绍",
        "赤壁之战发生在哪里？",
        "樊城之战导致了什么？"
    ]
    
    for q in test_questions:
        result = parser.parse(q)
        print(f"\n问题: {q}")
        print(f"实体: {result['entities']}")
        print(f"关系: {result['relationships']}")
        print(f"意图: {result['intent']}")
