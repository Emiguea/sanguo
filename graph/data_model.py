from py2neo import Node, Relationship

class Person(Node):
    def __init__(self, name, **kwargs):
        super().__init__("Person", name=name, **kwargs)

class Battle(Node):
    def __init__(self, name, **kwargs):
        super().__init__("Battle", name=name, **kwargs)

class Place(Node):
    def __init__(self, name, **kwargs):
        super().__init__("Place", name=name, **kwargs)

class Event(Node):
    def __init__(self, name, **kwargs):
        super().__init__("Event", name=name, **kwargs)

class HasRelationship(Relationship):
    def __init__(self, start_node, end_node, rel_type, **kwargs):
        super().__init__(start_node, rel_type, end_node, **kwargs)

RELATIONSHIP_TYPES = {
    "父子": "FATHER_SON",
    "兄弟": "BROTHER",
    "君臣": "RULER_SUBJECT",
    "敌对": "ENEMY",
    "盟友": "ALLY",
    "参与": "PARTICIPATED",
    "指挥": "COMMANDER",
    "胜利方": "VICTOR",
    "失败方": "DEFEATED",
    "出生地": "BORN_IN",
    "活动地": "ACTIVE_IN",
    "发生在": "OCCURRED_IN",
    "导致": "LED_TO",
    "引发": "TRIGGERED"
}

ENTITY_TYPES = {
    "人物": "Person",
    "战役": "Battle",
    "地点": "Place",
    "事件": "Event"
}
