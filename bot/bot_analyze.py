from bot.bot_state import BotState, number_to_score_map
from collections import deque
from enum import Enum
import game

class Buildable(Enum):
    SETTLEMENT = 0
    CITY = 1
    ROAD = 2
    DEV_CARD = 3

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

    def __eq__(self, value):
        if not isinstance(value, PlanMove):
            return False

        if self.target_type == Buildable.SETTLEMENT or self.target_type == Buildable.CITY:
            return (value != None and
                self.target_type == value.target_type and
                self.build_location == value.build_location)
        elif self.target_type == Buildable.ROAD:
            if len(self.road_path) != len(value.road_path):
                return False
            for i, road_slots in enumerate(self.road_path):
                if not ((road_slots[0] == value.road_path[i][0] and road_slots[1] == value.road_path[i][1]) or 
                        (road_slots[0] == value.road_path[i][1] and road_slots[1] == value.road_path[i][0])):
                    return False
            return True
        else:
            return value.target_type == Buildable.DEV_CARD

# ==========================================
# 辅助工具
# ==========================================
def calculateScoreWithSlot(state: BotState, slot: game.Slot) -> float:
    """直接修改 state 的 resource_score 来计算（调度器会负责重置）"""
    state.updateCurrentResourceScore()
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

    # 假设有 turns 个整轮，把富余资源全部换成还缺的资源之后是否够用
    def canFinish(turns: int) -> bool:
        surplus_value = 0.0   # 富余产出能换到多少"任意资源"
        deficit = 0.0         # 还差多少资源

        for res in game.ResourceCard:
            produced = rate[res] * turns
            if produced > need[res]:
                surplus_value += (produced - need[res]) / trade_rates[res]
            else:
                deficit += need[res] - produced

        return surplus_value >= deficit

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
    """找出自己路网 distance 条路以内、所有可以建聚居地的节点。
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
                anchors.add(road.slot1)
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

def getRoadDistanceToSlot(katan: game.Katan, player_id: int, slot: game.Slot) -> int:
    """从 slot 出发往外找，最近的我方路网点（自己的房子或自己路的端点）还要新建几条路才能连上。
    slot 本身已经在路网上时返回 0，到不了返回 -1。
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

            # 碰到自己的路网点就算到了
            if neighbor in anchors:
                return dist + 1

            visited.add(neighbor)
            queue.append((neighbor, dist + 1))

    return -1

def roadCompete(state: BotState, target_slot: game.Slot, action_player_id: int = None, no_res_build: bool = False) -> float:
    """
    判断是否应该进行道路竞争。按竞争成功可能性返回0到1之间的值。
    0代表0%成功，1代表100%成功    
    """
    if action_player_id == None:
        action_player_id = state.player_id

    # 寻找周围是否有其它路
    opponent_id = None
    for neighbor in state.katan.getNeighborSlots(target_slot):
        road = state.katan.getRoad(target_slot, neighbor)
        if road is not None:
            if road.player_id != state.player_id:
                if opponent_id == None:
                    opponent_id = road.player_id
                else:
                    # 已经有两条以上的路，无法继续延申
                    return 0.0
            else:
                # 周围有自己的路，放弃竞争
                return 0.0
            
    if opponent_id == None:
        return 1.0  # 无竞争，直接通过

    num_player = state.katan.num_player

    need = getInsufficientRequiredResource(state, [Buildable.ROAD] * (1 if no_res_build else 2))
    my_rounds = getTurnsToGetResources(state, need)

    # 资源获取回合数过长的一方无法竞争；己方等不起时，放弃任何竞争。
    if my_rounds < 0:
        return 0.0

    opp_state = BotState(state.katan, opponent_id)
    need = getInsufficientRequiredResource(opp_state, [Buildable.ROAD])
    opp_rounds = getTurnsToGetResources(opp_state, need)

    if opp_rounds < 0:
        return 1.0

    # 判断谁先动：从当前行动玩家开始按座位顺序轮转，先轮到自己就算自己先动
    my_turn_distance = (state.player_id - action_player_id) % num_player
    opp_turn_distance = (opponent_id - action_player_id) % num_player
    is_first_mover = (my_turn_distance < opp_turn_distance)

    if is_first_mover:
        if my_rounds == 0:
            return 1.0      # 当前有足够资源且先动
        elif opp_rounds == 0:
            return 0.0      # 对手有足够资源，自己这回合没有

    else: # 对手先动只用考虑开局情况（开局选聚居地和路时，Player 0视为当前回合玩家，因为回合还没开始）
        if opp_rounds == 0:
            return 0.0      # 对手当前有足够资源且先动
        elif my_rounds == 0:
            return 1.0 - opp_turn_distance / num_player / opp_rounds # 有足够资源，但是对手先动,对手有小概率获得足够资源

    return 0.5 + (opp_rounds - my_rounds) / max(my_rounds, opp_rounds) * 0.5

def settlementCompete(state: BotState, plan: PlanMove) -> float:
    """
    评估修建 plan 这个点的竞争成功率，返回 0~1。
    """
    target_slot = plan.build_location

    # 我需要：一个聚居地 + 路径上的每条路
    my_need = getInsufficientRequiredResource(
        state, [Buildable.SETTLEMENT] + [Buildable.ROAD] * len(plan.road_path))
    my_rounds = getTurnsToGetResources(state, my_need)

    if my_rounds < 0:
        return 0.0

    # 找出所有能到这个点的对手里，最快的那一个
    opp_rounds = None
    for opponent_id in range(state.katan.num_player):
        if opponent_id == state.player_id:
            continue

        road_num = getRoadDistanceToSlot(state.katan, opponent_id, target_slot)
        if road_num < 0:
            continue

        opp_state = BotState(state.katan, opponent_id)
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

# ==========================================
# 分析场景
# ==========================================
def maxPotential(state: BotState) -> PlanMove:
    settlement_plans = getBuildableSlotsAtDistance(state.katan, state.player_id, 3)
    pass
    # 需要检查在自己settlement或city周围2-3格的地方所有可以建房子的地方，记录每一个地方建成后的state的score和建成的地方种类（使用PlanMove class记录）
    # 然后检查所有自己可以升级成city的settlement，在升级后的state的score和建成的地方种类（使用PlanMove class记录）
    # 
    # 然后计算每个资源每回合的基础获取期望，按每5个资源分对应资源可以在下回合获取的期望计算（已存在手卡的资源用不算）。
    # 然后计算bank trade的资源获取效率，每个资源的bank trade效率为（对应资源的回合获取期望 / trade rate）
    # 然后分别计算达到以上建造计划所需要的资源。
    # 比如建造一个距离两格的settlement需要两条道路，一个settlement，是3木3砖1羊1草，手里有2砖一草，那么需要计算回合来获得的资源是3木1砖1草。
    # 然后根据需要的资源和获取期望和bank trade获取效率，算出建成目标需要的回合数。
    # 再计算每个建造计划的分数，分数为（目标达成后的score - 现有score）/ 预期回合数。
    # 最后选出建造计划分数最高的那个PlanMove

