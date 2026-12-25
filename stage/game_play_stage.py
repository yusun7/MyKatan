from enum import Enum
import animation
import stage.dev_card_stage as dev_card_stage
import game
import random
from stage.stage import Stage, OptionType
import game_ui.ui as ui

class StartGameStage(Stage):
    def __init__(self, gameui: ui.GameUi, player_id: int = 0, last_stage: Stage = None):
        self.gameui = gameui
        self.player_id = player_id

    def options(self) -> tuple[OptionType, list]:
        return OptionType.NONE, None

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        return False, None

    def nextStage(self) -> Stage:
        return InitialSelectSettlementRound1Stage(self.gameui, 0)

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
                return True, [animation.BuildSettlementAnimation(self.player_id, self.slot, self.gameui), animation.ShakeAnimation(self.gameui, duration=5, amplitude=5, delay=15)]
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
                animations.append(animation.ShakeAnimation(self.gameui, duration=5, amplitude=5, delay=15))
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
        self.dev_card_played = False
        self.dev_card = None

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.DEV_CARD:
            player = self.katan.players[self.player_id]
            usable_dev_card = [ dev_card for dev_card in player.development_cards if dev_card != game.DevelopmentCard.VICTORY_POINT ]
            if self.dev_card != None:
                return OptionType.NONE, None
            elif len(usable_dev_card) == 0:
                self.substage = self.Substage.ROLL_DICE
                return self.options()
            else:
                return OptionType.DEVELOPMENT_CARD_IN_HAND, usable_dev_card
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
                if (slot.player_id != -1 and slot.player_id != self.player_id and
                        slot.player_id not in target_player_ids and
                        len(self.katan.players[slot.player_id].resource_cards) > 0):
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
        if len(input) == 0 and \
           self.substage != self.Substage.DEV_CARD and \
           self.substage != self.Substage.ROLL_DICE:
            return False, None

        if self.substage == self.Substage.DEV_CARD:
            if len(input) == 0:
                self.substage = self.Substage.ROLL_DICE
                return True, []

            dev_card = input[0]
            if dev_card == game.DevelopmentCard.VICTORY_POINT or dev_card not in self.katan.players[self.player_id].development_cards:
                return False, None

            self.dev_card = dev_card
            return True, [ animation.DevCardAnimation(self.player_id, dev_card, False, self.gameui) ]
        elif self.substage == self.Substage.ROLL_DICE:
            dice1 = random.randint(1, 6)
            dice2 = random.randint(1, 6)
            dice_num = dice1 + dice2
            print(f"Dice result: {dice1} + {dice2} = {dice_num}")
            if dice_num < 2 or dice_num > 12:
                raise RuntimeError("骰子投出小于2或大于12的数字")

            animations = [animation.RollDiceAnimation(dice1, dice2, self.gameui)]
            if dice_num == 7:
                animations.append(animation.ShakeAnimation(self.gameui, duration = 5, amplitude = 5, wait_animation = animations[0]))
                self.substage = self.Substage.DISCARD_RESOURCE
                return True, animations

            delay_frame = 0
            for row in self.katan.board:
                for terrian_slot in row:
                    # 沙漠没有被赋值，永远不会等于dice_num
                    if terrian_slot.num == dice_num and not terrian_slot.robber:
                        neighbor_slots = self.katan.getTerrianSlotNeighborSlots(terrian_slot)
                        for slot in neighbor_slots:
                            if slot.player_id != -1:
                                for _ in range(slot.vp):
                                    self.katan.giveResource(slot.player_id, terrian_slot.terrian.resource)
                                    end_x, end_y, _, _ = self.katan.players[slot.player_id].pannel_pos.move(100, 75)
                                    delay_frame += 3
                                    animations.append(animation.ResourceCardAnimation(terrian_slot.terrian.resource, self.gameui.getHexCenter(terrian_slot.position[0], terrian_slot.position[1]), (end_x, end_y), self.gameui, delay = delay_frame, wait_animation=animations[0]))
            self.substage = self.Substage.END
            return True, animations
        elif self.substage == self.Substage.DISCARD_RESOURCE:
            raise RuntimeError("DISCARD_RESOURCE substage不应该有choose阶段")
        elif self.substage == self.Substage.ROBBER:
            terrian_slot = input[0]
            previous_slot = self.katan.robber_location
            self.katan.setRobber(terrian_slot)
            self.substage = self.Substage.ROB_RESOURCE
            return True, [animation.MoveRobberAnimation(previous_slot, self.gameui), animation.ShakeAnimation(self.gameui, duration = 5, amplitude = 5, delay = 40)]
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
        if self.substage == self.Substage.DEV_CARD:
            self.substage = self.Substage.ROLL_DICE
            self.dev_card_played = True
            match self.dev_card:
                case game.DevelopmentCard.MONOPOLY:
                    return dev_card_stage.MonopolyStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.ROAD_BUILDING:
                    return dev_card_stage.RoadBuildingStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.INVENTION:
                    return dev_card_stage.InventionStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.KNIGHT:
                    return dev_card_stage.KnightStage(self.gameui, self.player_id, self)
                case _:
                    return self
        elif self.substage == self.Substage.DISCARD_RESOURCE:
            self.substage = self.Substage.ROBBER
            end_player_id = self.player_id - 1
            if self.player_id == 0:
                end_player_id = len(self.katan.players) - 1
            return DiscardResourceStage(self.gameui, self.player_id, end_player_id, self)
        elif self.substage == self.Substage.END:
            return MainStage(self.gameui, self.player_id, self.dev_card_played)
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
            if len(input) == self.discard_resource_num:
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

    def __init__(self, gameui: ui.GameUi, player_id: int, dev_card_played: bool = False, last_stage: Stage = None):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player = gameui.katan.players[player_id]
        self.player_id = player_id
        self.last_stage = last_stage
        self.substage = self.Substage.WAITING

        # 发展卡数据
        self.dev_card_played = dev_card_played
        self.dev_card = None
        self.new_draw_dev_card = []

        # Bank trade数据
        self.trade_out_resources = None
        self.trade_in_resources = None
        self.num_resources = 0

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.WAITING:
            options = []
            resource_count = self._resource_list_to_count(self.player.resource_cards)
            buildable_settlement_num = len(self.getBuilableSettlements())
            buildable_city_num = 5 - self.player.settlements
            if resource_count[game.ResourceCard.WOOD] > 0 and \
               resource_count[game.ResourceCard.BRICK] > 0 and \
               resource_count[game.ResourceCard.WHEAT] > 0 and \
               resource_count[game.ResourceCard.WOOL] > 0 and \
               buildable_settlement_num > 0 and self.player.settlements > 0:
                options.append(self.Substage.BUILD_SETTLEMENT)
            if resource_count[game.ResourceCard.WHEAT] >=2 and \
               resource_count[game.ResourceCard.ORE] >= 3 and \
               buildable_city_num > 0:
                options.append(self.Substage.BUILD_CITY)
            if resource_count[game.ResourceCard.WOOL] > 0 and \
               resource_count[game.ResourceCard.WHEAT] > 0 and \
               resource_count[game.ResourceCard.ORE] > 0 and \
               len(self.katan.development_cards) > 0:
                options.append(self.Substage.BUILD_DEV_CARD)
            if resource_count[game.ResourceCard.WOOD] > 0 and \
               resource_count[game.ResourceCard.BRICK] > 0 and \
                len(self.katan.getBuildableRoads(self.player_id)) > 0:
                options.append(self.Substage.BUILD_ROAD)
            if len(self.player.resource_cards) > 0:
                options.append(self.Substage.TRADE_WITH_BANK)
                options.append(self.Substage.TRADE_WITH_PLAYER)
            if len(self._getUsableDevCards()) > 0 and not self.dev_card_played:
                options.append(self.Substage.USE_DEV_CARD)
            options.append(self.Substage.END)
            return OptionType.MAIN_STEP, options
        elif self.substage == self.Substage.BUILD_DEV_CARD:
            # 这个substage应该在WAITING stage的choose阶段直接处理
            # 而不应该进入这个substage
            self.substage = self.Substage.WAITING
            return self.options()
        elif self.substage == self.Substage.BUILD_ROAD:
            roads = self.katan.getBuildableRoads(self.player_id)
            if len(roads) == 0:
                self.substage = self.Substage.WAITING
                return self.options()
            else:
                return OptionType.ROAD, roads
        elif self.substage == self.Substage.BUILD_SETTLEMENT:
            settlements = self.getBuilableSettlements()
            if len(settlements) == 0:
                self.substage = self.Substage.WAITING
                return self.options()
            else:
                return OptionType.SLOT, settlements
        elif self.substage == self.Substage.BUILD_CITY:
            cities = self.katan.getSettlements(self.player_id)
            if (len(cities) == 0):
                self.substage = self.Substage.WAITING
                return self.options()
            else:
                return OptionType.SLOT, cities
        elif self.substage == self.Substage.TRADE_WITH_BANK:
            return OptionType.RESOURCE_CARD_IN_HAND, self.player.resource_cards
        elif self.substage == self.Substage.TRADE_WITH_BANK_2:
            available_resources = [k for k, v in self.trade_out_resources.items() if v == 0]
            available_resources.insert(0, self.num_resources)
            return OptionType.RESOURCE, available_resources
        elif self.substage == self.Substage.TRADE_WITH_PLAYER:
            return OptionType.RESOURCE_CARD_IN_HAND, self.player.resource_cards
        elif self.substage == self.Substage.TRADE_WITH_PLAYER_2:
            if self.trade_in_resources == None:
                available_resources = [k for k, v in self.trade_out_resources.items() if v == 0]
                available_resources.insert(0, None)
                return OptionType.RESOURCE, available_resources
            else:
                return OptionType.NONE, None
        elif self.substage == self.Substage.USE_DEV_CARD:
            usable_dev_card = self._getUsableDevCards()
            if len(usable_dev_card) == 0:
                self.substage = self.Substage.WAITING
                return self.options()
            elif self.dev_card != None:
                return OptionType.NONE, None
            else:
                return OptionType.DEVELOPMENT_CARD_IN_HAND, usable_dev_card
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
                    dev_card = self.katan.giveDevCard(self.player_id)
                    if dev_card == None:
                        return False, None
                    else:
                        self.new_draw_dev_card.append(dev_card)
                        return True, [ animation.DevCardAnimation(self.player_id, dev_card, True, self.gameui) ]
                case self.Substage.BUILD_ROAD | self.Substage.BUILD_CITY | self.Substage.BUILD_SETTLEMENT | \
                     self.Substage.END:
                    self.substage = input[0]
                    return True, []
                case self.Substage.USE_DEV_CARD:
                    if self.dev_card_played:
                        return False, None
                    else:
                        self.substage = input[0]
                        return True, []
                case self.Substage.TRADE_WITH_BANK | self.Substage.TRADE_WITH_PLAYER:
                    self.trade_out_resources = None
                    self.trade_in_resources = None
                    self.substage = input[0]
                    return True, []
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
                animations = [ animation.BuildRoadAnimation(self.player_id, road, self.gameui) ]
                changed, new_player, old_player = self.katan.updateLongestRoad()
                if changed:
                    animations.append(animation.SpecialCardAnimation(new_player, old_player, False, self.gameui, delay=20))
                self.substage = self.Substage.WAITING
                return True, animations
        elif self.substage == self.Substage.BUILD_SETTLEMENT:
            if len(input) == 0:
                self.substage = self.Substage.WAITING
                return True, []

            settlement = self.katan.setSettlement(self.player_id, input[0])
            if settlement == None:
                return False, None
            else:
                animations = [ animation.BuildSettlementAnimation(self.player_id, settlement, self.gameui), animation.ShakeAnimation(self.gameui, duration=5, amplitude=5, delay=15) ]
                changed, new_player, old_player = self.katan.updateLongestRoad()
                if changed:
                    animations.append(animation.SpecialCardAnimation(new_player, old_player, False, self.gameui, delay=15))
                self.substage = self.Substage.WAITING
                return True, animations
        elif self.substage == self.Substage.BUILD_CITY:
            if len(input) == 0:
                self.substage = self.Substage.WAITING
                return True, []
                
            city = self.katan.setCity(self.player_id, input[0])
            if city == None:
                return False, None
            else:
                self.substage = self.Substage.WAITING
                return True, [animation.BuildCityAnimation(self.player_id, city, self.gameui), animation.ShakeAnimation(self.gameui, duration=10, amplitude=8, delay=30)]
        elif self.substage == self.Substage.BUILD_DEV_CARD:
            raise RuntimeError("MainStage不应该可以进入BUILD_DEV_CARD阶段")
        elif self.substage == self.Substage.USE_DEV_CARD:
            dev_card = input[0]
            if dev_card not in self._getUsableDevCards():
                return False, None

            self.dev_card = dev_card
            return True, [ animation.DevCardAnimation(self.player_id, dev_card, False, self.gameui) ]
        elif self.substage == self.Substage.TRADE_WITH_BANK:
            trade_resource_count = self._resource_list_to_count(input)
            if not self._playerResourcesCheck(trade_resource_count):
                # 如果玩家手牌资源不够，拒绝交换资源
                return False, None

            if all(v != 0 for v in trade_resource_count.values()):
                # 全部资源都有的话，拒绝交换资源
                return False, None

            self.num_resources = 0
            for resource, count in trade_resource_count.items():
                if count % self.player.trade_rates[resource] != 0:
                    return False, None
                self.num_resources += count // self.player.trade_rates[resource]

            self.trade_out_resources = trade_resource_count
            self.substage = self.Substage.TRADE_WITH_BANK_2
            return True, []
        elif self.substage == self.Substage.TRADE_WITH_BANK_2:
            if len(input) != self.num_resources:
                return False, None

            available_resources = [k for k, v in self.trade_out_resources.items() if v == 0]
            if any(x not in available_resources for x in input):
                # 选择的资源里有不允许交换的资源
                return False, None

            animations = []
            player_x, player_y, _, _ = self.player.pannel_pos.move(100, 75)
            bank_x, bank_y = self.gameui.resource_card_rect.center
            delay_frame = 0
            for resource, count in self.trade_out_resources.items():
                for _ in range(0, count):
                    self.player.resource_cards.remove(resource)
                    animations.append(animation.ResourceCardAnimation(resource, (player_x, player_y), (bank_x, bank_y), self.gameui, delay=delay_frame))
                    delay_frame += 3

            for resource in input:
                self.katan.giveResource(self.player_id, resource)
                animations.append(animation.ResourceCardAnimation(resource, (bank_x, bank_y), (player_x, player_y), self.gameui, delay=delay_frame))
                delay_frame += 3

            self.substage = self.Substage.WAITING
            return True, animations
        elif self.substage == self.Substage.TRADE_WITH_PLAYER:
            trade_resource_count = self._resource_list_to_count(input)
            if not self._playerResourcesCheck(trade_resource_count):
                # 如果玩家手牌资源不够，拒绝交换资源
                return False, None

            if all(v != 0 for v in trade_resource_count.values()):
                # 全部资源都有的话，拒绝交换资源
                return False, None

            self.trade_out_resources = trade_resource_count
            self.substage = self.Substage.TRADE_WITH_PLAYER_2
            return True, []
        elif self.substage == self.Substage.TRADE_WITH_PLAYER_2:
            available_resources = [k for k, v in self.trade_out_resources.items() if v == 0]
            if any(x not in available_resources for x in input):
                # 选择的资源里有不允许交换的资源
                return False, None

            self.trade_in_resources = self._resource_list_to_count(input)
            return True, []
        else:
            pass

    def nextStage(self) -> Stage:
        if self.substage == self.Substage.USE_DEV_CARD:
            self.substage = self.Substage.WAITING
            self.dev_card_played = True
            match self.dev_card:
                case game.DevelopmentCard.MONOPOLY:
                    return dev_card_stage.MonopolyStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.ROAD_BUILDING:
                    return dev_card_stage.RoadBuildingStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.INVENTION:
                    return dev_card_stage.InventionStage(self.gameui, self.player_id, self)
                case game.DevelopmentCard.KNIGHT:
                    return dev_card_stage.KnightStage(self.gameui, self.player_id, self)
                case _:
                    return self
        elif self.substage == self.Substage.TRADE_WITH_PLAYER_2:
            self.substage = self.Substage.WAITING
            next_player_id = self.player_id + 1 if self.player_id + 1 != len(self.gameui.katan.players) else 0
            
            # trade_in_resource和trade_out_resource调换位置，因为对于交易对象trade_in和trade_out是反过来的
            return PlayerTradeStage(self.gameui, self.player_id, next_player_id, self.trade_in_resources, self.trade_out_resources, {}, self)
        elif self.substage != self.Substage.END:
            self.substage = self.Substage.WAITING
            return self

        next_player_id = self.player_id + 1
        if next_player_id < len(self.gameui.katan.players):
            return ProductionStage(self.gameui, next_player_id)
        else:
            return ProductionStage(self.gameui, 0)

    def getBuilableSettlements(self) -> list[game.Slot]:
        result = set()
        for road in self.katan.roads:
            if road.player_id == self.player_id:
                if road.slot1.player_id == -1 and not self.katan.hasNeighborBuilding(road.slot1):
                    result.add(road.slot1)
                if road.slot2.player_id == -1 and not self.katan.hasNeighborBuilding(road.slot2):
                    result.add(road.slot2)

        return list(result)

    # 检查玩家是否有足够的资源
    def _playerResourcesCheck(self, resources_count:dict[game.ResourceCard, int]) -> bool:
            player_resource_count = self._resource_list_to_count(self.player.resource_cards)
            for resource, count in resources_count.items():
                if player_resource_count[resource] < count:
                    return False

            return True

    def _resource_list_to_count(self, resources: list[game.ResourceCard]) -> dict[game.ResourceCard, int]:
        resource_count = {
            game.ResourceCard.WOOD: 0,
            game.ResourceCard.BRICK: 0,
            game.ResourceCard.WOOL: 0,
            game.ResourceCard.WHEAT: 0,
            game.ResourceCard.ORE: 0
        }
        for resource in resources:
            resource_count[resource] += 1
            
        return resource_count

    def _getUsableDevCards(self) -> list[game.DevelopmentCard]:
        # 统计手牌里每种可打出的卡（排除胜利点卡）
        playable = {}
        for dev_card in self.player.development_cards:
            if dev_card == game.DevelopmentCard.VICTORY_POINT:
                continue
            playable[dev_card] = playable.get(dev_card, 0) + 1

        # 扣掉本回合抽到的数量（按类型计数，不按具体的卡）
        for dev_card in self.new_draw_dev_card:
            if playable.get(dev_card, 0) > 0:
                playable[dev_card] -= 1

        # 展开成列表
        return [card for card, count in playable.items() for _ in range(count)]

