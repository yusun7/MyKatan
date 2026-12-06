from bot.bot_state import BotState, number_to_score_map
from collections import deque
from enum import Enum
import game

class Buildable(Enum):
    SETTLEMENT = 0
    CITY = 1
    ROAD = 2
    DEV_CARD = 3

VICTORY_SCORE = 10

# 各种建造需要的资源（和 PlanMove 里的成本保持一致）
BUILD_RESOURCE_COST = {
    Buildable.SETTLEMENT: {
        game.ResourceCard.WOOD: 1,
        game.ResourceCard.BRICK: 1,
        game.ResourceCard.WHEAT: 1,
        game.ResourceCard.WOOL: 1,
    },
    Buildable.CITY: {
        game.ResourceCard.WHEAT: 2,
        game.ResourceCard.ORE: 3,
    },
    Buildable.ROAD: {
        game.ResourceCard.WOOD: 1,
        game.ResourceCard.BRICK: 1,
    },
    Buildable.DEV_CARD: {
        game.ResourceCard.WOOL: 1,
        game.ResourceCard.WHEAT: 1,
        game.ResourceCard.ORE: 1,
    },
}

class PlanMove:
    def __init__(self, target_type: Buildable, slot: game.Slot, road_path: list[tuple[game.Slot, game.Slot]] = []):
        self.target_type = target_type
        self.build_location = slot # 聚居地或城市建造点
        self.road_path = road_path # 聚居地需要道路或道路建造点
        self.required_resources = {res: 0 for res in game.ResourceCard}

        # 聚居地/道路要把 road_path 上的每条路一起算进去
        builds = []
        if self.target_type != Buildable.ROAD:
            builds.append(self.target_type)

        if self.target_type == Buildable.SETTLEMENT or self.target_type == Buildable.ROAD:
            builds.extend([Buildable.ROAD] * len(road_path))

        for build in builds:
            for res, count in BUILD_RESOURCE_COST[build].items():
                self.required_resources[res] += count

    # def __eq__(self, value):
    #     if not isinstance(value, PlanMove):
    #         return False

    #     if self.target_type == Buildable.SETTLEMENT or self.target_type == Buildable.CITY:
    #         return (value != None and
    #             self.target_type == value.target_type and
    #             self.build_location == value.build_location)
    #     elif self.target_type == Buildable.ROAD:
    #         if len(self.road_path) != len(value.road_path):
    #             return False
    #         for i, road_slots in enumerate(self.road_path):
    #             if not ((road_slots[0] == value.road_path[i][0] and road_slots[1] == value.road_path[i][1]) or 
    #                     (road_slots[0] == value.road_path[i][1] and road_slots[1] == value.road_path[i][0])):
    #                 return False
    #         return True
    #     else:
    #         return value.target_type == Buildable.DEV_CARD

# ==========================================
# 辅助工具
# ==========================================
def getWinRate(state: BotState) -> float:
    """
    返回一个反应玩家多接近胜利的分数，>=9的数意味着玩家大概率1轮内可以获得胜利
    这是bot玩家判断一个玩家离胜利有多近的唯一方式
    """
    player = state.katan.players[state.player_id]
    real_score = player.getRealScore()
    if real_score >= 10:
        return 100
    
    remaining_score = 10 - real_score
    win_rate = player.vp + (real_score - player.vp) / remaining_score
    missing_achievements = (0 if player.is_longest_road else 1) \
                         + (0 if player.is_largest_army else 1)
    win_rate += missing_achievements / remaining_score

    return win_rate

