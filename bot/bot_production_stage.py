import game
import stage
from bot.bot_state import BotState, number_to_score_map
from bot.bot_analyze import BUILD_RESOURCE_COST

# ==========================================
# 辅助工具
# ==========================================

# 建造目标：(目标名, 需要的资源, 战略优先级)
# 离建成"还差几张牌"相同时，优先级越高的目标越优先当作当前计划
BUILD_TARGETS = [
    ("SETTLEMENT", {game.ResourceCard.WOOD: 1,
                    game.ResourceCard.BRICK: 1,
                    game.ResourceCard.WHEAT: 1,
                    game.ResourceCard.WOOL: 1}, 4),
    ("CITY", {game.ResourceCard.WHEAT: 2,
              game.ResourceCard.ORE: 3}, 3),
    ("DEV_CARD", {game.ResourceCard.WOOL: 1,
                  game.ResourceCard.WHEAT: 1,
                  game.ResourceCard.ORE: 1}, 2),
    ("ROAD", {game.ResourceCard.WOOD: 1,
              game.ResourceCard.BRICK: 1}, 1),
]

# 丢弃层级。三个层级之间不会重叠，所以同一层级内可以单纯按资源分排序
TIER_IRRELEVANT = 0.0   # 和当前建造目标无关的资源，最先丢
TIER_SURPLUS = 1.0      # 目标需要的种类，但手里多出来的
TIER_REQUIRED = 2.0     # 目标正好还要用的，尽量留到最后

def _canBuildTarget(state: BotState, name: str) -> bool:
    """这个建造目标是否还符合建造条件（只看规则和场地，不看手牌）"""
    katan = state.katan
    player = katan.players[state.player_id]

    if name == "SETTLEMENT":
        if player.settlements == 0:
            return False
        # 至少要有自己道路连着的、周围没有房子的空地
        for road in katan.roads:
            if road.player_id != state.player_id:
                continue
            for slot in (road.slot1, road.slot2):
                if slot.player_id == -1 and not katan.hasNeighborBuilding(slot):
                    return True
        return False
    elif name == "CITY":
        return player.cities > 0 and len(katan.getSettlements(state.player_id)) > 0
    elif name == "DEV_CARD":
        return len(katan.development_cards) > 0
    elif name == "ROAD":
        return player.roads > 0

    return False

def _chooseBuildTarget(state: BotState, hand: dict[game.ResourceCard, int]) -> tuple[str | None, dict[game.ResourceCard, int] | None]:
    """挑出手牌离建成最近的一个目标，返回(目标名, 需要的资源)，没有可建目标时返回(None, None)"""
    best_key = None
    best_name = None
    best_cost = None

    for name, cost, priority in BUILD_TARGETS:
        if not _canBuildTarget(state, name):
            continue

        # 还差几张牌才能建成
        missing = sum(max(0, cost[resource] - hand[resource]) for resource in cost)
        key = (missing, -priority)
        if best_key is None or key < best_key:
            best_key = key
            best_name = name
            best_cost = cost

    return best_name, best_cost

def _rankDiscardCards(state: BotState, cost: dict[game.ResourceCard, int] | None) -> list[game.ResourceCard]:
    """把手牌按"越该先丢越靠前"排序，展开成逐张的资源列表"""
    player = state.katan.players[state.player_id]
    resource_score = state.resource_score or {}
    ranked = []

    for index, resource in enumerate(game.ResourceCard):
        copies = player.resource_cards.count(resource)
        if copies == 0:
            continue

        need = min(cost.get(resource, 0), copies) if cost is not None else 0
        # 资源分越高说明以后越容易再拿到，越该先丢，所以拿倒数当"保留价值"
        keep = 1.0 / (resource_score.get(resource, 0) + 1.0)

        for i in range(copies):
            if cost is None or cost.get(resource, 0) == 0:
                tier = TIER_IRRELEVANT
            elif i < need:
                tier = TIER_REQUIRED
            else:
                tier = TIER_SURPLUS
            # 同一层级里：资源分高的先丢；分数一样时从张数多的那种先丢，尽量少打断手牌结构
            ranked.append((tier + keep, -copies, index, resource))

    ranked.sort(key = lambda entry: entry[:3])
    return [resource for _, _, _, resource in ranked]

# ==========================================
# 决策入口
# ==========================================
def handleProduction(state: BotState, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.DICE:
        return current_stage.choose([])
    elif option_type == stage.OptionType.DEVELOPMENT_CARD_IN_HAND:
        # TODO 判断是否需要打出发展卡
        return current_stage.choose([])
    elif option_type == stage.OptionType.TERRIAN:
        # 选择盗贼的新位置
        return current_stage.choose([]) # TODO 完成这个判断
    elif option_type == stage.OptionType.PLAYER:
        # 选择玩家抽取手牌
        return current_stage.choose([]) # TODO 完成这个判断
    else:
        raise RuntimeError(f"ProductionStage里bot未知的option_type {option_type}")

def handleDiscardResource(state: BotState, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    """根据当前手牌和建造目标选择要丢弃的手牌"""
    if option_type != stage.OptionType.RESOURCE_CARD_IN_HAND:
        raise RuntimeError(f"DiscardResourceStage里bot未知的option_type {option_type}")

    player = state.katan.players[state.player_id]
    discard_num = current_stage.discard_resource_num
    if discard_num <= 0:
        return current_stage.choose([])

    hand = {resource: player.resource_cards.count(resource) for resource in game.ResourceCard}
    hand_num = sum(hand.values())
    if hand_num < discard_num:
        raise RuntimeError(f"Player {state.player_id} 需要弃 {discard_num} 张牌，但手里只有 {hand_num} 张")

    # 1. 先找出手牌最接近建成的目标，目标之外的资源（"不相干的资源"）最先丢
    # 2. 目标相关但多出来的牌，按资源分从高到低丢
    # 3. 目标正好还要用的牌留到最后，其中资源分越低越舍不得丢
    target_name, target_cost = _chooseBuildTarget(state, hand)
    ranked = _rankDiscardCards(state, target_cost)
    chosen = ranked[:discard_num]

    print(f"|||Player {state.player_id} discard {[resource.name for resource in chosen]} for target {target_name}")
    return current_stage.choose(chosen)