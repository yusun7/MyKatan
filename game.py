from enum import Enum
import random

class DevelopmentCard(Enum):
    MONOPOLY = "picture/monopoly.png"
    ROAD_BUILDING = "picture/road_building.png"
    INVENTION = "picture/invention.png"
    KNIGHT = "picture/knight.png"
    VICTORY_POINT = "picture/victory_point.png"

class ResourceCard(Enum):
    WOOD = "picture/wood.png"
    BRICK = "picture/brick.png"
    WHEAT = "picture/wheat.png"
    WOOL = "picture/wool.png"
    ORE = "picture/ore.png"

    def __lt__(self, other):
        if not isinstance(other, ResourceCard):
            return NotImplemented

        order = list(ResourceCard)
        return order.index(self) < order.index(other)

class Terrian(Enum):
    UNKNOWN = ("", None)
    FOREST = ("picture/forest.png", ResourceCard.WOOD)
    HILL = ("picture/hill.png", ResourceCard.BRICK)
    FIELD = ("picture/field.png", ResourceCard.WHEAT)
    PASTURE = ("picture/pasture.png", ResourceCard.WOOL)
    MOUNTAIN = ("picture/mountain.png", ResourceCard.ORE)
    DESERT = ("picture/desert.png", None)

    def __init__(self, image_path, resource):
        self.image_path = image_path
        self.resource = resource

class Port(Enum):
    NONE = 0
    GENERAL = 1
    WOOD = 2
    BRICK = 3
    WOOL = 4
    WHEAT = 5
    ORE = 6

# 放地形的地块参数class
class TerrianSlot:
    def __init__(self, x:int, y:int):
        self.terrian = Terrian.UNKNOWN
        self.num = 0  # 地块对应的骰子点数
        self.robber = False
        self.position = (x, y)

    def set_terrian(self, ter: Terrian):
        self.terrian = ter

    def set_num(self, num: int):
        self.num = num

    def set_robber(self, robber: bool):
        self.robber = robber

# 放房子的节点参数class
class Slot:
    def __init__(self, x:int, y:int):
        self.vp = 0
        self.player_id = -1
        self.port = Port.NONE
        self.position = (x, y)

    def __str__(self):
        return f"({self.position[0]}, {self.position[1]})"

    def set_port(self, port:Port):
        self.port = port

    def build_settlement(self, player:int) -> bool:
        if self.vp == 0 and self.player_id == -1:
            self.vp = 1
            self.player_id = player
            return True 
        else:
            return False

    def build_city(self, player:int) -> bool:
        if self.vp == 1 and self.player_id == player:
            self.vp = 2
            return True
        else:
            return False

# 道路参数class
class Road:
    def __init__(self, player_id:int, slot1:Slot, slot2:Slot):
        self.slot1 = slot1
        self.slot2 = slot2
        self.player_id = player_id
        
    def isSame(self, slot1: Slot, slot2: Slot):
        slot1, slot2 = Katan.orderSlots(slot1, slot2)
        return self.slot1 == slot1 and self.slot2 == slot2

    def connected(self, road):
        if road.player_id != self.player_id:
            return False

        connect_slot = None
        if self.slot1 == road.slot1 or self.slot1 == road.slot2:
            connect_slot = self.slot1
        elif self.slot2 == road.slot1 or self.slot2 == road.slot2:
            connect_slot = self.slot2

        return connect_slot != None and (connect_slot.player_id == -1 or connect_slot.player_id == self.player_id)

# 海岸线初始化数据
class Shore:
    def __init__(self, id:int, ports:list):
        self.id = id
        self.img_path = f"picture/shore{id}.png"
        self.ports = ports