def calculateScoreWithSlot(state: BotState, slot: game.Slot) -> float:
    """
    计算如果新建settlement或升级成city后的资源获取分，如果slot已经是自己的城市会返回当前分数
    slot如果在自己的settlement上会再加一份资源作为城市
    直接修改 state 的 resource_score 来计算（调度器会负责重置）
    """
    state.updateCurrentResourceScore()
    if slot.player_id == state.player_id and slot.vp == 2:
        return state.getScore()

    terrian_slots = state.katan.getSlotNeighborTerrianSlots(slot)
    for terrian_slot in terrian_slots:
        if terrian_slot.terrian == game.Terrian.DESERT or terrian_slot.robber:
            continue
        score = number_to_score_map.get(terrian_slot.num, 0)
        state.resource_score[terrian_slot.terrian.resource] += score

    port_to_resource = {
        game.Port.WOOD: game.ResourceCard.WOOD,
        game.Port.BRICK: game.ResourceCard.BRICK,
        game.Port.WOOL: game.ResourceCard.WOOL,
        game.Port.WHEAT: game.ResourceCard.WHEAT,
        game.Port.ORE: game.ResourceCard.ORE,
    }

    port_bonus = 0
    if slot.port == game.Port.GENERAL:
        # 通用港口：将原本换率为 4 的资源，按 3 的换率进行额外加分
        for res, score in state.resource_score.items():
            if state.katan.players[state.player_id].trade_rates[res] == 4:
                port_bonus -= score / 4
                port_bonus += score / 3
    elif slot.port in port_to_resource:
        # 专属港口：对应资源的换率变为 2
        target_res = port_to_resource[slot.port]
        port_bonus -= state.resource_score[target_res] / state.katan.players[state.player_id].trade_rates[target_res]
        port_bonus += state.resource_score[target_res] / 2

    final_score = state.getScore()
    state.updateCurrentResourceScore()
    return final_score + port_bonus

def calculateScoreWithNewRobber(state: BotState, new_robber_location: game.TerrianSlot):
    """
        计算如果移动盗贼后的资源获取分
        直接修改 state 的 resource_score 来计算（调度器会负责重置）
    """
    state.updateCurrentResourceScore()
    current_robber_location = state.katan.robber_location
    if current_robber_location.terrian != game.Terrian.DESERT:
        score = number_to_score_map.get(current_robber_location.num, 0)
        for slot in state.katan.getTerrianSlotNeighborSlots(current_robber_location):
            if slot.player_id != state.player_id:
                continue
            state.resource_score[current_robber_location.terrian.resource] += score * slot.vp

    if new_robber_location.terrian != game.Terrian.DESERT:
        score = number_to_score_map.get(new_robber_location.num, 0)
        for slot in state.katan.getTerrianSlotNeighborSlots(new_robber_location):
            if slot.player_id != state.player_id:
                continue
            state.resource_score[new_robber_location.terrian.resource] -= score * slot.vp

    final_score = state.getScore()
    state.updateCurrentResourceScore()
    return final_score

def getInsufficientRequiredResource(state: BotState, builds: list[Buildable]) -> dict[game.ResourceCard, int]:
    """
    计算建造指定Buildables除了手牌还需要什么resources
    返回五种资源各自还差多少，手牌够的返回0
    """
    player = state.katan.players[state.player_id]

    # 先把所有建造的资源成本加起来
    required = {res: 0 for res in game.ResourceCard}
    for build in builds:
        cost = BUILD_RESOURCE_COST.get(build)
        if cost is None:
            raise RuntimeError(f"未知的建造类型 {build}")

        for res, count in cost.items():
            required[res] += count

    # 再减去手牌，不足的部分才是需要的
    for res in game.ResourceCard:
        required[res] = max(0, required[res] - player.resource_cards.count(res))

    return required