class PlayerTradeStage(Stage):
    class Substage(Enum):
        ACCEPT = 0
        COUNTER_OFFER = 1
        COUNTER_OFFER2 = 2
        ACCEPT2 = 3
        TRADE_END = 4

    def __init__(self, gameui: ui.GameUi, offer_player_id: int, player_id: int, 
                 trade_out_resources: dict[game.ResourceCard, int], trade_in_resources: dict[game.ResourceCard, int],
                 trade_record: dict[int, tuple[list[game.ResourceCard], list[game.ResourceCard]]], last_stage: Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.offer_player_id = offer_player_id
        self.player_id = player_id
        self.player = self.katan.players[self.player_id]
        self.trade_out_resources = trade_out_resources
        self.trade_in_resources = trade_in_resources
        self.last_stage = last_stage

        # 内部控制数据
        self.substage = self.Substage.ACCEPT

        # counter offer数据
        self.counter_trade_out_resources = None
        self.counter_trade_in_resources = None

        # 所有trade的记录(相对于发起者)
        self.trade_records = trade_record

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.ACCEPT:
            return OptionType.TRADE_OFFER, [self.trade_out_resources, self.trade_in_resources]
        elif self.substage == self.Substage.COUNTER_OFFER:
            return OptionType.RESOURCE_CARD_IN_HAND, self.player.resource_cards
        elif self.substage == self.Substage.COUNTER_OFFER2:
            available_resources = [k for k, v in self.counter_trade_out_resources.items() if v == 0]
            available_resources.insert(0, None)
            return OptionType.RESOURCE, available_resources
        elif self.substage == self.Substage.ACCEPT2:
            return OptionType.NONE, None
        else:
            return OptionType.NONE, None
            
    def choose(self, input: list) -> tuple[bool, list]:
        if self.substage == self.Substage.ACCEPT:
            if len(input) == 0 or input[0] == False:
                self.substage = self.Substage.TRADE_END
                return True, []
            elif input[0] == True:
                if not self._playerResourcesCheck(self.trade_out_resources):
                    return False, None

                self.substage = self.Substage.ACCEPT2
                return True, []
            elif input[0] == self.Substage.COUNTER_OFFER:
                if len(self.player.resource_cards) == 0:
                    return False, None
                
                self.substage = self.Substage.COUNTER_OFFER
                return True, []
            else:
                return False, None
        elif self.substage == self.Substage.COUNTER_OFFER:
            if len(input) == 0:
                self.substage = self.Substage.ACCEPT
                return True, []

            trade_resource_count = {
                game.ResourceCard.WOOD: 0,
                game.ResourceCard.BRICK: 0,
                game.ResourceCard.WOOL: 0,
                game.ResourceCard.WHEAT: 0,
                game.ResourceCard.ORE: 0
            }
            for resource in input:
                trade_resource_count[resource] += 1

            if not self._playerResourcesCheck(trade_resource_count):
                return False, None

            if all(v != 0 for v in trade_resource_count.values()):
                # 全部资源都有的话，拒绝交换资源
                return False, None

            self.counter_trade_out_resources = trade_resource_count
            self.substage = self.Substage.COUNTER_OFFER2
            return True, []
        elif self.substage == self.Substage.COUNTER_OFFER2:
            if len(input) == 0:
                self.substage = self.Substage.ACCEPT
                return True, []

            available_resources = [k for k, v in self.counter_trade_out_resources.items() if v == 0]
            if any(x not in available_resources for x in input):
                # 选择的资源里有不允许交换的资源
                return False, None

            self.counter_trade_in_resources = self._resource_list_to_count(input)
            self.substage = self.Substage.ACCEPT2
            return True, []
        else:
            self.substage = self.Substage.TRADE_END
            return True, []

    def nextStage(self) -> Stage:
        if self.substage == self.Substage.ACCEPT2:
            # trade_in_resource和trade_out_resource调换位置，因为对于交易对象trade_in和trade_out是反过来的
            if self.counter_trade_out_resources == None:
                self.trade_records[self.player_id] = (self.trade_in_resources, self.trade_out_resources)
            else:
                self.trade_records[self.player_id] = (self.counter_trade_in_resources, self.counter_trade_out_resources)
        elif self.substage == self.Substage.TRADE_END:
            # 交易被拒绝，不加入交易记录
            pass
        else:
            return self

        next_player_id = self.player_id + 1
        if next_player_id >= len(self.gameui.katan.players):
            next_player_id = 0

        if next_player_id == self.offer_player_id:
            return PlayerTradeAcceptStage(self.gameui, self.offer_player_id, self.trade_records, self.last_stage)
        else:
            return PlayerTradeStage(self.gameui, self.offer_player_id, next_player_id, self.trade_out_resources, self.trade_in_resources, self.trade_records, self.last_stage)
            
    # 检查玩家是否有足够的资源
    def _playerResourcesCheck(self, resources:dict[game.ResourceCard, int]) -> bool:
            player_resource_count = self._resource_list_to_count(self.player.resource_cards)

            for resource, count in resources.items():
                if player_resource_count[resource] < count:
                    return False

            return True

    def _resource_list_to_count(self, resources: list[game.ResourceCard]) -> dict[game.ResourceCard, int]:
        resource_count = {
            game.ResourceCard.WOOD: 0,
            game.ResourceCard.BRICK: 0,
            game.ResourceCard.WOOL: 0,
            game.ResourceCard.WHEAT: 0,
            game.ResourceCard.ORE: 0
        }
        for resource in resources:
            resource_count[resource] += 1
            
        return resource_count

class PlayerTradeAcceptStage(Stage):
    class Substage(Enum):
        SELECT = 0
        ACCEPT = 1
        END = 2

    def __init__(self, gameui: ui.GameUi, player_id: int, 
                 trade_record:dict[int, tuple[dict[game.ResourceCard, int], dict[game.ResourceCard, int]]],
                 last_stage: Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.player = self.katan.players[self.player_id]
        self.trade_record = trade_record
        self.last_stage = last_stage
        self.substage = self.Substage.SELECT

        self.selected_player_id = None

    def options(self) -> tuple[OptionType, list]:
        if self.substage == self.Substage.SELECT:
            player_ids = list(self.trade_record.keys())
            if len(player_ids) > 0:
                return OptionType.PLAYER, player_ids
            else:
                # 没有更多交易者，交易结束
                self.substage = self.Substage.END
                return self.options()
        elif self.substage == self.Substage.ACCEPT:
            return OptionType.TRADE_OFFER, [self.trade_record[self.selected_player_id][0], self.trade_record[self.selected_player_id][1]]
        else:
            return OptionType.NONE, None
        

    def choose(self, input: list) -> tuple[bool, list]:
        if self.substage == self.Substage.SELECT:
            if len(input) == 0:
                self.substage = self.Substage.END
                return True, []

            player_id = input[0]
            if player_id not in self.trade_record:
                return False, []
            
            self.selected_player_id = player_id
            self.substage = self.Substage.ACCEPT
            return True, []
        elif self.substage == self.Substage.ACCEPT:
            if len(input) == 0:
                self.selected_player_id = None
                self.substage = self.Substage.SELECT
                return True, []

            if input[0] != True:
                # 拒绝交易
                del self.trade_record[self.selected_player_id]
                self.substage = self.Substage.SELECT
                return True, []
            else:
                if not self._playerResourcesCheck(self.trade_record[self.selected_player_id][0]):
                    return False, None

                # 交易成功
                animations = []
                offer_player_x, offer_player_y, _, _ = self.player.pannel_pos.move(100, 75)
                selected_player_x, selected_player_y, _, _ = self.katan.players[self.selected_player_id].pannel_pos.move(100, 75)
                delay_frame = 0
                # 交易玩家交换资源
                for resource, count in self.trade_record[self.selected_player_id][0].items():
                    for _ in range(count):
                        self.katan.giveResource(self.selected_player_id, resource, self.player_id)
                        animations.append(animation.ResourceCardAnimation(resource, (offer_player_x, offer_player_y), (selected_player_x, selected_player_y), self.gameui, delay=delay_frame))
                        delay_frame += 3

                for resource, count in self.trade_record[self.selected_player_id][1].items():
                    for _ in range(count):
                        self.katan.giveResource(self.player_id, resource, self.selected_player_id)
                        animations.append(animation.ResourceCardAnimation(resource, (selected_player_x, selected_player_y), (offer_player_x, offer_player_y), self.gameui, delay=delay_frame))
                        delay_frame += 3

                self.substage = self.Substage.END
                return True, animations
        else:
            return False, None

    def nextStage(self) -> Stage:
        if self.substage != self.Substage.END:
            return self

        return self.last_stage

    # 检查玩家是否有足够的资源
    def _playerResourcesCheck(self, resources:dict[game.ResourceCard, int]) -> bool:
            player_resource_count = self._resource_list_to_count(self.player.resource_cards)

            for resource, count in resources.items():
                if player_resource_count[resource] < count:
                    return False

            return True

    def _resource_list_to_count(self, resources: list[game.ResourceCard]) -> dict[game.ResourceCard, int]:
        resource_count = {
            game.ResourceCard.WOOD: 0,
            game.ResourceCard.BRICK: 0,
            game.ResourceCard.WOOL: 0,
            game.ResourceCard.WHEAT: 0,
            game.ResourceCard.ORE: 0
        }
        for resource in resources:
            resource_count[resource] += 1
            
        return resource_count