# 玩家参数class
class Player:
    class Type(Enum):
        UNKNOWN = 0
        LOCAL = 1
        BOT = 2
        REMOTE = 3

    class Color(Enum):
        DEFAULT = ((150, 150, 150), None, None, None)
        ORANGE = ((234,127,46), "picture/settlement0.png", "picture/city0.png", "picture/road0.png")
        BLUE = ((34,125,184), "picture/settlement1.png", "picture/city1.png", "picture/road1.png")
        RED = ((209,42,56), "picture/settlement2.png", "picture/city2.png", "picture/road2.png")
        WHITE = ((195,195,195), "picture/settlement3.png", "picture/city3.png", "picture/road3.png")

        def __init__(self, color, settlement, city, road):
            self.color_value = color
            self.settlement_path = settlement
            self.city_path = city
            self.road_path = road

        def next(self):
            members = [m for m in self.__class__ if m is not self.__class__.DEFAULT]
            idx = members.index(self) if self in members else -1
            return members[(idx + 1) % len(members)]

    def __init__(self, id:int, player_type: Type, color: Color, name: str = None, is_host: bool = False):
        self.id = id
        self.player_type = player_type
        self.color = color
        self.name = f"Player {id}" if name is None else name
        self.is_host = is_host

        self.resource_cards = []
        self.development_cards = []
        self.settlements = 5    # 还剩的可建造聚居地数量
        self.cities = 4         # 还剩的可建造城市数量
        self.roads = 15
        self.pannel_pos = None
        self.vp = 0
        self.is_longest_road = False
        self.road_length = 0
        self.is_largest_army = False
        self.army_size = 0
        self.trade_rates = {
            ResourceCard.WOOD: 4,
            ResourceCard.BRICK: 4,
            ResourceCard.WOOL: 4,
            ResourceCard.WHEAT: 4,
            ResourceCard.ORE: 4
        }
        # if id == 0:
        #     self.color = (234,127,46)
        # elif id == 1:
        #     self.color = (34,125,184)
        # elif id == 2:
        #     self.color = (209,42,56)
        # elif id == 3:
        #     self.color = (195,195,195)

    def __str__(self):
        return f"(id: {self.id} type: {self.player_type.name} color: {self.color} name: {self.name} is_host: {self.is_host})"

    def __repr__(self):
        return str(self)

    def getScore(self) -> int:
        score = self.vp + (2 if self.is_largest_army else 0) + (2 if self.is_longest_road else 0)
        return score

    def getRealScore(self) -> int:
        score = self.vp + (2 if self.is_largest_army else 0) + (2 if self.is_longest_road else 0)
        score += sum(1 for dev_card in self.development_cards if dev_card == DevelopmentCard.VICTORY_POINT)
        return score

