import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.graph_manager import GraphManager
from graph.data_model import RELATIONSHIP_TYPES, ENTITY_TYPES
from nlp.question_parser import QuestionParser

class QueryEngine:
    VALID_RELATIONSHIP_TYPES = set(RELATIONSHIP_TYPES.values())
    VALID_ENTITY_TYPES = set(ENTITY_TYPES.values())
    MAX_HOPS = 10
    MIN_HOPS = 1
    
    def __init__(self):
        self.graph_manager = GraphManager()
        self.question_parser = QuestionParser()
    
    def _validate_relationship_type(self, rel_type):
        if not rel_type:
            return None
        neo4j_rel = RELATIONSHIP_TYPES.get(rel_type, rel_type.replace(" ", "_").upper())
        if neo4j_rel not in self.VALID_RELATIONSHIP_TYPES:
            raise ValueError(f"Invalid relationship type: {rel_type}")
        return neo4j_rel
    
    def _validate_entity_type(self, entity_type):
        if not entity_type:
            return None
        if entity_type not in self.VALID_ENTITY_TYPES:
            raise ValueError(f"Invalid entity type: {entity_type}")
        return entity_type
    
    def _validate_hop_count(self, hop_count, default=2):
        if hop_count is None:
            return default
        try:
            hop = int(hop_count)
            if hop < self.MIN_HOPS or hop > self.MAX_HOPS:
                raise ValueError(f"Hop count must be between {self.MIN_HOPS} and {self.MAX_HOPS}")
            return hop
        except (TypeError, ValueError):
            raise ValueError(f"Invalid hop count: {hop_count}")
    
    def _validate_hop_range(self, min_hops, max_hops):
        min_h = self._validate_hop_count(min_hops, default=self.MIN_HOPS)
        max_h = self._validate_hop_count(max_hops, default=4)
        if min_h > max_h:
            raise ValueError(f"min_hops ({min_h}) cannot be greater than max_hops ({max_h})")
        return min_h, max_h
    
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
            try:
                neo4j_rel = self._validate_relationship_type(rel_type)
            except ValueError:
                return []
            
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
            try:
                neo4j_role = self._validate_relationship_type(role)
            except ValueError:
                return []
            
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
    
    def query_shortest_path(self, start_name, end_name, min_hops=2, max_hops=4):
        try:
            min_h, max_h = self._validate_hop_range(min_hops, max_hops)
        except ValueError:
            return []
        
        query = """
        MATCH (start), (end)
        WHERE start.name = $start_name AND end.name = $end_name
        MATCH path = shortestPath((start)-[*%d..%d]-(end))
        RETURN 
            path AS path,
            length(path) AS hop_count,
            [node IN nodes(path) | {name: node.name, type: labels(node)[0]}] AS nodes,
            [rel IN relationships(path) | {type: type(rel), start: startNode(rel).name, end: endNode(rel).name}] AS relationships
        """ % (min_h, max_h)
        
        result = self.graph_manager.run_cypher(query, start_name=start_name, end_name=end_name)
        
        paths = []
        for record in result:
            if record['path']:
                path_info = {
                    'hop_count': record['hop_count'],
                    'nodes': record['nodes'],
                    'relationships': [
                        {
                            'type': self._translate_relation(r['type']),
                            'start': r['start'],
                            'end': r['end']
                        } for r in record['relationships']
                    ],
                    'path_description': self._format_path_description(record['nodes'], record['relationships'])
                }
                paths.append(path_info)
        
        return paths
    
    def _format_path_description(self, nodes, relationships):
        if not nodes or not relationships:
            return ""
        
        description = nodes[0]['name']
        for i, rel in enumerate(relationships):
            rel_type = self._translate_relation(rel['type'])
            next_node = nodes[i + 1]['name'] if i + 1 < len(nodes) else ""
            
            if rel['start'] == nodes[i]['name']:
                description += f" --[{rel_type}]--> {next_node}"
            else:
                description += f" <--[{rel_type}]-- {next_node}"
        
        return description
    
    def query_chain_effect(self, entity_name, max_hops=4):
        try:
            max_h = self._validate_hop_count(max_hops, default=4)
        except ValueError:
            return []
        
        query = """
        MATCH (start {name: $name})
        MATCH path = (start)-[r:LED_TO|TRIGGERED*1..%d]->(end)
        WHERE NOT EXISTS((end)-[:LED_TO|TRIGGERED]->())
        RETURN 
            path AS path,
            length(path) AS hop_count,
            [node IN nodes(path) | {name: node.name, type: labels(node)[0]}] AS nodes,
            [rel IN relationships(path) | {type: type(rel), start: startNode(rel).name, end: endNode(rel).name}] AS relationships
        ORDER BY hop_count
        """ % max_h
        
        result = self.graph_manager.run_cypher(query, name=entity_name)
        
        chains = []
        seen_paths = set()
        
        for record in result:
            if record['path']:
                path_key = tuple([n['name'] for n in record['nodes']])
                if path_key not in seen_paths:
                    seen_paths.add(path_key)
                    chain_info = {
                        'hop_count': record['hop_count'],
                        'nodes': record['nodes'],
                        'relationships': [
                            {
                                'type': self._translate_relation(r['type']),
                                'start': r['start'],
                                'end': r['end']
                            } for r in record['relationships']
                        ],
                        'chain_description': self._format_chain_description(record['nodes'], record['relationships'])
                    }
                    chains.append(chain_info)
        
        return chains
    
    def _format_chain_description(self, nodes, relationships):
        if not nodes:
            return ""
        
        descriptions = []
        for i, node in enumerate(nodes):
            if i == 0:
                descriptions.append(f"起始: {node['name']}")
            else:
                rel = relationships[i - 1]
                rel_type = self._translate_relation(rel['type'])
                descriptions.append(f"--[{rel_type}]--> {node['name']}")
        
        return " → ".join(descriptions)
    
    def query_multi_hop_relations(self, entity_name, hop_count=2, entity_type=None):
        try:
            hop = self._validate_hop_count(hop_count, default=2)
        except ValueError:
            return []
        
        if entity_type:
            try:
                validated_type = self._validate_entity_type(entity_type)
            except ValueError:
                return []
            
            query = f"""
            MATCH (start {{name: $name}})-[*1..{hop}]-(end:{validated_type})
            WHERE start <> end
            RETURN DISTINCT end.name AS name, labels(end)[0] AS type
            """
        else:
            query = f"""
            MATCH (start {{name: $name}})-[*1..{hop}]-(end)
            WHERE start <> end
            RETURN DISTINCT end.name AS name, labels(end)[0] AS type
            """
        
        result = self.graph_manager.run_cypher(query, name=entity_name)
        
        relations = []
        for record in result:
            relations.append({
                'name': record['name'],
                'type': record['type']
            })
        
        return relations
    
    def _build_graph_data_from_paths(self, paths):
        nodes = {}
        edges = []
        
        for path in paths:
            for node in path['nodes']:
                if node['name'] not in nodes:
                    nodes[node['name']] = {
                        'id': node['name'],
                        'label': node['name'],
                        'group': node['type'],
                        'title': f"{node['name']} ({node['type']})"
                    }
            
            for rel in path['relationships']:
                edge_id = f"{rel['start']}_{rel['end']}_{rel['type']}"
                edges.append({
                    'id': edge_id,
                    'from': rel['start'],
                    'to': rel['end'],
                    'label': rel['type'],
                    'title': f"{rel['start']} --[{rel['type']}]--> {rel['end']}"
                })
        
        return {
            'nodes': list(nodes.values()),
            'edges': edges
        }
    
    def _build_graph_data_from_chains(self, chains):
        nodes = {}
        edges = []
        
        for chain in chains:
            for node in chain['nodes']:
                if node['name'] not in nodes:
                    nodes[node['name']] = {
                        'id': node['name'],
                        'label': node['name'],
                        'group': node['type'],
                        'title': f"{node['name']} ({node['type']})"
                    }
            
            for rel in chain['relationships']:
                edge_id = f"{rel['start']}_{rel['end']}_{rel['type']}"
                edges.append({
                    'id': edge_id,
                    'from': rel['start'],
                    'to': rel['end'],
                    'label': rel['type'],
                    'title': f"{rel['start']} --[{rel['type']}]--> {rel['end']}"
                })
        
        return {
            'nodes': list(nodes.values()),
            'edges': edges
        }
    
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
        
        if intent['type'] == 'shortest_path':
            if len(entities) >= 2:
                entity1 = entities[0]
                entity2 = entities[1]
                paths = self.query_shortest_path(entity1['word'], entity2['word'], min_hops=1, max_hops=4)
                
                if paths:
                    path = paths[0]
                    answer = f"{entity1['word']} 和 {entity2['word']} 之间隔了 {path['hop_count']} 层关系。\n"
                    answer += f"路径：{path['path_description']}\n"
                    
                    response['answer'] = answer
                    response['data'] = {
                        'type': 'shortest_path',
                        'paths': paths,
                        'graph_data': self._build_graph_data_from_paths(paths)
                    }
                    response['success'] = True
                else:
                    response['answer'] = f"抱歉，我没有找到 {entity1['word']} 和 {entity2['word']} 之间的连接路径。"
        
        elif intent['type'] == 'chain_effect':
            if len(entities) >= 1:
                entity = entities[0]
                chains = self.query_chain_effect(entity['word'], max_hops=4)
                
                if chains:
                    answer = f"{entity['word']} 影响了以下后续事件/战役：\n"
                    for i, chain in enumerate(chains, 1):
                        answer += f"{i}. {chain['chain_description']}（共{chain['hop_count']}层关系）\n"
                    
                    response['answer'] = answer
                    response['data'] = {
                        'type': 'chain_effect',
                        'chains': chains,
                        'graph_data': self._build_graph_data_from_chains(chains)
                    }
                    response['success'] = True
                else:
                    response['answer'] = f"抱歉，我没有找到 {entity['word']} 影响的后续事件或战役。"
        
        elif intent['type'] == 'person_info':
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