def getTurnsToGetResources(state: BotState, resources: dict[game.ResourceCard, int]) -> int:
    """
    计算获取所需资源最少需要多少个整轮。（每个玩家各完成一个回合为一个整轮）
    按每5个资源分每整轮等于1资源作为获取期望计算。
    富余的资源会按各自的bank_trade换率换成还缺的资源。
    所以返回的是把富余产出全部利用上之后，仍然需要的最少整轮数。如果整轮数大于30会返回-1
    注意：这里只算 resources 本身，不扣手牌，需要净需求请调用方先减去手牌。
    注意：这个计算方式只是一个评价框架，并不保证一定会在多少个整轮内获得指定资源
    """
    MAX_TURNS_TO_GET_RESOURCES = 30  # 超过这个整轮数就认为不值得等
    state.updateCurrentResourceScore()

    trade_rates = state.katan.players[state.player_id].trade_rates
    need = {res: resources.get(res, 0) for res in game.ResourceCard}

    if all(count <= 0 for count in need.values()):
        return 0

    # 每种资源每整轮的期望获取量
    rate = {res: state.resource_score[res] / 5 for res in game.ResourceCard}

    # 可行性随回合数单调递增，从小到大找第一个够用的整轮数
    for turns in range(1, MAX_TURNS_TO_GET_RESOURCES):
        surplus_value = 0.0   # 富余产出能换到多少"任意资源"
        deficit = 0.0         # 还差多少资源

        for res in game.ResourceCard:
            produced = rate[res] * turns
            if produced > need[res]:
                surplus_value += (produced - need[res]) / trade_rates[res]
            else:
                deficit += need[res] - produced

        if surplus_value >= deficit:
            return turns

    # 产能过低
    return -1

def getBuildableSlotsAtDistance(katan: game.Katan, player_id: int, distance: int, target_slot: game.Slot = None) -> list[PlanMove]:
    """
    找出自己路网 distance 条路以内、所有可以建聚居地的节点。
    distance 指的是"还要新修几条路"，0 表示现在就能建。
    target_slot 不为 None 时只从这一个点出发搜索。
    """
    if target_slot is not None:
        start_slots = [target_slot]
    else:
        # 起点是自己的整个路网：有房子的节点 + 每条自己路的两个端点
        anchors = set()
        for row in katan.slots:
            for slot in row:
                if slot.player_id == player_id:
                    anchors.add(slot)
        for road in katan.roads:
            if road.player_id == player_id:
                if road.slot1.player_id == -1 or road.slot1.player_id == player_id:
                    anchors.add(road.slot1)
                if road.slot2.player_id == -1 or road.slot2.player_id == player_id:
                    anchors.add(road.slot2)
        start_slots = sorted(anchors, key = lambda slot: slot.position)

    if not start_slots:
        return []

    start_plans = [PlanMove(Buildable.SETTLEMENT, slot, []) for slot in start_slots]

    # 起点本身就在路网上，需要新修 0 条路，能建的话也要算进去
    result = [plan for plan in start_plans if katan.validForBuildSettlement(plan.build_location)]

    queue = deque([(plan, 0) for plan in start_plans])
    visited = {plan.build_location for plan in start_plans}

    while queue:
        current, dist = queue.popleft()
        if dist >= distance:
            continue

        for neighbor in katan.getNeighborSlots(current.build_location):
            if neighbor in visited:
                continue
            if neighbor.player_id != -1 and neighbor.player_id != player_id:
                continue
            road = katan.getRoad(current.build_location, neighbor)
            if road is not None and road.player_id != player_id:
                continue

            road_path = current.road_path + [(current.build_location, neighbor)]
            next_plan = PlanMove(Buildable.SETTLEMENT, neighbor, road_path)

            visited.add(neighbor)
            queue.append((next_plan, dist + 1))

            # distance 以内所有合法的点都要，不再只取恰好等于 distance 的
            if katan.validForBuildSettlement(neighbor):
                result.append(next_plan)

    return result

def getRoadDistanceToSlot(katan: game.Katan, player_id: int, slot: game.Slot,
                          blocked_roads: list[tuple[game.Slot, game.Slot]] = []) -> int:
    """从 slot 出发往外找，最近的我方路网点（自己的房子或自己路的端点）还要新建几条路才能连上。
    slot 本身已经在路网上时返回 0，到不了返回 -1。
    blocked_roads 是已经被别人占住的边，这个玩家不能从这里通过。
    """
    # 被别的玩家占着的点连不过去
    if slot.player_id != -1 and slot.player_id != player_id:
        return -1

    anchors = set()
    for row in katan.slots:
        for own_slot in row:
            if own_slot.player_id == player_id:
                anchors.add(own_slot)
    for road in katan.roads:
        if road.player_id == player_id:
            anchors.add(road.slot1)
            anchors.add(road.slot2)

    if slot in anchors:
        return 0

    queue = deque([(slot, 0)])
    visited = {slot}

    while queue:
        current, dist = queue.popleft()

        for neighbor in katan.getNeighborSlots(current):
            if neighbor in visited:
                continue
            if neighbor.player_id != -1 and neighbor.player_id != player_id:
                continue
            road = katan.getRoad(current, neighbor)
            if road is not None and road.player_id != player_id:
                continue

            # 如果这条路是假设被堵住的，则跳过
            is_blocked = False
            for a, b in blocked_roads:
                if (a == current and b == neighbor) or (a == neighbor and b == current):
                    is_blocked = True
                    break
            if is_blocked:
                continue

            # 碰到自己的路网点就算到了
            if neighbor in anchors:
                return dist + 1

            visited.add(neighbor)
            queue.append((neighbor, dist + 1))

    return -1

