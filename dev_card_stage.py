from enum import Enum
import animation
import game
import random
import stage
import ui

class MonopolyStage(stage.Stage):
    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: stage.Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.valid = game.DevelopmentCard.MONOPOLY in self.katan.players[self.player_id].development_cards
        self.complete = False

    def options(self) -> tuple[stage.OptionType, list]:
        if not self.valid:
            self.complete = True
            return stage.OptionType.NONE, None

        if self.complete:
            return stage.OptionType.NONE, None

        return stage.OptionType.RESOURCE, [
            1,
            game.ResourceCard.WOOD,
            game.ResourceCard.BRICK,
            game.ResourceCard.WHEAT,
            game.ResourceCard.WOOL,
            game.ResourceCard.ORE]

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        if len(input) == 0 or self.complete or not self.valid:
            return False, None

        animations = []
        target_player = self.katan.players[self.player_id]
        target_resource = input[0]

        target_player.development_cards.remove(game.DevelopmentCard.MONOPOLY)

        delay_frame = 0
        for i, player in enumerate(self.katan.players):
            if i == self.player_id:
                continue

            for i in range(len(player.resource_cards) - 1, -1, -1):
                if player.resource_cards[i] == target_resource:
                    target_player.resource_cards.append(player.resource_cards.pop(i))
                    start_x, start_y, _, _ = player.pannel_pos.move(100, 75)
                    end_x, end_y, _, _ = target_player.pannel_pos.move(100, 75)
                    animations.append(animation.ResourceCardAnimation(target_resource, (start_x, start_y), (end_x, end_y), self.gameui, delay=delay_frame))
                    delay_frame += 3

        self.complete = True
        return True, animations

    def nextStage(self) -> stage.Stage:
        return self.last_stage

class RoadBuildingStage(stage.Stage):
    class Substage(Enum):
        ROAD1 = 0
        ROAD2 = 1
        END = 2

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: stage.Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.valid = game.DevelopmentCard.ROAD_BUILDING in self.katan.players[self.player_id].development_cards
        self.substage = self.Substage.ROAD1

    def options(self) -> tuple[stage.OptionType, list]:
        if not self.valid:
            self.substage = self.Substage.END
            return stage.OptionType.NONE, None

        if self.katan.players[self.player_id].roads == 0:
            self.substage = self.Substage.END
            return stage.OptionType.NONE, None

        if self.substage == self.Substage.END:
            return stage.OptionType.NONE, None

        roads = self.katan.getBuildableRoads(self.player_id)
        if len(roads) == 0:
            self.substage = self.Substage.END
            return stage.OptionType.NONE, None

        return stage.OptionType.ROAD, roads

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        if len(input) == 0 or self.substage == self.Substage.END:
            return False, None

        if self.substage == self.Substage.ROAD1:
            self.katan.players[self.player_id].development_cards.remove(game.DevelopmentCard.ROAD_BUILDING)

        road = self.katan.setRoad(self.player_id, input[0][0], input[0][1], True)
        if road == None:
            return False, None

        animations = [animation.BuildRoadAnimation(self.player_id, road, self.gameui)]
        if self.substage == self.Substage.ROAD1:
            self.substage = self.Substage.ROAD2
        elif self.substage == self.Substage.ROAD2:
            self.substage = self.Substage.END
            changed, new_player, old_player = self.katan.updateLongestRoad()
            if changed:
                animations.append(animation.SpecialCardAnimation(new_player, old_player, False, self.gameui, delay=20))

        return True, animations

    def nextStage(self) -> stage.Stage:
        if self.substage == self.Substage.ROAD2:
            raise RuntimeError("MonopolyStage还没结束时无法进入下个阶段")

        return self.last_stage