class Katan:
    def __init__(self, players: list[Player]):
        if len(players) > 4:
            raise Exception("玩家数量不能大于4")

        self.num_player = len(players)
        self.players = players

        #地形数据
        self.board = [[TerrianSlot(i, 0) for i in range(3)],
                      [TerrianSlot(i, 1) for i in range(4)],
                      [TerrianSlot(i, 2) for i in range(5)],
                      [TerrianSlot(i, 3) for i in range(4)],
                      [TerrianSlot(i, 4) for i in range(3)] ]
        #可放置房屋节点数据
        self.slots = [[Slot(i, 0) for i in range(7)],
                      [Slot(i, 1) for i in range(9)],
                      [Slot(i, 2) for i in range(11)],
                      [Slot(i, 3) for i in range(11)],
                      [Slot(i, 4) for i in range(9)],
                      [Slot(i, 5) for i in range(7)] ]

        self.roads:list[Road] = []
        self.shores:list[Shore] = []
        self.development_cards:list[DevelopmentCard] = []
        self.longest_road_player_id = None
        self.largest_army_player_id = None
        self.robber_location = None
        self.generateTerrians()
        self.generateDevelopmentCards()

        self.winner = -1
        
    def generateTerrians(self):
        terrianDeck = [Terrian.HILL, Terrian.HILL, Terrian.HILL, 
                       Terrian.FOREST, Terrian.FOREST, Terrian.FOREST, Terrian.FOREST,
                       Terrian.PASTURE, Terrian.PASTURE, Terrian.PASTURE, Terrian.PASTURE, 
                       Terrian.FIELD, Terrian.FIELD, Terrian.FIELD, Terrian.FIELD, 
                       Terrian.MOUNTAIN, Terrian.MOUNTAIN, Terrian.MOUNTAIN,
                       Terrian.DESERT]
        numDiscs = [2, 3, 3, 4, 4, 5, 5, 6, 6, 8, 8, 9, 9, 10, 10, 11, 11, 12]
        for i, row in enumerate(self.board):
            for j, terrian in enumerate(row):
                # 选择地形
                x = random.randrange(len(terrianDeck))
                terrian.terrian = terrianDeck.pop(x)
                print(f"Terrian row {i}, column {j}: {terrian.terrian}")
                if terrian.terrian == Terrian.DESERT:
                    # 设置盗贼
                    terrian.set_robber(True)
                    self.robber_location = terrian
                else:
                    # 选择对应点数
                    x = random.randrange(len(numDiscs))
                    terrian.num = numDiscs.pop(x)

        #设置港口
        shore1 = Shore(1, [Port.GENERAL, Port.GENERAL, Port.NONE, Port.WOOL, Port.WOOL])
        shore2 = Shore(2, [Port.NONE, Port.NONE, Port.ORE, Port.ORE, Port.NONE])
        shore3 = Shore(3, [Port.GENERAL, Port.GENERAL, Port.NONE, Port.WHEAT, Port.WHEAT])
        shore4 = Shore(4, [Port.NONE, Port.NONE, Port.WOOD, Port.WOOD, Port.NONE])
        shore5 = Shore(5, [Port.GENERAL, Port.GENERAL, Port.NONE, Port.BRICK, Port.BRICK])
        shore6 = Shore(6, [Port.NONE, Port.NONE, Port.GENERAL, Port.GENERAL, Port.NONE])
        shores_x = [shore1, shore3, shore5]
        shores_y = [shore2, shore4, shore6]
        while len(shores_y) != 0:
            if len(shores_x) == len(shores_y):
                x = random.randrange(len(shores_x))
                self.shores.append(shores_x.pop(x))
            else:
                x = random.randrange(len(shores_y))
                self.shores.append(shores_y.pop(x))

        self.slots[0][0].set_port(self.shores[0].ports[0])
        self.slots[0][1].set_port(self.shores[0].ports[1])
        self.slots[0][2].set_port(self.shores[0].ports[2])
        self.slots[0][3].set_port(self.shores[0].ports[3])
        self.slots[0][4].set_port(self.shores[0].ports[4])
        self.slots[0][5].set_port(self.shores[1].ports[0])
        self.slots[0][6].set_port(self.shores[1].ports[1])
        self.slots[1][7].set_port(self.shores[1].ports[2])
        self.slots[1][8].set_port(self.shores[1].ports[3])
        self.slots[2][9].set_port(self.shores[1].ports[4])
        self.slots[2][10].set_port(self.shores[2].ports[0])
        self.slots[3][10].set_port(self.shores[2].ports[1])
        self.slots[3][9].set_port(self.shores[2].ports[2])
        self.slots[4][8].set_port(self.shores[2].ports[3])
        self.slots[4][7].set_port(self.shores[2].ports[4])
        self.slots[5][6].set_port(self.shores[3].ports[0])
        self.slots[5][5].set_port(self.shores[3].ports[1])
        self.slots[5][4].set_port(self.shores[3].ports[2])
        self.slots[5][3].set_port(self.shores[3].ports[3])
        self.slots[5][2].set_port(self.shores[3].ports[4])
        self.slots[5][1].set_port(self.shores[4].ports[0])
        self.slots[5][0].set_port(self.shores[4].ports[1])
        self.slots[4][1].set_port(self.shores[4].ports[2])
        self.slots[4][0].set_port(self.shores[4].ports[3])
        self.slots[3][1].set_port(self.shores[4].ports[4])
        self.slots[3][0].set_port(self.shores[5].ports[0])
        self.slots[2][0].set_port(self.shores[5].ports[1])
        self.slots[2][1].set_port(self.shores[5].ports[2])
        self.slots[1][0].set_port(self.shores[5].ports[3])
        self.slots[1][1].set_port(self.shores[5].ports[4])

    def generateDevelopmentCards(self):
        self.development_cards.extend([DevelopmentCard.MONOPOLY] * 2)
        self.development_cards.extend([DevelopmentCard.ROAD_BUILDING] * 2)
        self.development_cards.extend([DevelopmentCard.INVENTION] * 2)
        self.development_cards.extend([DevelopmentCard.KNIGHT] * 14)
        self.development_cards.extend([DevelopmentCard.VICTORY_POINT] * 5)

    # 建造道路，建造成功时返回True，不然返回False
    def setRoad(self, player_id:int, slot1:Slot, slot2:Slot, ignoreResource = False) -> Road:
        num_wood = 0
        num_brick = 0
        for resource in self.players[player_id].resource_cards:
            match resource:
                case ResourceCard.WOOD:
                    num_wood += 1
                case ResourceCard.BRICK:
                    num_brick += 1
                case _:
                    pass
        if not ignoreResource and (num_wood == 0 or num_brick == 0):
            # 资源不足
            return None
        elif self.players[player_id].roads == 0:
            # 道路不足
            return None

        slot1, slot2 = Katan.orderSlots(slot1, slot2)

        if not self.isSlotsAdjust(slot1, slot2):
            return None
        
        connect = False
        if slot1.player_id == player_id or slot2.player_id == player_id:
            connect = True

        for road in self.roads:
            if slot1 == road.slot1 and slot2 == road.slot2:
                return None
            elif (slot1 == road.slot1 or  slot2 == road.slot1) and (road.slot1.player_id == -1 or road.slot1.player_id == player_id):
                connect = True
            elif slot1 == road.slot2 or slot2 == road.slot2 and (road.slot2.player_id == -1 or road.slot2.player_id == player_id):
                connect = True

        if connect:
            self.players[player_id].roads = self.players[player_id].roads - 1
            road = Road(player_id, slot1, slot2)
            self.roads.append(road)
            if not ignoreResource:
                self.players[player_id].resource_cards.remove(ResourceCard.WOOD)
                self.players[player_id].resource_cards.remove(ResourceCard.BRICK)
            return road
        else:
            return None

    def getRoad(self, slot1:Slot, slot2:Slot) -> Road:
        for road in self.roads:
            if road.isSame(slot1, slot2):
                return road

        return None

    def isSlotsAdjust(self, slot1:Slot, slot2:Slot) -> bool:
        slot1, slot2 = Katan.orderSlots(slot1, slot2)
        if slot1.position[1] == slot2.position[1]:
            # 在同一行
            if slot1.position[0] == slot2.position[0]:
                # 在同一个位置
                return False
            elif slot1.position[0] + 1 == slot2.position[0]:
                return True
            else:
                return False
        elif slot1.position[1] + 1 == slot2.position[1]:
            # 在相邻行
            if slot1.position[1] == 0 or slot1.position[1] == 1:
                if slot1.position[0] + 1 == slot2.position[0] and slot1.position[0] % 2 == 0:
                    return True
                else:
                    return False
            elif slot1.position[1] == 2:
                if slot1.position[0] == slot2.position[0] and slot1.position[0] % 2 == 0:
                    return True
                else:
                    return False
            else:
                if slot1.position[0] - 1 == slot2.position[0] and slot1.position[0] % 2 == 1:
                    return True
                else:
                    return False
        else:
            return False

    @classmethod
    def orderSlots(cls, slot1:Slot, slot2:Slot) -> tuple[Slot, Slot]:
        if slot1.position[1] < slot2.position[1]:
            return slot1, slot2
        elif slot1.position[1] > slot2.position[1]:
            return slot2, slot1
        elif slot1.position[0] < slot2.position[0]:
            return slot1, slot2
        else:
            return slot2, slot1

    def setSettlement(self, player_id:int, slot:Slot, ignoreConnect = False) -> Slot:
        player = self.players[player_id]
        num_wood = 0
        num_brick = 0
        num_wheat = 0
        num_wool = 0
        for resource in player.resource_cards:
            match resource:
                case ResourceCard.WOOD:
                    num_wood += 1
                case ResourceCard.BRICK:
                    num_brick += 1
                case ResourceCard.WHEAT:
                    num_wheat += 1
                case ResourceCard.WOOL:
                    num_wool += 1
                case _:
                    pass
        if not ignoreConnect and (num_wood == 0 or num_brick == 0 or num_wheat == 0 or num_wool == 0):
            # 资源不足
            return None
        elif player.settlements == 0:
            # 聚居地达到上限
            return None
        else:
            connect = ignoreConnect
            for road in self.roads:
                if road.player_id == player_id:
                    if road.slot1 == slot or road.slot2 == slot:
                        connect = True

            hasNeighbor = self.hasNeighborBuilding(slot)

            if connect and not hasNeighbor and slot.build_settlement(player_id):
                player.settlements -= 1
                player.vp += 1
                self.updateWinner()
                match slot.port:
                    case Port.GENERAL:
                        for resource in player.trade_rates:
                            if player.trade_rates[resource] == 4:
                                player.trade_rates[resource] = 3
                    case Port.WOOD:
                        player.trade_rates[ResourceCard.WOOD] = 2
                    case Port.BRICK:
                        player.trade_rates[ResourceCard.BRICK] = 2
                    case Port.WOOL:
                        player.trade_rates[ResourceCard.WOOL] = 2
                    case Port.WHEAT:
                        player.trade_rates[ResourceCard.WHEAT] = 2
                    case Port.ORE:
                        player.trade_rates[ResourceCard.ORE] = 2
                    case _:
                        pass
                            
                if not ignoreConnect:
                    player.resource_cards.remove(ResourceCard.WOOD)
                    player.resource_cards.remove(ResourceCard.BRICK)
                    player.resource_cards.remove(ResourceCard.WHEAT)
                    player.resource_cards.remove(ResourceCard.WOOL)
                return slot
            else:
                return None

    def getSettlements(self, player_id: int) -> list[Slot]:
        settlements = []
        for row in self.slots:
            for slot in row:
                if slot.player_id == player_id and slot.vp == 1:
                    settlements.append(slot)

        return settlements
    
    def setCity(self, player_id:int, slot:Slot) -> Slot:
        num_wheat = 0
        num_ore = 0
        for resource in self.players[player_id].resource_cards:
            match resource:
                case ResourceCard.WHEAT:
                    num_wheat += 1
                case ResourceCard.ORE:
                    num_ore += 1
                case _:
                    pass

        if num_wheat < 2 or num_ore < 3:
            # 资源不足
            return None 
        elif self.players[player_id].cities == 0:
            # 城市达到上限
            return None
        else:
            if slot.build_city(player_id):
                self.players[player_id].cities -= 1
                self.players[player_id].settlements += 1
                self.players[player_id].vp += 1
                self.updateWinner()
                self.players[player_id].resource_cards.remove(ResourceCard.WHEAT)
                self.players[player_id].resource_cards.remove(ResourceCard.WHEAT)
                self.players[player_id].resource_cards.remove(ResourceCard.ORE)
                self.players[player_id].resource_cards.remove(ResourceCard.ORE)
                self.players[player_id].resource_cards.remove(ResourceCard.ORE)
                return slot
            else:
                return None

    def getCities(self, player_id: int) -> list[Slot]:
        cities = []
        for row in self.slots:
            for slot in row:
                if slot.player_id == player_id and slot.vp == 2:
                    cities.append(slot)

        return cities
    
    def giveResource(self, player_id:int, resource:ResourceCard, source_player_id:int = -1) -> bool:
        if resource == None:
            return False

        if source_player_id == -1:
            self.players[player_id].resource_cards.append(resource)
            return True
        else:
            try:
                self.players[source_player_id].resource_cards.remove(resource)
                self.players[player_id].resource_cards.append(resource)
                return True
            except:
                return False

    def giveDevCard(self, player_id:int) -> DevelopmentCard:
        num_wool = 0
        num_wheat = 0
        num_ore = 0
        for resource in self.players[player_id].resource_cards:
            match resource:
                case ResourceCard.WOOL:
                    num_wool += 1
                case ResourceCard.WHEAT:
                    num_wheat += 1
                case ResourceCard.ORE:
                    num_ore += 1
                case _:
                    pass

        if num_wool == 0 or num_wheat == 0 or num_ore == 0:
            # 资源不足
            return None 
        elif len(self.development_cards) == 0:
            # 发展卡抽完
            return None
        else:
            dev_card = self.development_cards.pop(random.randrange(len(self.development_cards)))
            self.players[player_id].development_cards.append(dev_card)
            self.players[player_id].resource_cards.remove(ResourceCard.WOOL)
            self.players[player_id].resource_cards.remove(ResourceCard.WHEAT)
            self.players[player_id].resource_cards.remove(ResourceCard.ORE)
            if dev_card == DevelopmentCard.VICTORY_POINT:
                self.updateWinner()

            return dev_card

    def setRobber(self, terrian_slot: TerrianSlot):
        self.robber_location.set_robber(False)
        self.robber_location = terrian_slot
        self.robber_location.set_robber(True)

    def hasNeighborBuilding(self, slot:Slot) -> bool:
        for slotx in self.getNeighborSlots(slot):
            if slotx.player_id != -1:
                return True
        return False

    def getNeighborSlots(self, slot:Slot) -> list[Slot]:
        neighbors = []
        x = slot.position[0]
        y = slot.position[1]
        #左侧邻格
        if x >= 1:
            neighbors.append(self.slots[y][x - 1])
        #右侧邻格
        if x < len(self.slots[y]) - 1:
            neighbors.append(self.slots[y][x + 1])
        #上侧邻格
        if y >= 1 and y <= 2 and x % 2 == 1:
            neighbors.append(self.slots[y - 1][x - 1])
        elif y == 3 and x % 2 == 0:
            neighbors.append(self.slots[y - 1][x])
        elif y >= 4 and y <= 5 and x % 2 == 0:
            neighbors.append(self.slots[y - 1][x + 1])
        #下侧邻格
        if y >= 0 and y <= 1 and x % 2 == 0:
            neighbors.append(self.slots[y + 1][x + 1])
        elif y == 2 and x % 2 == 0:
            neighbors.append(self.slots[y + 1][x])
        elif y >= 3 and y <= 4 and x % 2 == 1:
            neighbors.append(self.slots[y + 1][x - 1])
        return neighbors

    def getTerrianSlotNeighborSlots(self, terrian_slot:TerrianSlot) -> list[Slot]:
        neighbors = []
        x = terrian_slot.position[0]
        y = terrian_slot.position[1]
        if y <= 1:
            neighbors.append(self.slots[y][x * 2])
            neighbors.append(self.slots[y][x * 2 + 1])
            neighbors.append(self.slots[y][x * 2 + 2])
            neighbors.append(self.slots[y + 1][1 + x * 2])
            neighbors.append(self.slots[y + 1][1 + x * 2 + 1])
            neighbors.append(self.slots[y + 1][1 + x * 2 + 2])
        elif y == 2:
            neighbors.append(self.slots[y][x * 2])
            neighbors.append(self.slots[y][x * 2 + 1])
            neighbors.append(self.slots[y][x * 2 + 2])
            neighbors.append(self.slots[y + 1][x * 2])
            neighbors.append(self.slots[y + 1][x * 2 + 1])
            neighbors.append(self.slots[y + 1][x * 2 + 2])
        else:
            neighbors.append(self.slots[y][1 + x * 2])
            neighbors.append(self.slots[y][1 + x * 2 + 1])
            neighbors.append(self.slots[y][1 + x * 2 + 2])
            neighbors.append(self.slots[y + 1][x * 2])
            neighbors.append(self.slots[y + 1][x * 2 + 1])
            neighbors.append(self.slots[y + 1][x * 2 + 2])
        return neighbors

    def getSlotNeighborTerrianSlots(self, slot: Slot) -> list[TerrianSlot]:
        neighbors = []
        x = slot.position[0]
        y = slot.position[1]
        #上方地块
        if y > 0 and y < 3:
            if x % 2 == 0 and x // 2 > 0 and x // 2 <= len(self.board[y - 1]):
                neighbors.append(self.board[y - 1][x // 2 - 1])
            elif x % 2 == 1:
                #左上方
                if x // 2 > 0:
                    neighbors.append(self.board[y - 1][x // 2 - 1])
                #右上方
                if x // 2 < len(self.board[y - 1]):
                    neighbors.append(self.board[y - 1][x // 2])
        elif y >= 3:
            if x % 2 == 0:
                #左上方
                if x // 2 > 0:
                    neighbors.append(self.board[y - 1][x // 2 - 1])
                #右上方
                if x // 2 < len(self.board[y - 1]):
                    neighbors.append(self.board[y - 1][x // 2])
            elif x % 2 == 1:
                neighbors.append(self.board[y - 1][x // 2])

        #下方地块
        if y < 3:
            if x % 2 == 0:
                #左下方
                if x // 2 > 0:
                    neighbors.append(self.board[y][x // 2 - 1])
                #右下方
                if x // 2 < len(self.board[y]):
                    neighbors.append(self.board[y][x // 2])
            elif x % 2 == 1:
                neighbors.append(self.board[y][x // 2])
        elif y < 5:
            if x % 2 == 0 and x // 2 > 0 and x // 2 <= len(self.board[y]):
                neighbors.append(self.board[y][x // 2 - 1])
            elif x % 2 == 1:
                #左下方
                if x // 2 > 0:
                    neighbors.append(self.board[y][x // 2 - 1])
                #右下方
                if x // 2 < len(self.board[y]):
                    neighbors.append(self.board[y][x // 2])
        return neighbors

    def validForBuildSettlement(self, slot:Slot) -> bool:
        if slot.player_id != -1:
            return False

        neighbors = self.getNeighborSlots(slot)
        for slotx in neighbors:
            if slotx.player_id != -1:
                return False

        return True

    def getBuildableRoads(self, player_id: int) -> list[tuple[Slot, Slot]]:
        if self.players[player_id].roads == 0:
            return []

        anchors = set()
        result = set()

        for row in self.slots:
            for slot in row:
                if slot.player_id == player_id:
                    anchors.add(slot)

        for road in self.roads:
            if road.player_id == player_id:
                if road.slot1.player_id == -1 or road.slot1.player_id == player_id:
                    anchors.add(road.slot1)
                if road.slot2.player_id == -1 or road.slot2.player_id == player_id:
                    anchors.add(road.slot2)

        for anchor in anchors:
            for neighbor in self.getNeighborSlots(anchor):
                slot1, slot2 = Katan.orderSlots(anchor, neighbor)
                key = (slot1, slot2)
                if self.getRoad(slot1, slot2) is not None:
                    continue
                result.add(key)

        return list(result)

    # 指定玩家军队数量+1
    # 当最大军队数量的玩家改变时，返回True，新最大军队数玩家id，旧最大军队数玩家id
    def armyIncrease(self, player_id: int) -> tuple[bool, int, int]:
        self.players[player_id].army_size += 1

        if self.largest_army_player_id == None:
            largest_army_player_id = None
            largest_army_size = 2
        else:
            largest_army_player_id = self.largest_army_player_id
            largest_army_size = self.players[largest_army_player_id].army_size

        for player_id, player in enumerate(self.players):
            if player.army_size > largest_army_size:
                self.largest_army_player_id = player_id
                if largest_army_player_id != None:
                    self.players[largest_army_player_id].is_largest_army = False
                self.players[player_id].is_largest_army = True
                if player_id != largest_army_player_id:
                    # 最大军队数玩家改变
                    self.updateWinner()
                    return True, player_id, largest_army_player_id
                else:
                    # 最大军队数玩家军队增多
                    return False, None, None

        # 最大军队数玩家不变
        return False, None, None

    # 更新每个玩家的道路长度，和最长道路玩家
    # 当最长道路玩家改变时，返回True，新最长道路玩家id，旧最长道路玩家id
    def updateLongestRoad(self) -> tuple[bool, int, int]:
        old_longest_road_player = self.longest_road_player_id
        new_longest_road_player = None
        players_adj = [{} for _ in range(self.num_player)]
        for road in self.roads:
            players_adj[road.player_id].setdefault(road.slot1, []).append(road.slot2)
            players_adj[road.player_id].setdefault(road.slot2, []).append(road.slot1)

        def dfs(node: Slot, player_id: int, visited: list[Slot], longest_road: int) -> int:
            longest_road = max(longest_road, len(visited) - 1)      # 边数 = 点数 - 1
            if node not in players_adj[player_id] or (node.player_id != -1 and node.player_id != player_id):
                return longest_road
            
            for nxt in players_adj[player_id][node]:
                if nxt in visited:
                    continue
                visited.add(nxt)
                longest_road = max(longest_road, dfs(nxt, player_id, visited, longest_road))
                visited.remove(nxt)

            return longest_road

        for player_id, adj in enumerate(players_adj):
            longest = 0
            for start in adj:
                longest = max(longest, dfs(start, player_id, {start}, 0))

            self.players[player_id].road_length = longest

            # 最长道路玩家的道路被截断，长度不足5。取消他的最长道路卡
            if player_id == old_longest_road_player and \
               self.players[player_id].road_length < 5:
                self.longest_road_player_id = None
                self.players[player_id].is_longest_road = False

        if self.longest_road_player_id == None:
            longest_road = 4
        else:
            longest_road = self.players[self.longest_road_player_id].road_length

        # 寻找新的最长道路玩家
        for player_id in range(self.num_player):
            if self.players[player_id].road_length > longest_road:
                longest_road = self.players[player_id].road_length
                new_longest_road_player = player_id
            elif self.players[player_id].road_length == longest_road and \
                 self.longest_road_player_id != old_longest_road_player:
                # 原最长道路玩家的道路被截断，且导致没有玩家有最长道路
                new_longest_road_player = None
                self.longest_road_player_id = None
                self.players[old_longest_road_player].is_longest_road = False

        if new_longest_road_player != None:
            self.longest_road_player_id = new_longest_road_player
            self.players[new_longest_road_player].is_longest_road = True
            if old_longest_road_player != None:
                self.players[old_longest_road_player].is_longest_road = False
            

        if old_longest_road_player == self.longest_road_player_id:
            return False, None, None
        else:
            # 最长道路玩家改变
            self.updateWinner()
            return True, self.longest_road_player_id, old_longest_road_player

    def updateWinner(self) -> int:
        for player_id in range(self.num_player):
            if self.players[player_id].getRealScore() >= 10:
                self.winner = player_id
                break

        return self.winner