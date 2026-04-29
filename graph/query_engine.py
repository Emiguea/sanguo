import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.graph_manager import GraphManager
from graph.data_model import RELATIONSHIP_TYPES
from nlp.question_parser import QuestionParser

class QueryEngine:
    def __init__(self):
        self.graph_manager = GraphManager()
        self.question_parser = QuestionParser()
    
    def query_person_info(self, person_name):
        query = """
        MATCH (p:Person {name: $name})
        RETURN p.name AS name, p.alias AS alias, p.title AS title, 
               p.description AS description, p.birth_year AS birth_year, 
               p.death_year AS death_year
        """
        result = self.graph_manager.run_cypher(query, name=person_name)
        
        persons = []
        for record in result:
            info = {
                'name': record['name'],
                'alias': record['alias'],
                'title': record['title'],
                'description': record['description'],
                'birth_year': record['birth_year'],
                'death_year': record['death_year']
            }
            persons.append(info)
        
        return persons if persons else None
    
    def query_battle_info(self, battle_name):
        query = """
        MATCH (b:Battle {name: $name})
        RETURN b.name AS name, b.year AS year, b.description AS description,
               b.result AS result, b.location AS location
        """
        result = self.graph_manager.run_cypher(query, name=battle_name)
        
        battles = []
        for record in result:
            info = {
                'name': record['name'],
                'year': record['year'],
                'description': record['description'],
                'result': record['result'],
                'location': record['location']
            }
            battles.append(info)
        
        return battles if battles else None
    
    def query_person_relations(self, person_name, rel_type=None):
        if rel_type:
            neo4j_rel = RELATIONSHIP_TYPES.get(rel_type, rel_type.replace(" ", "_").upper())
            query = f"""
            MATCH (p1:Person {{name: $name}})-[r:{neo4j_rel}]-(p2:Person)
            RETURN p2.name AS name, type(r) AS relation
            UNION
            MATCH (p2:Person)-[r:{neo4j_rel}]-(p1:Person {{name: $name}})
            RETURN p2.name AS name, type(r) AS relation
            """
        else:
            query = """
            MATCH (p1:Person {name: $name})-[r]-(p2:Person)
            RETURN p2.name AS name, type(r) AS relation
            UNION
            MATCH (p2:Person)-[r]-(p1:Person {name: $name})
            RETURN p2.name AS name, type(r) AS relation
            """
        
        result = self.graph_manager.run_cypher(query, name=person_name)
        relations = []
        seen = set()
        
        for record in result:
            name = record['name']
            rel = record['relation']
            key = f"{name}_{rel}"
            if key not in seen:
                seen.add(key)
                relations.append({
                    'name': name,
                    'relation': self._translate_relation(rel)
                })
        
        return relations
    
    def query_two_persons_relation(self, person1_name, person2_name):
        query = """
        MATCH (p1:Person {name: $name1})-[r]-(p2:Person {name: $name2})
        RETURN type(r) AS relation
        UNION
        MATCH (p2:Person {name: $name2})-[r]-(p1:Person {name: $name1})
        RETURN type(r) AS relation
        """
        
        result = self.graph_manager.run_cypher(query, name1=person1_name, name2=person2_name)
        
        relations = []
        for record in result:
            rel = self._translate_relation(record['relation'])
            if rel not in relations:
                relations.append(rel)
        
        return relations
    
    def query_battle_participants(self, battle_name, role=None):
        if role:
            neo4j_role = RELATIONSHIP_TYPES.get(role, role.replace(" ", "_").upper())
            query = f"""
            MATCH (p:Person)-[r:{neo4j_role}]->(b:Battle {{name: $name}})
            RETURN p.name AS name, type(r) AS role
            """
        else:
            query = """
            MATCH (p:Person)-[r]->(b:Battle {name: $name})
            RETURN p.name AS name, type(r) AS role
            """
        
        result = self.graph_manager.run_cypher(query, name=battle_name)
        
        participants = []
        for record in result:
            participants.append({
                'name': record['name'],
                'role': self._translate_relation(record['role'])
            })
        
        return participants
    
    def query_battle_victor(self, battle_name):
        query = """
        MATCH (p:Person)-[r:VICTOR]->(b:Battle {name: $name})
        RETURN p.name AS name
        """
        
        result = self.graph_manager.run_cypher(query, name=battle_name)
        
        victors = []
        for record in result:
            victors.append(record['name'])
        
        return victors
    
    def query_battle_defeated(self, battle_name):
        query = """
        MATCH (p:Person)-[r:DEFEATED]->(b:Battle {name: $name})
        RETURN p.name AS name
        """
        
        result = self.graph_manager.run_cypher(query, name=battle_name)
        
        defeated = []
        for record in result:
            defeated.append(record['name'])
        
        return defeated
    
    def query_battle_cause_effect(self, battle_name, direction='cause'):
        if direction == 'cause':
            query = """
            MATCH (b1:Battle)-[r:LED_TO|TRIGGERED]->(b2:Battle {name: $name})
            RETURN b1.name AS name, type(r) AS relation
            """
        else:
            query = """
            MATCH (b1:Battle {name: $name})-[r:LED_TO|TRIGGERED]->(b2:Battle)
            RETURN b2.name AS name, type(r) AS relation
            """
        
        result = self.graph_manager.run_cypher(query, name=battle_name)
        
        relations = []
        for record in result:
            relations.append({
                'name': record['name'],
                'relation': self._translate_relation(record['relation'])
            })
        
        return relations
    
    def query_person_battles(self, person_name):
        query = """
        MATCH (p:Person {name: $name})-[r]->(b:Battle)
        RETURN b.name AS name, type(r) AS role, b.year AS year, b.description AS description
        """
        
        result = self.graph_manager.run_cypher(query, name=person_name)
        
        battles = []
        for record in result:
            battles.append({
                'name': record['name'],
                'role': self._translate_relation(record['role']),
                'year': record['year'],
                'description': record['description']
            })
        
        return battles
    
    def query_place_info(self, place_name):
        query = """
        MATCH (pl:Place {name: $name})
        RETURN pl.name AS name, pl.description AS description
        """
        result = self.graph_manager.run_cypher(query, name=place_name)
        
        places = []
        for record in result:
            info = {
                'name': record['name'],
                'description': record['description']
            }
            places.append(info)
        
        return places if places else None
    
    def query_event_info(self, event_name):
        query = """
        MATCH (e:Event {name: $name})
        RETURN e.name AS name, e.year AS year, e.description AS description
        """
        result = self.graph_manager.run_cypher(query, name=event_name)
        
        events = []
        for record in result:
            info = {
                'name': record['name'],
                'year': record['year'],
                'description': record['description']
            }
            events.append(info)
        
        return events if events else None
    
    def _translate_relation(self, neo4j_rel):
        rel_map = {v: k for k, v in RELATIONSHIP_TYPES.items()}
        return rel_map.get(neo4j_rel, neo4j_rel)
    
    def process_question(self, question):
        parsed = self.question_parser.parse(question)
        intent = parsed['intent']
        entities = parsed['entities']
        
        response = {
            'success': False,
            'answer': "",
            'data': None,
            'parsed': parsed
        }
        
        if intent['type'] == 'no_entity':
            response['answer'] = "抱歉，我没有理解您的问题中提到的人物、战役、地点或事件。请您重新提问。"
            return response
        
        if intent['type'] == 'person_info':
            person = entities[0]
            infos = self.query_person_info(person['word'])
            if infos:
                if len(infos) == 1:
                    info = infos[0]
                    answer = f"{info['name']}"
                    if info['alias']:
                        answer += f"（{info['alias']}）"
                    if info['title']:
                        answer += f"，{info['title']}"
                    if info['description']:
                        answer += f"。{info['description']}"
                    if info['birth_year'] or info['death_year']:
                        birth = info['birth_year'] if info['birth_year'] else '不详'
                        death = info['death_year'] if info['death_year'] else '不详'
                        answer += f"。生于{birth}年，卒于{death}年。"
                    response['answer'] = answer
                    response['data'] = info
                    response['success'] = True
                else:
                    answer = f"找到 {len(infos)} 个名为「{person['word']}」的人物：\n"
                    for i, info in enumerate(infos, 1):
                        person_info = f"{i}. {info['name']}"
                        if info['alias']:
                            person_info += f"（{info['alias']}）"
                        if info['title']:
                            person_info += f"，{info['title']}"
                        if info['birth_year'] or info['death_year']:
                            birth = info['birth_year'] if info['birth_year'] else '不详'
                            death = info['death_year'] if info['death_year'] else '不详'
                            person_info += f"（生于{birth}年，卒于{death}年）"
                        answer += person_info + "\n"
                    response['answer'] = answer.strip()
                    response['data'] = infos
                    response['success'] = True
            else:
                response['answer'] = f"抱歉，我没有找到关于{person['word']}的信息。"
        
        elif intent['type'] == 'battle_info':
            battle = entities[0]
            infos = self.query_battle_info(battle['word'])
            if infos:
                if len(infos) == 1:
                    info = infos[0]
                    answer = f"{info['name']}"
                    if info['year']:
                        answer += f"发生于{info['year']}年"
                    if info['location']:
                        answer += f"，地点在{info['location']}"
                    if info['description']:
                        answer += f"。{info['description']}"
                    if info['result']:
                        answer += f"。结果：{info['result']}"
                    response['answer'] = answer
                    response['data'] = info
                    response['success'] = True
                else:
                    answer = f"找到 {len(infos)} 个名为「{battle['word']}」的战役：\n"
                    for i, info in enumerate(infos, 1):
                        battle_info = f"{i}. {info['name']}"
                        if info['year']:
                            battle_info += f"（{info['year']}年）"
                        if info['location']:
                            battle_info += f"，地点：{info['location']}"
                        if info['result']:
                            battle_info += f"，结果：{info['result']}"
                        answer += battle_info + "\n"
                    response['answer'] = answer.strip()
                    response['data'] = infos
                    response['success'] = True
            else:
                response['answer'] = f"抱歉，我没有找到关于{battle['word']}的信息。"
        
        elif intent['type'] == 'person_relation':
            if len(entities) >= 2 and all(e['type'] == 'Person' for e in entities[:2]):
                person1 = entities[0]
                person2 = entities[1]
                relations = self.query_two_persons_relation(person1['word'], person2['word'])
                if relations:
                    answer = f"{person1['word']}和{person2['word']}的关系是：" + "、".join(relations)
                    response['answer'] = answer
                    response['data'] = relations
                    response['success'] = True
                else:
                    response['answer'] = f"抱歉，我没有找到{person1['word']}和{person2['word']}之间的关系。"
            elif len(entities) >= 1:
                person = entities[0]
                rel_type = intent.get('query_type')
                relations = self.query_person_relations(person['word'], rel_type)
                if relations:
                    if rel_type:
                        answer = f"{person['word']}的{rel_type}有："
                    else:
                        answer = f"{person['word']}的人物关系有："
                    answer += "、".join([f"{r['name']}（{r['relation']}）" for r in relations])
                    response['answer'] = answer
                    response['data'] = relations
                    response['success'] = True
                else:
                    if rel_type:
                        response['answer'] = f"抱歉，我没有找到{person['word']}的{rel_type}。"
                    else:
                        response['answer'] = f"抱歉，我没有找到{person['word']}的人物关系。"
        
        elif intent['type'] == 'battle_relation':
            battle_entities = [e for e in entities if e['type'] == 'Battle']
            person_entities = [e for e in entities if e['type'] == 'Person']
            
            if battle_entities:
                battle = battle_entities[0]
                role = intent.get('query_type')
                participants = self.query_battle_participants(battle['word'], role)
                if participants:
                    if role:
                        answer = f"{battle['word']}的{role}有："
                    else:
                        answer = f"{battle['word']}的参与者有："
                    answer += "、".join([f"{p['name']}（{p['role']}）" for p in participants])
                    response['answer'] = answer
                    response['data'] = participants
                    response['success'] = True
                else:
                    response['answer'] = f"抱歉，我没有找到{battle['word']}的参与者信息。"
            elif person_entities:
                person = person_entities[0]
                battles = self.query_person_battles(person['word'])
                if battles:
                    answer = f"{person['word']}参与的战役有："
                    answer += "、".join([f"{b['name']}（{b['role']}，{b['year']}年）" for b in battles])
                    response['answer'] = answer
                    response['data'] = battles
                    response['success'] = True
                else:
                    response['answer'] = f"抱歉，我没有找到{person['word']}参与的战役。"
        
        elif intent['type'] == 'battle_result':
            battle_entities = [e for e in entities if e['type'] == 'Battle']
            if battle_entities:
                battle = battle_entities[0]
                result_type = intent.get('query_type')
                
                if result_type == '胜利方':
                    victors = self.query_battle_victor(battle['word'])
                    if victors:
                        answer = f"{battle['word']}的胜利方是：" + "、".join(victors)
                        response['answer'] = answer
                        response['data'] = victors
                        response['success'] = True
                    else:
                        response['answer'] = f"抱歉，我没有找到{battle['word']}的胜利方信息。"
                elif result_type == '失败方':
                    defeated = self.query_battle_defeated(battle['word'])
                    if defeated:
                        answer = f"{battle['word']}的失败方是：" + "、".join(defeated)
                        response['answer'] = answer
                        response['data'] = defeated
                        response['success'] = True
                    else:
                        response['answer'] = f"抱歉，我没有找到{battle['word']}的失败方信息。"
        
        elif intent['type'] == 'cause_effect':
            battle_entities = [e for e in entities if e['type'] == 'Battle']
            if battle_entities:
                battle = battle_entities[0]
                
                effects = self.query_battle_cause_effect(battle['word'], direction='effect')
                if effects:
                    answer = f"{battle['word']}导致了：" + "、".join([e['name'] for e in effects])
                    response['answer'] = answer
                    response['data'] = effects
                    response['success'] = True
                else:
                    causes = self.query_battle_cause_effect(battle['word'], direction='cause')
                    if causes:
                        answer = f"导致{battle['word']}的原因是：" + "、".join([c['name'] for c in causes])
                        response['answer'] = answer
                        response['data'] = causes
                        response['success'] = True
                    else:
                        response['answer'] = f"抱歉，我没有找到{battle['word']}的因果关系信息。"
        
        elif intent['type'] == 'place_info':
            place = entities[0]
            infos = self.query_place_info(place['word'])
            if infos:
                if len(infos) == 1:
                    info = infos[0]
                    answer = f"{info['name']}"
                    if info['description']:
                        answer += f"：{info['description']}"
                    response['answer'] = answer
                    response['data'] = info
                    response['success'] = True
                else:
                    answer = f"找到 {len(infos)} 个名为「{place['word']}」的地点：\n"
                    for i, info in enumerate(infos, 1):
                        place_info = f"{i}. {info['name']}"
                        if info['description']:
                            place_info += f"：{info['description']}"
                        answer += place_info + "\n"
                    response['answer'] = answer.strip()
                    response['data'] = infos
                    response['success'] = True
            else:
                response['answer'] = f"抱歉，我没有找到关于{place['word']}的信息。"
        
        elif intent['type'] == 'event_info':
            event = entities[0]
            infos = self.query_event_info(event['word'])
            if infos:
                if len(infos) == 1:
                    info = infos[0]
                    answer = f"{info['name']}"
                    if info['year']:
                        answer += f"发生于{info['year']}年"
                    if info['description']:
                        answer += f"。{info['description']}"
                    response['answer'] = answer
                    response['data'] = info
                    response['success'] = True
                else:
                    answer = f"找到 {len(infos)} 个名为「{event['word']}」的事件：\n"
                    for i, info in enumerate(infos, 1):
                        event_info = f"{i}. {info['name']}"
                        if info['year']:
                            event_info += f"（{info['year']}年）"
                        if info['description']:
                            event_info += f"：{info['description']}"
                        answer += event_info + "\n"
                    response['answer'] = answer.strip()
                    response['data'] = infos
                    response['success'] = True
            else:
                response['answer'] = f"抱歉，我没有找到关于{event['word']}的信息。"
        
        else:
            response['answer'] = "抱歉，我暂时无法回答这个问题。请尝试询问人物关系、战役信息、实体属性等问题。"
        
        return response

if __name__ == "__main__":
    engine = QueryEngine()
    
    test_questions = [
        "刘备和关羽是什么关系？",
        "谁参与了赤壁之战？",
        "官渡之战的胜利方是谁？",
        "关羽是谁的部下？",
        "刘备的介绍",
        "赤壁之战发生在哪里？",
        "樊城之战导致了什么？",
        "诸葛亮参与了哪些战役？"
    ]
    
    for q in test_questions:
        print(f"\n问题: {q}")
        result = engine.process_question(q)
        print(f"回答: {result['answer']}")
        print(f"成功: {result['success']}")