def roadCompete(states: list[BotState], my_player_id: int, road: tuple[game.Slot, game.Slot],
                action_player_id: int = None,
                no_res_build: bool = False, assumed_roads: list[tuple[game.Slot, game.Slot]] = []) -> float:
    """
    判断是否应该进行道路竞争。按竞争成功可能性返回0到1之间的值。
    0代表0%成功，1代表100%成功    
    road 是被竞争的这条路的两个端点；assumed_roads 是假设已经被自己占领的道路，
    对手无法从这些路继续延申。
    """
    state = states[my_player_id]
    if action_player_id == None:
        action_player_id = state.player_id

    slot1, slot2 = road

    # 这条路已经被占了
    existing = state.katan.getRoad(slot1, slot2)
    if existing is not None:
        return  0.0

    num_player = state.katan.num_player

    # 计算自己和最具竞争力的对手的达到目标的期望回合数
    my_rounds = None
    opp_rounds = None
    opponent_ids = []
    for player_id in range(num_player):
        # assumed_roads是当前回合玩家竞争这几条路会胜利，其他玩家需要绕路
        blocked_roads = assumed_roads if player_id != my_player_id else []
        distances = [getRoadDistanceToSlot(state.katan, player_id, s, blocked_roads) for s in (slot1, slot2)]
        valid = [d for d in distances if d >= 0]
        if len(valid) == 0:
            continue

        distance = min(valid)
        need = None
        if player_id == my_player_id:
            current_state = state
            need = getInsufficientRequiredResource(current_state, [Buildable.ROAD] * (distance + (0 if no_res_build else 1)))
        else:
            current_state = states[player_id]
            need = getInsufficientRequiredResource(current_state,
                                                   [Buildable.ROAD] * (distance + 1))
        rounds = getTurnsToGetResources(current_state, need)

        if player_id == my_player_id:
            if rounds < 0:
                return 0.0 # 自己需要的回合数过长，放弃竞争。
            else:
                my_rounds = rounds
        else:
            if rounds < 0:
                continue
            if opp_rounds is None or rounds < opp_rounds:
                opp_rounds = rounds
                opponent_ids = [player_id]
            elif rounds == opp_rounds:
                opponent_ids.append(player_id)

    if opp_rounds is None:
        return 1.0  # 没有竞争

    # 判断自己和所有最有竞争力的玩家谁先动：从当前行动玩家开始按座位顺序轮转，先轮到自己就算自己先动
    my_turn_distance = (my_player_id - action_player_id) % num_player
    opp_turn_distance = 0
    is_first_mover = True
    for opponent_id in opponent_ids:
        turn_distance = (opponent_id - action_player_id) % num_player
        is_first_mover = is_first_mover and (my_turn_distance < turn_distance)
        if not is_first_mover and turn_distance > opp_turn_distance:
            opp_turn_distance = turn_distance

    if is_first_mover:
        if my_rounds == 0:
            return 1.0      # 当前有足够资源且先动
        elif opp_rounds == 0:
            return 0.0      # 对手有足够资源，自己这回合没有

    else: # 对手先动的情况只用考虑开局（开局选聚居地和路时，Player 0视为当前回合玩家，因为回合还没开始）
        if opp_rounds == 0:
            return 0.0      # 对手当前有足够资源且先动
        elif my_rounds == 0:
            return 1.0 - opp_turn_distance / num_player / opp_rounds # 有足够资源，但是对手先动,对手有小概率获得足够资源

    return 0.5 + (opp_rounds - my_rounds) / max(my_rounds, opp_rounds) * 0.5

