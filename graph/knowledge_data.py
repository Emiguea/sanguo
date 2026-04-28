class SanguoKnowledgeData:
    def __init__(self):
        self.persons = self._get_persons()
        self.battles = self._get_battles()
        self.places = self._get_places()
        self.events = self._get_events()
        self.relationships = self._get_relationships()
    
    def _get_persons(self):
        return [
            {"name": "刘备", "alias": "刘玄德", "title": "蜀汉昭烈皇帝", "description": "三国时期蜀汉开国皇帝", "birth_year": 161, "death_year": 223},
            {"name": "关羽", "alias": "关云长", "title": "武圣", "description": "蜀汉名将，忠义无双", "birth_year": 160, "death_year": 220},
            {"name": "张飞", "alias": "张翼德", "title": "燕人张翼德", "description": "蜀汉名将，勇猛善战", "birth_year": 165, "death_year": 221},
            {"name": "诸葛亮", "alias": "诸葛孔明", "title": "武乡侯", "description": "蜀汉丞相，智谋无双", "birth_year": 181, "death_year": 234},
            {"name": "曹操", "alias": "曹孟德", "title": "魏武帝", "description": "曹魏奠基人，治世之能臣，乱世之奸雄", "birth_year": 155, "death_year": 220},
            {"name": "曹丕", "alias": "曹子桓", "title": "魏文帝", "description": "曹魏开国皇帝", "birth_year": 187, "death_year": 226},
            {"name": "孙权", "alias": "孙仲谋", "title": "吴大帝", "description": "东吴开国皇帝", "birth_year": 182, "death_year": 252},
            {"name": "周瑜", "alias": "周公瑾", "title": "大都督", "description": "东吴名将，赤壁之战主帅", "birth_year": 175, "death_year": 210},
            {"name": "鲁肃", "alias": "鲁子敬", "title": "大都督", "description": "东吴名臣，联刘抗曹推动者", "birth_year": 172, "death_year": 217},
            {"name": "吕布", "alias": "吕奉先", "title": "温侯", "description": "三国第一猛将", "birth_year": None, "death_year": 199},
            {"name": "董卓", "alias": "董仲颖", "title": "相国", "description": "东汉末年权臣", "birth_year": None, "death_year": 192},
            {"name": "袁绍", "alias": "袁本初", "title": "大将军", "description": "东汉末年军阀，河北霸主", "birth_year": None, "death_year": 202},
            {"name": "赵云", "alias": "赵子龙", "title": "常山赵子龙", "description": "蜀汉名将，一身是胆", "birth_year": None, "death_year": 229},
            {"name": "马超", "alias": "马孟起", "title": "锦马超", "description": "蜀汉名将", "birth_year": 176, "death_year": 222},
            {"name": "黄忠", "alias": "汉升", "title": "老将军", "description": "蜀汉名将，老当益壮", "birth_year": None, "death_year": 220},
            {"name": "司马懿", "alias": "仲达", "title": "宣文侯", "description": "曹魏权臣，晋朝奠基人", "birth_year": 179, "death_year": 251},
            {"name": "郭嘉", "alias": "奉孝", "title": "军师祭酒", "description": "曹魏谋士，算无遗策", "birth_year": 170, "death_year": 207},
            {"name": "荀彧", "alias": "文若", "title": "侍中", "description": "曹魏首席谋士", "birth_year": 163, "death_year": 212},
            {"name": "吕蒙", "alias": "子明", "title": "南郡太守", "description": "东吴名将，白衣渡江擒关羽", "birth_year": 178, "death_year": 219},
            {"name": "陆逊", "alias": "伯言", "title": "大都督", "description": "东吴名将，夷陵之战大败刘备", "birth_year": 183, "death_year": 245}
        ]
    
    def _get_battles(self):
        return [
            {"name": "官渡之战", "year": 200, "description": "曹操与袁绍的战略决战，曹操以少胜多", "result": "曹操胜利", "location": "官渡"},
            {"name": "赤壁之战", "year": 208, "description": "孙刘联军与曹操的大战，奠定三国鼎立基础", "result": "孙刘联军胜利", "location": "赤壁"},
            {"name": "夷陵之战", "year": 221, "description": "刘备为报关羽之仇伐吴，被陆逊大败", "result": "东吴胜利", "location": "夷陵"},
            {"name": "樊城之战", "year": 219, "description": "关羽北伐曹魏，水淹七军，后被吕蒙偷袭", "result": "曹魏、东吴胜利", "location": "樊城"},
            {"name": "虎牢关之战", "year": 190, "description": "十八路诸侯讨伐董卓，三英战吕布", "result": "联军胜利", "location": "虎牢关"},
            {"name": "长坂坡之战", "year": 208, "description": "曹操追击刘备，赵云单骑救主", "result": "曹操追击成功", "location": "长坂坡"},
            {"name": "空城计", "year": 228, "description": "诸葛亮北伐，以空城计退司马懿", "result": "诸葛亮胜利", "location": "西城"}
        ]
    
    def _get_places(self):
        return [
            {"name": "洛阳", "description": "东汉都城，曹魏都城"},
            {"name": "许昌", "description": "曹操挟天子以令诸侯之地"},
            {"name": "成都", "description": "蜀汉都城"},
            {"name": "建业", "description": "东吴都城"},
            {"name": "荆州", "description": "战略要地，兵家必争"},
            {"name": "官渡", "description": "官渡之战发生地"},
            {"name": "赤壁", "description": "赤壁之战发生地"},
            {"name": "夷陵", "description": "夷陵之战发生地"},
            {"name": "樊城", "description": "樊城之战发生地"},
            {"name": "虎牢关", "description": "虎牢关之战发生地"},
            {"name": "长坂坡", "description": "长坂坡之战发生地"},
            {"name": "西城", "description": "空城计发生地"}
        ]
    
    def _get_events(self):
        return [
            {"name": "桃园三结义", "year": 188, "description": "刘备、关羽、张飞在桃园结为兄弟"},
            {"name": "三顾茅庐", "year": 207, "description": "刘备三次拜访诸葛亮，请其出山"},
            {"name": "草船借箭", "year": 208, "description": "诸葛亮向曹操借箭十万"},
            {"name": "借东风", "year": 208, "description": "诸葛亮借东风助周瑜火攻曹操"},
            {"name": "三气周瑜", "year": 208, "description": "诸葛亮三次气周瑜，导致周瑜病逝"},
            {"name": "单骑救主", "year": 208, "description": "赵云在长坂坡单骑救阿斗"},
            {"name": "水淹七军", "year": 219, "description": "关羽水淹七军，擒于禁斩庞德"},
            {"name": "白衣渡江", "year": 219, "description": "吕蒙白衣渡江，偷袭荆州"},
            {"name": "败走麦城", "year": 219, "description": "关羽败走麦城，被擒被杀"},
            {"name": "火烧连营", "year": 221, "description": "陆逊火烧连营，大败刘备"},
            {"name": "白帝城托孤", "year": 223, "description": "刘备在白帝城托孤于诸葛亮"},
            {"name": "七擒孟获", "year": 225, "description": "诸葛亮七擒七纵孟获，平定南方"},
            {"name": "六出祁山", "year": 228, "description": "诸葛亮六次北伐中原"},
            {"name": "失街亭", "year": 228, "description": "马谡失街亭，诸葛亮挥泪斩马谡"},
            {"name": "空城计", "year": 228, "description": "诸葛亮以空城计退司马懿"}
        ]
    
    def _get_relationships(self):
        return [
            # 人物关系
            {"start": "刘备", "end": "关羽", "type": "兄弟"},
            {"start": "刘备", "end": "张飞", "type": "兄弟"},
            {"start": "关羽", "end": "张飞", "type": "兄弟"},
            {"start": "刘备", "end": "诸葛亮", "type": "君臣"},
            {"start": "刘备", "end": "赵云", "type": "君臣"},
            {"start": "刘备", "end": "马超", "type": "君臣"},
            {"start": "刘备", "end": "黄忠", "type": "君臣"},
            {"start": "曹操", "end": "曹丕", "type": "父子"},
            {"start": "曹操", "end": "郭嘉", "type": "君臣"},
            {"start": "曹操", "end": "荀彧", "type": "君臣"},
            {"start": "曹操", "end": "司马懿", "type": "君臣"},
            {"start": "孙权", "end": "周瑜", "type": "君臣"},
            {"start": "孙权", "end": "鲁肃", "type": "君臣"},
            {"start": "孙权", "end": "吕蒙", "type": "君臣"},
            {"start": "孙权", "end": "陆逊", "type": "君臣"},
            {"start": "刘备", "end": "曹操", "type": "敌对"},
            {"start": "刘备", "end": "孙权", "type": "盟友"},
            {"start": "曹操", "end": "孙权", "type": "敌对"},
            {"start": "吕布", "end": "董卓", "type": "敌对"},
            {"start": "曹操", "end": "袁绍", "type": "敌对"},
            
            # 战役参与关系
            {"start": "曹操", "end": "官渡之战", "type": "指挥"},
            {"start": "袁绍", "end": "官渡之战", "type": "指挥"},
            {"start": "曹操", "end": "官渡之战", "type": "胜利方"},
            {"start": "袁绍", "end": "官渡之战", "type": "失败方"},
            
            {"start": "曹操", "end": "赤壁之战", "type": "指挥"},
            {"start": "周瑜", "end": "赤壁之战", "type": "指挥"},
            {"start": "诸葛亮", "end": "赤壁之战", "type": "参与"},
            {"start": "孙权", "end": "赤壁之战", "type": "胜利方"},
            {"start": "刘备", "end": "赤壁之战", "type": "胜利方"},
            {"start": "曹操", "end": "赤壁之战", "type": "失败方"},
            
            {"start": "刘备", "end": "夷陵之战", "type": "指挥"},
            {"start": "陆逊", "end": "夷陵之战", "type": "指挥"},
            {"start": "陆逊", "end": "夷陵之战", "type": "胜利方"},
            {"start": "刘备", "end": "夷陵之战", "type": "失败方"},
            
            {"start": "关羽", "end": "樊城之战", "type": "指挥"},
            {"start": "吕蒙", "end": "樊城之战", "type": "指挥"},
            {"start": "关羽", "end": "樊城之战", "type": "失败方"},
            {"start": "吕蒙", "end": "樊城之战", "type": "胜利方"},
            
            {"start": "吕布", "end": "虎牢关之战", "type": "参与"},
            {"start": "刘备", "end": "虎牢关之战", "type": "参与"},
            {"start": "关羽", "end": "虎牢关之战", "type": "参与"},
            {"start": "张飞", "end": "虎牢关之战", "type": "参与"},
            {"start": "董卓", "end": "虎牢关之战", "type": "失败方"},
            
            {"start": "赵云", "end": "长坂坡之战", "type": "参与"},
            {"start": "曹操", "end": "长坂坡之战", "type": "指挥"},
            
            {"start": "诸葛亮", "end": "空城计", "type": "指挥"},
            {"start": "司马懿", "end": "空城计", "type": "指挥"},
            {"start": "诸葛亮", "end": "空城计", "type": "胜利方"},
            {"start": "司马懿", "end": "空城计", "type": "失败方"},
            
            # 战役地点关系
            {"start": "官渡之战", "end": "官渡", "type": "发生在"},
            {"start": "赤壁之战", "end": "赤壁", "type": "发生在"},
            {"start": "夷陵之战", "end": "夷陵", "type": "发生在"},
            {"start": "樊城之战", "end": "樊城", "type": "发生在"},
            {"start": "虎牢关之战", "end": "虎牢关", "type": "发生在"},
            {"start": "长坂坡之战", "end": "长坂坡", "type": "发生在"},
            {"start": "空城计", "end": "西城", "type": "发生在"},
            
            # 战役因果关系
            {"start": "樊城之战", "end": "夷陵之战", "type": "导致"},
            {"start": "赤壁之战", "end": "三国鼎立", "type": "引发"},
            
            # 事件与人物关系
            {"start": "刘备", "end": "桃园三结义", "type": "参与"},
            {"start": "关羽", "end": "桃园三结义", "type": "参与"},
            {"start": "张飞", "end": "桃园三结义", "type": "参与"},
            {"start": "刘备", "end": "三顾茅庐", "type": "参与"},
            {"start": "诸葛亮", "end": "三顾茅庐", "type": "参与"},
            {"start": "诸葛亮", "end": "草船借箭", "type": "参与"},
            {"start": "周瑜", "end": "草船借箭", "type": "参与"},
            {"start": "诸葛亮", "end": "借东风", "type": "参与"},
            {"start": "诸葛亮", "end": "三气周瑜", "type": "参与"},
            {"start": "周瑜", "end": "三气周瑜", "type": "参与"},
            {"start": "赵云", "end": "单骑救主", "type": "参与"},
            {"start": "关羽", "end": "水淹七军", "type": "参与"},
            {"start": "吕蒙", "end": "白衣渡江", "type": "参与"},
            {"start": "关羽", "end": "败走麦城", "type": "参与"},
            {"start": "陆逊", "end": "火烧连营", "type": "参与"},
            {"start": "刘备", "end": "白帝城托孤", "type": "参与"},
            {"start": "诸葛亮", "end": "白帝城托孤", "type": "参与"},
            {"start": "诸葛亮", "end": "七擒孟获", "type": "参与"},
            {"start": "诸葛亮", "end": "六出祁山", "type": "参与"},
            {"start": "诸葛亮", "end": "失街亭", "type": "参与"},
            {"start": "诸葛亮", "end": "空城计", "type": "参与"}
        ]
