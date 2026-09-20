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
    def __init__(self):
        self.terrian = Terrian.UNKNOWN
        self.num = 0
        self.robber = False

    def set_terrian(self, ter: Terrian):
        self.terrian = ter

    def set_num(self, num: int):
        self.num = num

    def set_robber(self, robber: bool):
        self.robber = robber

# 放房子的节点参数class
class Slot:
    def __init__(self):
        self.vp = 0
        self.player = -1
        self.port = Port.NONE

    def set_port(self, port:Port):
        self.port = port

    def build_settlement(self, player:int) -> bool:
        if self.vp == 0 and self.player == -1:
            self.vp = 1
            self.player = player
            return True 
        else:
            return False

    def build_city(self, player:int) -> bool:
        if self.vp == 1 and self.player == player:
            self.vp = 2
            return True
        else:
            return False

class Shore:
    def __init__(self, id:int, ports:list):
        self.id = id
        self.img_path = f"picture/shore{id}.png"
        self.ports = ports

class Katan:
    def __init__(self,num_player = 4):
        self.num_player = num_player
        #地形数据
        self.board = [[TerrianSlot() for _ in range(3)],
                      [TerrianSlot() for _ in range(4)],
                      [TerrianSlot() for _ in range(5)],
                      [TerrianSlot() for _ in range(4)],
                      [TerrianSlot() for _ in range(3)] ]
        #可放置房屋节点数据
        self.slots = [[Slot() for _ in range(7)],
                      [Slot() for _ in range(9)],
                      [Slot() for _ in range(11)],
                      [Slot() for _ in range(11)],
                      [Slot() for _ in range(9)],
                      [Slot() for _ in range(7)] ]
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