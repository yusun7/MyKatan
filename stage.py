from enum import Enum
from typing import Self
import animation
import game
import random
import ui

class OptionType(Enum):
    NONE = 0
    ROAD = 1
    SLOT = 2
    DICE = 3
    RESOURCE_CARD_IN_HAND = 4
    DEVELOPMENT_CARD_IN_HAND = 5
    TERRIAN = 6
    PLAYER = 7
    MAIN_STEP = 8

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
        if len(input) == 0:
            return False, None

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

            road = self.katan.setRoad(self.player_id, input[0][0], input[0][1], True)
            if road:
                self.substage = self.Substage.END
                return True, [animation.BuildRoadAnimation(self.player_id, road, self.gameui)]
            else:
                return False, None
        else:
            return True, []

    def nextStage(self) -> Stage:
        if self.substage != self.Substage.END:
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
                return OptionType.NONE, None

    def choose(self, input: list) -> tuple[bool, list]:
        if len(input) == 0:
            return False, None
        
        if self.substage == self.Substage.SETTLEMENT:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound2Stage只能选一个")

            slot = input[0]
            if self.katan.setSettlement(self.player_id, slot, True):
                self.slot = slot
                neighborsTerrians = self.katan.getSlotNeighborTerrianSlots(slot)
                animations = []
                delay_frame = 3
                end_x, end_y, _, _ = self.katan.players[slot.player_id].pannel_pos.move(100, 75)
                for terrian in neighborsTerrians:
                    if self.katan.giveResource(self.player_id, terrian.terrian.resource):
                        animations.append(animation.ResourceCardAnimation(terrian.terrian.resource, self.gameui.getHexCenter(terrian.position[0], terrian.position[1]), (end_x, end_y), self.gameui, delay = delay_frame))
                        delay_frame += 3
                self.substage = self.Substage.ROAD
                animations.append(animation.BuildSettlementAnimation(self.player_id, self.slot, self.gameui))
                return True, animations
            else:
                return False, None
        elif self.substage == self.Substage.ROAD:
            if len(input) != 1:
                raise ValueError("InitialSelectSettlementRound2Stage只能选一个")

            road = self.katan.setRoad(self.player_id, input[0][0], input[0][1], True)
            if road:
                self.substage = self.Substage.END
                return True, [animation.BuildRoadAnimation(self.player_id, road, self.gameui)]
            else:
                return False, None
        else:
            return True, []

    def nextStage(self) -> Stage:
        if (self.substage != self.Substage.END):
            raise RuntimeError("InitialSelectSettlementRound2Stage还没结束时无法进入下个阶段")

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
        ROB_RESOURCE = 4
        END = 5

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
            return OptionType.DICE, None
        elif self.substage == self.Substage.DISCARD_RESOURCE:
            return OptionType.NONE, None
        elif self.substage == self.Substage.ROBBER:
            terrians = []
            for rows in self.katan.board:
                for terrian_slot in rows:
                    if not terrian_slot.robber:
                        terrians.append(terrian_slot)
            return OptionType.TERRIAN, terrians
        elif self.substage == self.Substage.ROB_RESOURCE:
            target_player_ids = []
            for slot in self.katan.getTerrianSlotNeighborSlots(self.katan.robber_location):
                if slot.player_id != -1 and slot.player_id != self.player_id and slot.player_id not in target_player_ids:
                    target_player_ids.append(slot.player_id)

            if len(target_player_ids) == 0:
                self.substage = self.Substage.END
                return OptionType.NONE, None
            return OptionType.PLAYER, target_player_ids
        elif self.substage == self.Substage.END:
            return OptionType.NONE, None
        else:
            raise RuntimeError("ProductionStage不应该出现这种情况")

    def choose(self, input: list) -> tuple[bool, list]:
        if len(input) == 0:
            return False, None

        if self.substage == self.Substage.DEV_CARD:
            #TODO 处理打出的dev card
            return True, []
        elif self.substage == self.Substage.ROLL_DICE:
            dice_num = input[0] + input[1]
            print(f"{input}: {dice_num}")
            if dice_num < 2 or dice_num > 12:
                raise RuntimeError("骰子投出小于2或大于12的数字")

            animations = [animation.RollDiceAnimation(input[0], input[1], self.gameui)]
            if dice_num == 7:
                self.substage = self.Substage.DISCARD_RESOURCE
                return True, animations

            delay_frame = 0
            for row in self.katan.board:
                for terrian_slot in row:
                    if terrian_slot.num == dice_num and not terrian_slot.robber:
                        neighbor_slots = self.katan.getTerrianSlotNeighborSlots(terrian_slot)
                        for slot in neighbor_slots:
                            if slot.player_id != -1:
                                for _ in range(slot.vp):
                                    self.katan.giveResource(slot.player_id, terrian_slot.terrian.resource)
                                    end_x, end_y, _, _ = self.katan.players[slot.player_id].pannel_pos.move(100, 75)
                                    delay_frame += 3
                                    #TODO: 需要想办法让delay可以和骰子动画联动，骰子动画提前结束发牌动画需要提前开始
                                    animations.append(animation.ResourceCardAnimation(terrian_slot.terrian.resource, self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1]), (end_x, end_y), self.gameui, delay = 200 + delay_frame))
            self.substage = self.Substage.END
            return True, animations
        elif self.substage == self.Substage.DISCARD_RESOURCE:
            raise RuntimeError("DISCARD_RESOURCE substage不应该有choose阶段")
        elif self.substage == self.Substage.ROBBER:
            terrian_slot = input[0]
            previous_slot = self.katan.robber_location
            self.katan.setRobber(terrian_slot)
            self.substage = self.Substage.ROB_RESOURCE
            return True, [animation.MoveRobberAnimation(previous_slot, self.gameui)]
        elif self.substage == self.Substage.ROB_RESOURCE:
            target_player_id = input[0]
            target_player_resources = self.katan.players[target_player_id].resource_cards
            if len(target_player_resources) == 0:
                self.substage = self.Substage.END
                return True, []
            else:
                resource = target_player_resources[random.randrange(0 ,len(target_player_resources))]
                target_player_resources.remove(resource)
                self.katan.players[self.player_id].resource_cards.append(resource)
                self.substage = self.Substage.END
                start_x, start_y, _, _ = self.katan.players[target_player_id].pannel_pos.move(100, 75)
                end_x, end_y, _, _ = self.katan.players[self.player_id].pannel_pos.move(100, 75)

                return True, [animation.ResourceCardAnimation(resource, (start_x, start_y), (end_x, end_y), self.gameui)]
        else:
            return True, []

    def nextStage(self) -> Stage:
        if self.substage == self.Substage.DISCARD_RESOURCE:
            self.substage = self.Substage.ROBBER
            end_player_id = self.player_id - 1
            if self.player_id == 0:
                end_player_id = len(self.katan.players) - 1
            return DiscardResourceStage(self.gameui, self.player_id, end_player_id, self)
        elif self.substage == self.Substage.END:
            return MainStage(self.gameui, self.player_id)
        else:
            raise RuntimeError("InitialSelectSettlementRound1Stage还没结束时无法进入下个阶段")
        
