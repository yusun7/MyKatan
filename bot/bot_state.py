from enum import Enum
import game

# 地块数字对应的几率分数，分数越高数字被投到的几率越高
number_to_score_map = {
    2: 1,
    3: 2,
    4: 3,
    5: 4,
    6: 5,
    8: 5,
    9: 4,
    10: 3,
    11: 2,
    12: 1
}

    

class PlanDevCardAction:
    def __init__(self, dev_card: game.DevelopmentCard, roads: list[tuple[game.Slot, game.Slot]] = None, resources: list[game.ResourceCard] = []):
        self.dev_card = dev_card
        self.roads = roads
        self.resources = resources

class PlayerTradeAcceptAction:
    def __init__(self):
        self.decided = False
        self.counter_offers:dict[int, tuple[dict[game.ResourceCard, int], dict[game.ResourceCard, int]]] = {}
        self.accepted_players:list[int] = []
        self.current_player_id = None

class BotState:
    def __init__(self, katan: game.Katan, player_id: int):
        self.katan = katan
        self.player_id = player_id
        self.resource_score:dict[game.ResourceCard, int] = None

        # 回合内缓存
        self.planned_move = None
        self.backup_planned_move = None
        self.planned_action = None
        self.trade_resources = None
        self.player_trade_complete = False
        self.skip_monoply = False

        self.updateCurrentResourceScore()

    def updateCurrentResourceScore(self):
        resource_scores = {
            game.ResourceCard.WOOD: 0,
            game.ResourceCard.BRICK: 0,
            game.ResourceCard.WHEAT: 0,
            game.ResourceCard.WOOL: 0,
            game.ResourceCard.ORE: 0
        }

        for row in self.katan.slots:
            for slot in row:
                if slot.player_id != self.player_id:
                    continue
                terrian_slots = self.katan.getSlotNeighborTerrianSlots(slot)
                for terrian_slot in terrian_slots:
                    if terrian_slot.terrian == game.Terrian.DESERT or terrian_slot.robber:
                        continue
                    score = number_to_score_map[terrian_slot.num]
                    resource_scores[terrian_slot.terrian.resource] += score * slot.vp

        self.resource_score = resource_scores

    # 综合评价当前玩家的资源获得效率和得分效率
    def getScore(self) -> float:
        total_score = 0

        # 计算总资源分和港口分
        trade_rate = self.katan.players[self.player_id].trade_rates
        for resource, score in self.resource_score.items():
            total_score += score
            total_score += score / trade_rate[resource]

        # 可建造道路分
        total_score += min(self.resource_score[game.ResourceCard.WOOD] / 2,
                           self.resource_score[game.ResourceCard.BRICK] / 2)

        # 可建造聚居地分
        total_score += min(self.resource_score[game.ResourceCard.WOOD] / 2,
                           self.resource_score[game.ResourceCard.BRICK] / 2,
                           self.resource_score[game.ResourceCard.WHEAT] / 2,
                           self.resource_score[game.ResourceCard.WOOL] / 2)

        # 可建造城市分
        total_score += min(self.resource_score[game.ResourceCard.WHEAT] / 2,
                           self.resource_score[game.ResourceCard.ORE] / 3)

        # 可建造发展卡分
        total_score += min(self.resource_score[game.ResourceCard.WOOL] / 2,
                           self.resource_score[game.ResourceCard.WHEAT] / 2,
                           self.resource_score[game.ResourceCard.ORE] / 2)

        return total_score

    def cleanUp(self):
        self.planned_action = None
        self.planned_move = None
        self.backup_planned_move = None
        self.player_trade_complete = False
        self.trade_resources = None
        self.skip_monoply = False