def settlementCompete(states: list[BotState], my_player_id: int, plan: PlanMove,
                      assumed_roads: list[tuple[game.Slot, game.Slot]] = [],
                      competitor_plans: dict[int, list[PlanMove]] = None) -> float:
    """
    评估修建 plan 这个点的竞争成功率。
    assumed_roads 是假设已经被自己占领的道路，对手无法从这些路继续延申。
    """
    state = states[my_player_id]

    # 我需要一个聚居地 + 路径上的每条路的资源
    my_need = getInsufficientRequiredResource(
        state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * len(plan.road_path))
    my_rounds = getTurnsToGetResources(state, my_need)

    if my_rounds < 0:
        return 0.0

    # 找出所有能阻止计划的对手里，最快的那一个
    conflict_slots = [plan.build_location] + state.katan.getNeighborSlots(plan.build_location)
    opp_rounds = None
    for opponent_id in range(state.katan.num_player):
        if opponent_id == my_player_id:
            continue

        if competitor_plans != None:
            opp_destinations = [ opp_plan.build_location for opp_plan in competitor_plans.get(opponent_id, []) if opp_plan.target_type == Buildable.SETTLEMENT and opp_plan.build_location in conflict_slots]
        else:
            opp_destinations = [ plan.build_location ]

        opp_state = states[opponent_id]
        for opp_dest in opp_destinations:
            road_num = getRoadDistanceToSlot(state.katan, opponent_id, opp_dest, assumed_roads)
            if road_num < 0:
                continue

            opp_need = getInsufficientRequiredResource(
                opp_state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * road_num)
            rounds = getTurnsToGetResources(opp_state, opp_need)

            if rounds < 0:
                continue
            if opp_rounds is None or rounds < opp_rounds:
                opp_rounds = rounds

    if opp_rounds is None:
        return 1.0  # 没人能到这个点，等于没有竞争

    if my_rounds == 0:
        return 1.0 # 自己资源可以当回合建造

    if opp_rounds == 0:
        return 0.0  # 自己无法当回合建造，对手可以当回合建造

    # 需要的整轮数越少越有利，按相对差距折算到 0~1
    return 0.5 + (opp_rounds - my_rounds) / max(my_rounds, opp_rounds) * 0.5

def victoryPointsCompeteWeight(state: BotState, opponent_id: int) -> float:
    """
    阻断对手拿胜利点的意愿，返回 0~1。
    分差越小权重越高，分差越大权重越小
    """
    opponent_vp = state.katan.players[opponent_id].vp
    my_vp = state.katan.players[state.player_id].vp
    diff_vp = abs(my_vp - opponent_vp)

    return 1 - diff_vp / max(opponent_vp, my_vp)

def victoryPointsCompete(state: BotState, my_plan: PlanMove, competitor_plans: dict[int, list[PlanMove]]) -> float:
    """
    让对方靠建造聚居地获得胜利点的回合变长带来的优势
    """
    #TODO 完成这个函数，对方越接近胜利这个函数返回的数越大，结果需要乘以victoryPointsCompeteWeight。返回的值>1
    return 1.0


def resourceCompeteWeight(state: BotState, opp_state: BotState) -> float:
    """
    阻断对手获取资源的意愿，返回 0~1。
    资源分差越小权重越高，资源分差越大权重越小
    """
    opponent_score = opp_state.getScore()
    my_score = state.getScore()
    diff_score = abs(my_score - opponent_score)

    return 1 - diff_score / max(opponent_score, my_score)

def resourceCompete(state: BotState, my_plan: PlanMove, competitor_plans: dict[int, list[PlanMove]]) -> float:
    """
    让对方靠建造聚居地增加资源获得率的回合变长带来的优势
    """
    #TODO 完成这个函数，对比对手的所有计划，阻断分值最高且回合数最短的计划返回的值最大，否则越小。结果需要乘以resourceCompeteWeight。返回的值>1
    return 1.0