class DiscardResourceStage(Stage):
    def __init__(self, gameui: ui.GameUi, player_id: int, end_player_id: int, last_stage: Stage):
        self.gameui = gameui
        self.player = gameui.katan.players[player_id]
        self.player_id = player_id
        self.end_player_id = end_player_id
        self.last_stage = last_stage
        resource_cards = self.player.resource_cards
        self.discard_resource_num = 0
        if len(resource_cards) > 7:
            self.discard_resource_num = len(resource_cards) // 2

    def options(self) -> tuple[OptionType, list]:
        if self.discard_resource_num > 0:
            return OptionType.RESOURCE_CARD_IN_HAND, self.player.resource_cards
        else:
            return OptionType.NONE, None

    def choose(self, input: list) -> tuple[bool, list]:
        if self.discard_resource_num > 0:
            if len(input) <= self.discard_resource_num:
                animations = []
                delay_frame = 0
                for resource_card in input:
                    self.player.resource_cards.remove(resource_card)
                    start_x, start_y, _, _ = self.player.pannel_pos.move(100, 75)
                    delay_frame += 3
                    animations.append(animation.ResourceCardAnimation(
                                        resource_card,(start_x, start_y),
                                        self.gameui.getHexCenter(self.gameui.katan.robber_location.position[0], self.gameui.katan.robber_location.position[1]),
                                        self.gameui,
                                        delay=delay_frame))
                self.discard_resource_num -= len(input)
                return True, animations
            else:
                return False, None
        else:
            return True, []

    def nextStage(self) -> Stage:
        if (self.discard_resource_num > 0):
            raise RuntimeError("DiscardResourceStage没弃完卡时无法进入下一个阶段")
    
        if self.player_id == self.end_player_id:
            return self.last_stage
        else:
            next_player_id = self.player_id + 1
            if next_player_id < len(self.gameui.katan.players):
                return DiscardResourceStage(self.gameui, next_player_id, self.end_player_id, self.last_stage)
            else:
                return DiscardResourceStage(self.gameui, 0, self.end_player_id, self.last_stage)

