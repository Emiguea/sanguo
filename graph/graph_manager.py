import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from py2neo import Graph, Node, Relationship
from config import NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD
from graph.data_model import RELATIONSHIP_TYPES
from graph.knowledge_data import SanguoKnowledgeData

class GraphManager:
    def __init__(self):
        self.graph = Graph(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
        self.knowledge_data = SanguoKnowledgeData()
    
    def clear_database(self):
        self.graph.delete_all()
        print("数据库已清空")
    
    def create_indexes(self):
        self.graph.run("CREATE INDEX FOR (p:Person) ON (p.name)")
        self.graph.run("CREATE INDEX FOR (b:Battle) ON (b.name)")
        self.graph.run("CREATE INDEX FOR (pl:Place) ON (pl.name)")
        self.graph.run("CREATE INDEX FOR (e:Event) ON (e.name)")
        print("索引已创建")
    
    def import_persons(self):
        for person_data in self.knowledge_data.persons:
            person = Node("Person", **person_data)
            self.graph.merge(person, "Person", "name")
        print(f"已导入 {len(self.knowledge_data.persons)} 个人物节点")
    
    def import_battles(self):
        for battle_data in self.knowledge_data.battles:
            battle = Node("Battle", **battle_data)
            self.graph.merge(battle, "Battle", "name")
        print(f"已导入 {len(self.knowledge_data.battles)} 个战役节点")
    
    def import_places(self):
        for place_data in self.knowledge_data.places:
            place = Node("Place", **place_data)
            self.graph.merge(place, "Place", "name")
        print(f"已导入 {len(self.knowledge_data.places)} 个地点节点")
    
    def import_events(self):
        for event_data in self.knowledge_data.events:
            event = Node("Event", **event_data)
            self.graph.merge(event, "Event", "name")
        print(f"已导入 {len(self.knowledge_data.events)} 个事件节点")
    
    def import_relationships(self):
        count = 0
        for rel_data in self.knowledge_data.relationships:
            start_name = rel_data["start"]
            end_name = rel_data["end"]
            rel_type = rel_data["type"]
            
            start_node = self.graph.nodes.match(name=start_name).first()
            end_node = self.graph.nodes.match(name=end_name).first()
            
            if start_node and end_node:
                neo4j_rel_type = RELATIONSHIP_TYPES.get(rel_type, rel_type.replace(" ", "_").upper())
                rel = Relationship(start_node, neo4j_rel_type, end_node)
                self.graph.merge(rel)
                count += 1
            else:
                print(f"警告: 找不到节点 {start_name} 或 {end_name}")
        
        print(f"已导入 {count} 个关系")
    
    def initialize_database(self, clear_first=True):
        if clear_first:
            self.clear_database()
        
        self.create_indexes()
        self.import_persons()
        self.import_battles()
        self.import_places()
        self.import_events()
        self.import_relationships()
        
        print("知识图谱初始化完成！")
        print(f"总节点数: {len(self.graph.nodes)}")
        print(f"总关系数: {len(self.graph.relationships)}")
    
    def run_cypher(self, query, **kwargs):
        return self.graph.run(query, **kwargs)
    
    def get_node_by_name(self, name):
        return self.graph.nodes.match(name=name).first()

if __name__ == "__main__":
    manager = GraphManager()
    manager.initialize_database()