# ==========================================
# 分析场景
# ==========================================
def maxPotential(states: list[BotState], my_player_id: int) -> list[tuple[PlanMove, float]]:
    """
    返回所有的聚居地和城市建造计划，按建造计划的分数排名。越好的计划越靠前。
    适用于开局，自己胜利分小于4时（不算最长道路和最大军队的成就）
    """
    plan_moves = []
    state = states[my_player_id]
    player = state.katan.players[my_player_id]
    current_score = state.getScore()

    if player.settlements > 0:
        settlement_plans = getBuildableSlotsAtDistance(state.katan, my_player_id, 3)
        for settlement_plan in settlement_plans:
            # 计算这个计划的资源获取率分数
            delta_score = calculateScoreWithSlot(state, settlement_plan.build_location) - current_score
            for i, road in enumerate(settlement_plan.road_path):
                delta_score *= roadCompete(states, my_player_id, road, assumed_roads=settlement_plan.road_path[:i])
            delta_score *= settlementCompete(states, my_player_id, settlement_plan, settlement_plan.road_path)

            # 计算预计多少回合内实现这个计划
            need = getInsufficientRequiredResource(
                state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * len(settlement_plan.road_path))
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((settlement_plan, delta_score / max(turns, 0.5)))

    if player.cities > 0:
        for slot in state.katan.getSettlements(my_player_id):
            city_plan = PlanMove(Buildable.CITY, slot, [])
            delta_score = calculateScoreWithSlot(state, slot) - current_score

            need = getInsufficientRequiredResource(state, [Buildable.CITY])
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((city_plan, delta_score / max(turns, 0.5)))

    # 按分数从大到小排序
    plan_moves.sort(key=lambda x: x[1], reverse=True)

    return plan_moves

def maxRacePotential(states: list[BotState], my_player_id: int) -> list[tuple[PlanMove, float]]:
    """
    返回所有的聚居地和城市建造计划，按建造计划的分数排名。越好的计划越靠前。
    适用于中局，自己胜利分大于等于4但小于7时。（不算最长道路和最大军队的成就）
    竞争权重根据自己和领先玩家的vp差距动态调整（差距越大竞争权重越低）
    """
    state = states[my_player_id]
    plan_moves = []
    player = state.katan.players[my_player_id]
    current_score = state.getScore()

    competitor_plans = {}
    for player_id in range(len(states)):
        if player_id == my_player_id:
            continue

        win_rate = getWinRate(states[player_id])
        if win_rate < 7:
            opp_plans = maxPotential(states, player_id)
            competitor_plans[player_id] = [ opp_plan[0] for opp_plan in opp_plans if opp_plan[0].target_type == Buildable.SETTLEMENT ][:5]
        else:
            opp_plans = maxWinPotential(states, player_id)
            competitor_plans[player_id] = [ opp_plan[0] for opp_plan in opp_plans if
                                        opp_plan[0].target_type == Buildable.SETTLEMENT or opp_plan[0].target_type == Buildable.ROAD ][:5]

    if player.settlements > 0:
        settlement_plans = getBuildableSlotsAtDistance(state.katan, my_player_id, 3)
        for settlement_plan in settlement_plans:
            # 计算这个计划的资源获取率分数
            delta_score = calculateScoreWithSlot(state, settlement_plan.build_location) - current_score
            for i, road in enumerate(settlement_plan.road_path):
                delta_score *= roadCompete(states, my_player_id, road, assumed_roads=settlement_plan.road_path[:i])
            delta_score *= settlementCompete(states, my_player_id, settlement_plan, settlement_plan.road_path, competitor_plans)
            delta_score *= victoryPointsCompete(state, settlement_plan, competitor_plans)
            delta_score *= resourceCompete(state, settlement_plan, competitor_plans)

            # 计算预计多少回合内实现这个计划
            need = getInsufficientRequiredResource(
                state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * len(settlement_plan.road_path))
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((settlement_plan, delta_score / max(turns, 0.5)))

    if player.cities > 0:
        for slot in state.katan.getSettlements(my_player_id):
            city_plan = PlanMove(Buildable.CITY, slot, [])
            delta_score = calculateScoreWithSlot(state, slot) - current_score

            need = getInsufficientRequiredResource(state, [Buildable.CITY])
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((city_plan, delta_score / max(turns, 0.5)))

    # 按分数从大到小排序
    plan_moves.sort(key=lambda x: x[1], reverse=True)

    return plan_moves