class MainStage(Stage):
    class Substage(Enum):
        WAITING = 0
        BUILD_DEV_CARD = 1
        BUILD_ROAD = 2
        BUILD_SETTLEMENT = 3
        BUILD_CITY = 4
        TRADE_WITH_BANK = 5
        TRADE_WITH_BANK_2 = 6
        TRADE_WITH_PLAYER = 7
        TRADE_WITH_PLAYER_2 = 8
        USE_DEV_CARD = 9
        END = 10

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: Stage = None):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player = gameui.katan.players[player_id]
        self.player_id = player_id
        self.last_stage = last_stage
        self.substage = self.Substage.WAITING

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.WAITING:
            options = []
            num_wood = 0
            num_brick = 0
            num_wheat = 0
            num_wool = 0
            num_ore = 0
            for resource in self.player.resource_cards:
                match resource:
                    case game.ResourceCard.WOOD:
                        num_wood += 1
                    case game.ResourceCard.BRICK:
                        num_brick += 1
                    case game.ResourceCard.WHEAT:
                        num_wheat += 1
                    case game.ResourceCard.WOOL:
                        num_wool += 1
                    case game.ResourceCard.ORE:
                        num_ore += 1
                    case _:
                        print(f"Unknown resource: {resource}")
            buildable_settlement_num = len(self.getBuilableSettlements())
            buildable_city_num = 5 - self.player.settlements
            if num_wood > 0 and num_brick > 0 and num_wheat > 0 and num_wool > 0 and buildable_settlement_num > 0 and self.player.settlements > 0:
                options.append(self.Substage.BUILD_SETTLEMENT)
            if num_wool >=2 and num_ore >= 3 and buildable_city_num > 0:
                options.append(self.Substage.BUILD_CITY)
            if num_wool > 0 and num_wheat > 0 and num_ore > 0 and len(self.katan.development_cards) > 0:
                options.append(self.Substage.BUILD_DEV_CARD)
            if num_wood > 0 and num_brick > 0:
                options.append(self.Substage.BUILD_ROAD)
            if len(self.player.resource_cards) > 0:
                options.append(self.Substage.TRADE_WITH_BANK)
                options.append(self.Substage.TRADE_WITH_PLAYER)
            if len(self.player.development_cards) > 0:
                options.append(self.Substage.USE_DEV_CARD)
            options.append(self.Substage.END)
            return OptionType.MAIN_STEP, options
        elif self.substage == self.Substage.BUILD_DEV_CARD:
            raise RuntimeError("BUILD_DEV_CARD没有options")
        elif self.Substage == self.Substage.BUILD_ROAD:
            roads = self.getBuildableRoads()
            if len(roads) == 0:
                self.substage = self.Substage.WAITING
                return self.options
            else:
                return OptionType.ROAD, roads
        elif self.substage == self.Substage.BUILD_SETTLEMENT:
            settlements = self.getBuilableSettlements()
            if len(settlements) == 0:
                self.substage = self.Substage.WAITING
                return self.options
            else:
                return OptionType.SLOT, settlements
        elif self.substage == self.Substage.BUILD_CITY:
            cities = self.katan.getSettlements(self.player_id)
            if (len(cities) == 0):
                self.substage = self.Substage.WAITING
                return self.options
            else:
                return OptionType.SLOT, cities
        elif self.substage == self.Substage.TRADE_WITH_BANK:
            # TODO 选择和bank交易的资源卡牌
            pass
        elif self.substage == self.Substage.TRADE_WITH_BANK_2:
            # TODO 选择获取bank的资源卡牌
            pass
        elif self.substage == self.Substage.TRADE_WITH_PLAYER:
            # TODO 选择交易的资源卡牌
            pass
        elif self.substage == self.Substage.TRADE_WITH_PLAYER_2:
            # TODO 选择需要的资源卡牌
            pass
        elif self.substage == self.Substage.USE_DEV_CARD:
            # TODO 选择使用的卡牌
            pass
        elif self.substage == self.Substage.END:
            return OptionType.NONE, None
        else:
            raise RuntimeError(f"{self.substage.name}没有options")

    def choose(self, input: list) -> tuple[bool, list]:
        if len(input) == 0:
            self.substage = self.Substage.WAITING
            return True, []

        if self.substage == self.Substage.WAITING:
            match input[0]:
                case self.Substage.BUILD_DEV_CARD:
                    pass #TODO 处理dev card抽取
                case self.Substage.BUILD_ROAD | self.Substage.BUILD_CITY | self.Substage.BUILD_SETTLEMENT:
                    self.substage = input[0]
                    return True, []
                #TODO 处理其它选项
                case _:
                    raise RuntimeError(f"未知选项{input[0]}")
        elif self.substage == self.Substage.BUILD_ROAD:
            if len(input) == 0:
                self.substage = self.Substage.WAITING
                return True, []

            road = self.katan.setRoad(self.player_id, input[0][0], input[0][1])
            if road == None:
                return False, None
            else:
                self.substage = self.Substage.WAITING
                return True, [animation.BuildRoadAnimation(self.player_id, road, self.gameui)]
        elif self.substage == self.Substage.BUILD_SETTLEMENT:
            if len(input) == 0:
                self.substage = self.Substage.WAITING
                return True, []

            settlement = self.katan.setSettlement(self.player_id, input[0])
            if settlement == None:
                return False, None
            else:
                self.substage = self.Substage.WAITING
                return True, [animation.BuildSettlementAnimation(self.player_id, settlement, self.gameui)]
        elif self.substage == self.Substage.BUILD_CITY:
            if len(input) == 0:
                self.substage = self.Substage.WAITING
                return True, []
                
            city = self.katan.setCity(self.player_id, input[0])
            if city == None:
                return False, None
            else:
                self.substage = self.Substage.WAITING
                return True, [animation.BuildCityAnimation(self.player_id, city, self.gameui)]
        else:#TODO 处理其它的阶段
            pass

    def nextStage(self) -> Stage:
        if self.substage != self.Substage.END:
            return self

        next_player_id = self.player_id + 1
        if next_player_id < len(self.gameui.katan.players):
            return ProductionStage(self.gameui, next_player_id)
        else:
            return ProductionStage(self.gameui, 0)

    def getBuildableRoads(self) -> list[tuple[game.Slot, game.Slot]]:
        anchors = set()
        result = set()

        for row in self.katan.slots:
            for slot in row:
                if slot.player_id == self.player_id:
                    anchors.add(slot)

        for road in self.katan.roads:
            if road.player_id == self.player_id:
                if road.slot1.player_id == -1 or road.slot1.player_id == self.player_id:
                    anchors.add(road.slot1)
                if road.slot2.player_id == -1 or road.slot2.player_id == self.player_id:
                    anchors.add(road.slot2)

        for anchor in anchors:
            for neighbor in self.katan.getNeighborSlots(anchor):
                slot1, slot2 = game.Katan.orderSlots(anchor, neighbor)
                key = (slot1, slot2)
                if self.katan.getRoad(slot1, slot2) is not None:
                    continue
                result.add(key)

        return list(result)

    def getBuilableSettlements(self) -> list[game.Slot]:
        result = set()
        for road in self.katan.roads:
            if road.player_id == self.player_id:
                if road.slot1.player_id == -1 and not self.katan.hasNeighborBuilding(road.slot1):
                    result.add(road.slot1)
                if road.slot2.player_id == -1 and not self.katan.hasNeighborBuilding(road.slot2):
                    result.add(road.slot2)

        return list(result)


        
        
