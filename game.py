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

class Katan:
    def __init__(self,num_player = 4):
        self.num_player = num_player
        self.board = [[TerrianSlot() for _ in range(3)],
                      [TerrianSlot() for _ in range(4)],
                      [TerrianSlot() for _ in range(5)],
                      [TerrianSlot() for _ in range(4)],
                      [TerrianSlot() for _ in range(3)] ]
        self.slots = [[Slot() for _ in range(7)],
                      [Slot() for _ in range(9)],
                      [Slot() for _ in range(11)],
                      [Slot() for _ in range(11)],
                      [Slot() for _ in range(9)],
                      [Slot() for _ in range(7)] ]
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
                    terrian.set_robber(True)
                else:
                    # 选择对应数字
                    x = random.randrange(len(numDiscs))
                    terrian.num = numDiscs.pop(x)
        #TODO 设置港口
