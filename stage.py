from enum import Enum
from typing import Self
import game

class OptionType(Enum):
    NONE = 0
    ROAD = 1
    SLOT = 2
    TERRIAN = 3
    RESOURCE_CARD = 4
    PLAYER = 5

class Option:
    def __init__(self, type: OptionType, options: list, multi_choice = False):
        self.type = type
        self.options = options
        self.multi_choice = multi_choice

# Stage是用来实现游戏的每个步骤的母类，用法是options提供这个步骤的选项, 然后用choice提交玩家的选择。
# 反复这个步骤直到options返回OptionType.NONE，然后用nextStage进入下一个步骤(或返回上个步骤)
class Stage:
    def __init__(self, katan: game.Katan, player_id: int, last_stage: Self):
        self.katan = katan
        self.player_id = player_id
        self.last_stage = last_stage

    def options(self) -> tuple[OptionType, list]:
        raise NotImplementedError("子类必须实现option")

    def choose(self, input: list) -> bool:
        raise NotImplementedError("子类必须实现choice")

    def nextStage(self) -> Self:
        raise NotImplementedError("子类必须实现action")

# 开局第一轮房屋道路选择
class InitialSelectSettlementRound1Stage(Stage):
    class Substage(Enum):
        SETTLEMENT = 0
        ROAD = 1
        END = 2

    def __init__(self, katan: game.Katan, player_id: int, last_stage: Stage = None):
        self.katan = katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.substage = self.Substage.SETTLEMENT
        self.slot = None

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.SETTLEMENT:
            available_slots = []
            for rows in self.katan.slots:
                for slot in rows:
                    if self.katan.validForBuildSettlement(slot):
                        available_slots.append(slot)
            return OptionType.SLOT, available_slots
        elif self.substage == self.Substage.ROAD:
            available_road = []
            neighbors = self.katan.getNeighborSlots(self.slot)
            for slotx in neighbors:
                available_road.append((self.slot, slotx))
            return OptionType.ROAD, available_road
        else:
            return OptionType.NONE, []


    def choose(self, input: list) -> bool:
        if self.substage == self.Substage.SETTLEMENT:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            slot = input[0]
            if self.katan.setSettlement(self.player_id, slot, True):
                self.slot = slot
                self.substage = self.Substage.ROAD
                return True
            else:
                return False
        elif self.substage == self.Substage.ROAD:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            road = input[0]
            if self.katan.setRoad(self.player_id, road[0], road[1]):
                self.substage = self.Substage.END
                return True
            else:
                return False
        else:
            return True

    def nextStage(self):
        if (self.substage != self.Substage.END):
            raise RuntimeError("InitialSelectSettlementRound1Stage还没结束时无法进入下个阶段")

        if self.player_id < len(self.katan.players) - 1:
            return InitialSelectSettlementRound1Stage(self.katan, self.player_id + 1)
        else:
            return InitialSelectSettlementRound2Stage(self.katan, self.player_id)
        
#开局第二轮房屋选择
class InitialSelectSettlementRound2Stage(Stage):
    class Substage(Enum):
        SETTLEMENT = 0
        ROAD = 1
        END = 2

    def __init__(self, katan: game.Katan, player_id: int, last_stage: Stage = None):
        self.katan = katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.substage = self.Substage.SETTLEMENT
        self.slot = None

    def options(self) -> tuple[OptionType, list]:
            if self.substage == self.Substage.SETTLEMENT:
                available_slots = []
                for rows in self.katan.slots:
                    for slot in rows:
                        if self.katan.validForBuildSettlement(slot):
                            available_slots.append(slot)
                return OptionType.SLOT, available_slots
            elif self.substage == self.Substage.ROAD:
                available_road = []
                neighbors = self.katan.getNeighborSlots(self.slot)
                for slotx in neighbors:
                    available_road.append((self.slot, slotx))
                return OptionType.ROAD, available_road
            else:
                return OptionType.NONE, []

    def choose(self, input: list) -> bool:
        if self.substage == self.Substage.SETTLEMENT:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            slot = input[0]
            if self.katan.setSettlement(self.player_id, slot, True):
                self.slot = slot
                neighborsTerrians = self.katan.getSlotNeighborTerrianSlots(slot)
                for terrian in neighborsTerrians:
                    self.katan.giveResource(self.player_id, terrian.terrian.resource)
                self.substage = self.Substage.ROAD
                return True
            else:
                return False
        elif self.substage == self.Substage.ROAD:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            road = input[0]
            if self.katan.setRoad(self.player_id, road[0], road[1]):
                self.substage = self.Substage.END
                return True
            else:
                return False
        else:
            return True

    def nextStage(self):
        if (self.substage != self.Substage.END):
            raise RuntimeError("InitialSelectSettlementRound1Stage还没结束时无法进入下个阶段")

        if self.player_id > 0:
            return InitialSelectSettlementRound2Stage(self.katan, self.player_id - 1)
        else:
            return ProductionStage(self.katan, self.player_id)

# 正常回合的资源获取阶段
class ProductionStage(Stage):
    pass