def maxWinPotential(states: list[BotState], my_player_id: int) -> list[tuple[PlanMove, float]]:
    """
    返回所有的聚居地，城市，道路，发展卡建造计划。
    适用于大后期，自己分数大于等于7时（不算最长道路和最大军队的成就）
    """
    state = states[my_player_id]
    plan_moves = []
    player = state.katan.players[my_player_id]

    if player.settlements > 0:
        settlement_plans = getBuildableSlotsAtDistance(state.katan, my_player_id, 3)
        for settlement_plan in settlement_plans:
            vp_score = 1
            for i, road in enumerate(settlement_plan.road_path):
                vp_score *= roadCompete(states, my_player_id, road, assumed_roads=settlement_plan.road_path[:i])
            vp_score *= settlementCompete(states, my_player_id, settlement_plan, settlement_plan.road_path)

            # 计算预计多少回合内实现这个计划
            need = getInsufficientRequiredResource(
                state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * len(settlement_plan.road_path))
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((settlement_plan, vp_score / max(turns, 0.5)))

    if player.cities > 0:
        for slot in state.katan.getSettlements(my_player_id):
            city_plan = PlanMove(Buildable.CITY, slot, [])
            vp_score = 1

            need = getInsufficientRequiredResource(state, [Buildable.CITY])
            turns = getTurnsToGetResources(state, need)
            if turns >= 0:
                plan_moves.append((city_plan, vp_score / max(turns, 0.5)))

    if len(state.katan.development_cards) > 0:
        dev_card_plan = PlanMove(Buildable.DEV_CARD, None)
        vp_score = 0.5
        if not player.is_largest_army:
            # 当自己没有最大军队成就时dev_card价值上升
            vp_score = 0.75
        need = getInsufficientRequiredResource(state, [Buildable.DEV_CARD])
        turns = getTurnsToGetResources(state, need)
        if turns >= 0:
            plan_moves.append((dev_card_plan, vp_score / max(turns, 0.5)))

    # 抢最长道路成就
    if state.katan.longest_road_player_id != my_player_id:
        # 延迟导入：bot_road_analyze 依赖本模块的 PlanMove / roadCompete
        from bot.bot_road_analyze import getLongestRoadPlan

        longest_road_length = 0
        for player_id in range(len(states)):
            if player_id == my_player_id:
                continue
            longest_road_length = max(longest_road_length, state.katan.players[player_id].road_length)

        target_length = max(5, longest_road_length + 1)
        longest_road_plan = getLongestRoadPlan(states, my_player_id, target_length)
        if longest_road_plan is not None:
            plan, rate = longest_road_plan
            need = getInsufficientRequiredResource(state, [Buildable.ROAD] * len(plan.road_path))
            turns = getTurnsToGetResources(state, need)
            if len(plan.road_path) > 0 and turns >= 0:
                # 2 VP × 抢到的概率 / 回合
                plan_moves.append((plan, 2 * rate / max(turns, 0.5)))

    # 按分数从大到小排序
    plan_moves.sort(key=lambda x: x[1], reverse=True)
    
    return plan_moves

def getPlans(states: list[BotState], my_player_id: int) -> list[tuple[PlanMove, float]]:
    state = states[my_player_id]
    win_rate = getWinRate(state)

    if win_rate < 4:
        return maxPotential(states, my_player_id)
    elif win_rate < 7:
        return maxRacePotential(states, my_player_id)
    else:
        return maxWinPotential(states, my_player_id)