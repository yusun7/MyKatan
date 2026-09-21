from enum import Enum
import random

class Terrian(Enum):
    UNKNOWN = ""
    FOREST = "picture/forest.png"
    HILL = "picture/hill.png"
    FIELD = "picture/field.png"
    PASTURE = "picture/pasture.png"
    MOUNTAIN = "picture/mountain.png"
    DESERT = "picture/desert.png"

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
        self.num = 0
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

# 海岸线初始化数据
class Shore:
    def __init__(self, id:int, ports:list):
        self.id = id
        self.img_path = f"picture/shore{id}.png"
        self.ports = ports

# 玩家参数class
class Player:
    def __init__(self, id:int):
        self.id = id
        self.resources = []
        self.settlements = 5
        self.cities = 4
        self.roads = 15
        self.color = (0,0,0)
        if id == 0:
            self.color = (234,127,46)
        elif id == 1:
            self.color = (34,125,184)
        elif id == 2:
            self.color = (209,42,56)
        elif id == 3:
            self.color = (227,229,215)

class Katan:
    def __init__(self,num_player = 4):
        if (num_player > 4):
            raise Exception("玩家数量不能大于4")

        self.players = [Player(i) for i in range(4)]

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

        self.roads = []
        self.shores = []
        self.generateTerrians()
        
    def generateTerrians(self):
        terrianDeck = [Terrian.HILL, Terrian.HILL, Terrian.HILL, 
                       Terrian.FOREST, Terrian.FOREST, Terrian.FOREST, Terrian.FOREST,
                       Terrian.PASTURE, Terrian.PASTURE, Terrian.PASTURE, Terrian.PASTURE, 
                       Terrian.FIELD, Terrian.FIELD, Terrian.FIELD, Terrian.FIELD, 
                       Terrian.MOUNTAIN, Terrian.MOUNTAIN, Terrian.MOUNTAIN,
                       Terrian.DESERT]
        numDiscs = [2, 3, 3, 4, 4, 5, 5, 6, 6, 8, 8, 9, 9, 10, 10, 11, 11 , 12]
        for row in self.board:
            for terrian in row:
                # 选择地形
                x = random.randrange(len(terrianDeck))
                terrian.terrian = terrianDeck.pop(x)
                if terrian.terrian == Terrian.DESERT:
                    # 设置盗贼
                    terrian.set_robber(True)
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

    # 建造道路，建造成功时返回True，不然返回False
    def setRoad(self, player_id:int, slot1:Slot, slot2:Slot) -> bool:
        slot1, slot2 = self.orderSlots(slot1, slot2)

        if not self.isSlotsAdjust(slot1, slot2):
            return False

        if (slot1.player_id != -1 and slot1.player_id != player_id) or (slot2.player_id != -1 and slot2.player_id != player_id):
            return False
        
        connect = False
        if slot1.player_id == player_id or slot2.player_id == player_id:
            connect = True

        for road in self.roads:
            if slot1 == road.slot1 and slot2 == road.slot2:
                return False
            elif slot1 == road.slot1 or slot1 == road.slot2 or slot2 == road.slot1 or slot2 == road.slot2:
                connect = True

        if connect:
            self.players[player_id].roads = self.players[player_id].roads - 1
            self.roads.append(Road(player_id, slot1, slot2))
            return True
        else:
            return False

    def isSlotsAdjust(self, slot1:Slot, slot2:Slot) -> bool:
        slot1, slot2 = self.orderSlots(slot1, slot2)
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

    def orderSlots(self, slot1:Slot, slot2:Slot) -> tuple[Slot, Slot]:
        if slot1.position[1] < slot2.position[1]:
            return slot1, slot2
        elif slot1.position[1] > slot2.position[1]:
            return slot2, slot1
        elif slot1.position[0] < slot2.position[0]:
            return slot1, slot2
        else:
            return slot2, slot1

    def setSettlement(self, player_id:int, slot:Slot, ignoreConnect = False) -> bool:
        if self.players[player_id].settlements == 0:
            # 聚居地达到上限
            return False
        else:
            connect = ignoreConnect
            for road in self.roads:
                if road.player_id != player_id:
                    continue
                if road.slot1 == slot or road.slot2 == slot:
                    connect = True

            hasNeighbor = False
            for slotx in self.getNeighborSlots(slot):
                if slotx.player_id != -1:
                    hasNeighbor = True

            if connect and not hasNeighbor and slot.build_settlement(player_id):
                self.players[player_id].settlements = self.players[player_id].settlements - 1
                return True
            else:
                return False

    def setCity(self, player_id:int, slot:Slot) -> bool:
        if self.players[player_id].cities == 0:
            # 城市达到上限
            return False
        else:
            if slot.build_city(player_id):
                self.players[player_id].cities = self.players[player_id].cities - 1
                return True
            else:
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