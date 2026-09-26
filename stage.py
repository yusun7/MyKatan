from enum import Enum
from typing import Self
import game
import animation
import ui

class OptionType(Enum):
    NONE = 0
    ROAD = 1
    SLOT = 2
    DICE = 3
    RESOURCE_CARD = 4
    DEVELOPMENT_CARD = 5
    PLAYER = 6

class Option:
    def __init__(self, type: OptionType, options: list, multi_choice = False):
        self.type = type
        self.options = options
        self.multi_choice = multi_choice

# Stage是用来实现游戏的每个步骤的母类，用法是options提供这个步骤的选项, 然后用choice提交玩家的选择。
# 反复这个步骤直到options返回OptionType.NONE，然后用nextStage进入下一个步骤(或返回上个步骤)
class Stage:
    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Self):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage

    def options(self) -> tuple[OptionType, list]:
        raise NotImplementedError("子类必须实现options")

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        raise NotImplementedError("子类必须实现choose")

    def nextStage(self) -> Self:
        raise NotImplementedError("子类必须实现nextStage")

# 开局第一轮房屋道路选择
class InitialSelectSettlementRound1Stage(Stage):
    class Substage(Enum):
        SETTLEMENT = 0
        ROAD = 1
        END = 2

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Stage = None):
        self.gameui = gameui
        self.katan = gameui.katan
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
            return OptionType.NONE, None


    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        if self.substage == self.Substage.SETTLEMENT:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            slot = input[0]
            if self.katan.setSettlement(self.player_id, slot, True):
                self.slot = slot
                self.substage = self.Substage.ROAD
                return True, [animation.BuildSettlementAnimation(self.player_id, self.slot, self.gameui)]
            else:
                return False, None
        elif self.substage == self.Substage.ROAD:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            road = input[0]
            if self.katan.setRoad(self.player_id, road[0], road[1]):
                self.substage = self.Substage.END
                return True, [] #TODO 添加动画
            else:
                return False
        else:
            return True

    def nextStage(self):
        if (self.substage != self.Substage.END):
            raise RuntimeError("InitialSelectSettlementRound1Stage还没结束时无法进入下个阶段")

        if self.player_id < len(self.katan.players) - 1:
            return InitialSelectSettlementRound1Stage(self.gameui, self.player_id + 1)
        else:
            return InitialSelectSettlementRound2Stage(self.gameui, self.player_id)
        
#开局第二轮房屋选择
class InitialSelectSettlementRound2Stage(Stage):
    class Substage(Enum):
        SETTLEMENT = 0
        ROAD = 1
        END = 2

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Stage = None):
        self.gameui = gameui
        self.katan = gameui.katan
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
                return True, [animation.BuildSettlementAnimation(self.player_id, self.slot, self.gameui)]
            else:
                return False
        elif self.substage == self.Substage.ROAD:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound1Stage只能选一个")

            road = input[0]
            if self.katan.setRoad(self.player_id, road[0], road[1]):
                self.substage = self.Substage.END
                return True, [] #添加动画
            else:
                return False
        else:
            return True

    def nextStage(self):
        if (self.substage != self.Substage.END):
            raise RuntimeError("InitialSelectSettlementRound1Stage还没结束时无法进入下个阶段")

        if self.player_id > 0:
            return InitialSelectSettlementRound2Stage(self.gameui, self.player_id - 1)
        else:
            return ProductionStage(self.gameui, self.player_id)

# 正常回合的资源获取阶段
class ProductionStage(Stage):
    class Substage(Enum):
        DEV_CARD = 0
        ROLL_DICE = 1
        DISCARD_RESOURCE = 2
        ROBBER = 3
        END = 4

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Stage = None):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.substage = self.Substage.DEV_CARD

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.DEV_CARD:
            player = self.katan.players[self.player_id]
            if len(player.development_cards) == 0:
                self.substage = self.Substage.ROLL_DICE
                return self.options()
            else:
                return OptionType.DEVELOPMENT_CARD, player.development_cards
        elif self.substage == self.Substage.ROLL_DICE:
            return OptionType.DICE, []

    def choose(self, input: list) -> bool:
        if self.substage == self.Substage.DEV_CARD:
            #TODO 处理打出的dev card
            return True
        elif self.substage == self.Substage.ROLL_DICE:
            dice_num = input[0]
            if dice_num == 7:
                self.substage = self.Substage.DISCARD_RESOURCE
                return True
            
            for row in self.katan.board:
                for terrian_slot in row:
                    if terrian_slot.num == dice_num:
                        neighbor_slots = self.katan.getTerrianSlotNeighborSlots(terrian_slot)
                        for slot in neighbor_slots:
                            if slot.player_id != -1:
                                for _ in range(slot.vp):
                                    self.katan.giveResource(slot.player_id, terrian_slot.terrian.resource)
        elif self.substage == self.Substage.DISCARD_RESOURCE:
            pass
        