class InventionStage(stage.Stage):
    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: stage.Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.valid = game.DevelopmentCard.INVENTION in self.katan.players[self.player_id].development_cards
        self.complete = False

    def options(self) -> tuple[stage.OptionType, list]:
        if not self.valid:
            self.complete = True
            return stage.OptionType.NONE, None

        if self.complete:
            return stage.OptionType.NONE, None
        
        return stage.OptionType.RESOURCE, [
            2,
            game.ResourceCard.WOOD,
            game.ResourceCard.BRICK,
            game.ResourceCard.WHEAT,
            game.ResourceCard.WOOL,
            game.ResourceCard.ORE]

    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        if len(input) != 2 or self.complete or not self.valid:
            return False, None

        target_player = self.katan.players[self.player_id]
        target_player.development_cards.remove(game.DevelopmentCard.INVENTION)

        self.katan.giveResource(self.player_id, input[0])
        self.katan.giveResource(self.player_id, input[1])

        start_x, start_y = self.gameui.resource_card_rect.center
        end_x, end_y, _, _ = self.katan.players[self.player_id].pannel_pos.move(100, 75)
        self.complete = True
        return True, [
            animation.ResourceCardAnimation(input[0], (start_x, start_y), (end_x, end_y), self.gameui),
            animation.ResourceCardAnimation(input[1], (start_x, start_y), (end_x, end_y), self.gameui, delay=3),
        ]

    def nextStage(self) -> stage.Stage:
        return self.last_stage

class KnightStage(stage.Stage):
    class Substage(Enum):
        ROBBER = 1,
        ROB_RESOURCE = 2,
        END = 3

    def __init__(self, gameui: ui.GameUi, player_id: int, last_stage: stage.Stage):
        self.gameui = gameui
        self.katan = gameui.katan
        self.player_id = player_id
        self.last_stage = last_stage
        self.valid = game.DevelopmentCard.KNIGHT in self.katan.players[self.player_id].development_cards
        self.substage = self.Substage.ROBBER

    def options(self) -> tuple[stage.OptionType, list]:
        if not self.valid:
            self.substage = self.Substage.END
            return stage.OptionType.NONE, None

        if self.substage == self.Substage.ROBBER:
            terrians = []
            for rows in self.katan.board:
                for terrian_slot in rows:
                    if not terrian_slot.robber:
                        terrians.append(terrian_slot)
            return stage.OptionType.TERRIAN, terrians
        elif self.substage == self.Substage.ROB_RESOURCE:
            target_player_ids = []
            for slot in self.katan.getTerrianSlotNeighborSlots(self.katan.robber_location):
                if slot.player_id != -1 and slot.player_id != self.player_id and slot.player_id not in target_player_ids:
                    target_player_ids.append(slot.player_id)

            if len(target_player_ids) == 0:
                self.substage = self.Substage.END
                return stage.OptionType.NONE, None
            return stage.OptionType.PLAYER, target_player_ids
        else:
            return stage.OptionType.NONE, None
    
    def choose(self, input: list) -> tuple[bool, list[animation.Animation]]:
        if len(input) == 0:
            return False, None

        if self.substage == self.Substage.ROBBER:
            self.katan.players[self.player_id].development_cards.remove(game.DevelopmentCard.KNIGHT)
            terrian_slot = input[0]
            previous_slot = self.katan.robber_location
            self.katan.setRobber(terrian_slot)
            self.substage = self.Substage.ROB_RESOURCE
            animations = [animation.MoveRobberAnimation(previous_slot, self.gameui)]
            option_type, _ = self.options()
            if option_type == stage.OptionType.NONE:
                # 没有选项骑士卡处理会提前结束
                changed, new_player, old_player = self.katan.armyIncrease(self.player_id)
                if changed:
                    animations.append(animation.SpecialCardAnimation(new_player, old_player, True, self.gameui, delay=50))

            return True, animations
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
                start_x, start_y, _, _ = self.katan.players[target_player_id].pannel_pos.move(100, 75)
                end_x, end_y, _, _ = self.katan.players[self.player_id].pannel_pos.move(100, 75)
                animations = [animation.ResourceCardAnimation(resource, (start_x, start_y), (end_x, end_y), self.gameui)]

                changed, new_player, old_player = self.katan.armyIncrease(self.player_id)
                if changed:
                    animations.append(animation.SpecialCardAnimation(new_player, old_player, True, self.gameui, delay=50))

                self.substage = self.Substage.END
                return True, animations
        else:
            return False, None

    def nextStage(self) -> stage.Stage:
        return self.last_stage