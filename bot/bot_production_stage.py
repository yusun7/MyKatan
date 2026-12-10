from bot.bot_state import BotState, PlanDevCardAction
from bot.bot_analyze import PlanMove, Buildable, getPlans, getInsufficientRequiredResource, calculateScoreWithNewRobber, getWinRate
import game
import random
import stage

# ==========================================
# 辅助工具
# ==========================================
def getResourceScoreInHand(state: BotState, plan_move: PlanMove, resources: list[game.ResourceCard]) -> list[tuple[game.ResourceCard, float]]:
    """
    给每个资源打分，分越低越重要
    """
    score_list = []

    required_resources = plan_move.required_resources.copy()
    resource_counts = {res: 0 for res in game.ResourceCard}

    for resource in resources:
        score = resource_counts[resource] * 5   # 第一张最重要，越多越不重要
        score += state.resource_score[resource] # 获取率越低的资源越重要

        # 计划内的资源更重要
        if required_resources[resource] > 0:
            required_resources[resource] -= 1
        else:
            score += 100

        score_list.append((resource, score))
        resource_counts[resource] += 1

    score_list.sort(key=lambda x: x[1], reverse=True)
    return score_list

def selectDevCardToplay(states: list[BotState], my_player_id: int, dev_card_list: list[game.DevelopmentCard]) -> game.DevelopmentCard:
    my_state = states[my_player_id]
    if game.DevelopmentCard.KNIGHT not in dev_card_list:
        # 掷骰子前只考虑是否打出骑士卡
        return None

    target_players = []
    max_win_rate = 0
    for state in states:
        if state.player_id == my_player_id:
            continue
        player_win_rate = getWinRate(state)
        if player_win_rate > max_win_rate:
            max_win_rate = player_win_rate
            target_players = [state.player_id]
        elif player_win_rate == max_win_rate:
            target_players.append(state.player_id)

    if max_win_rate < 7:
        if my_state.katan.robber_location.terrian == game.Terrian.DESERT:
            return None
        for slot in my_state.katan.getTerrianSlotNeighborSlots(my_state.katan.robber_location):
            if slot.player_id == my_player_id:
                return game.DevelopmentCard.KNIGHT
    else:
        valid_terrian_slots = []
        for rows in my_state.katan.board:
            for terrian_slot in rows:
                if not terrian_slot.robber:
                    valid_terrian_slots.append(terrian_slot)
        if selectNewRobberLocation(states, my_player_id, valid_terrian_slots, optional=True) != None:
            return game.DevelopmentCard.KNIGHT

    return None

def selectNewRobberLocation(states: list[BotState], my_player_id: int, valid_terrian_slots: list[game.TerrianSlot], optional: bool = False) -> game.TerrianSlot:
    terrian_slot_with_score = []
    target_players = []

    max_win_rate = 0
    for state in states:
        if state.player_id == my_player_id:
            continue
        player_win_rate = getWinRate(state)
        if player_win_rate > max_win_rate:
            target_players = [state.player_id]
            max_win_rate = player_win_rate
        elif player_win_rate == max_win_rate:
            target_players.append(state.player_id)

    my_initial_score = states[my_player_id].getScore()
    for terrian_slot in valid_terrian_slots:
        score = 0
        end_score = calculateScoreWithNewRobber(states[my_player_id], terrian_slot)
        if (end_score < my_initial_score):
            if max_win_rate < 7:
                continue
            else:
                score = (end_score - my_initial_score) * 2

        #TODO 优化：在对手接近胜利时针对性压对方所需的plan的资源
        for player_id in target_players:
            initial_score = states[player_id].getScore()
            end_score = calculateScoreWithNewRobber(states[player_id], terrian_slot)
            score += (initial_score - end_score)

        terrian_slot_with_score.append((terrian_slot, score))

    terrian_slot_with_score.sort(key=lambda x: x[1], reverse=True)
    if optional and terrian_slot_with_score[0][1] <= 0:
        return None
    else:
        return terrian_slot_with_score[0][0]

def selectRobPlayer(states: list[BotState], my_player_id: int, valid_rob_players: list[int]) -> int:
    """
    选择从哪个玩家手里抢牌。
    优先抢手上拿着我正在缺的资源的玩家；这样的玩家有多个时选分数最高的。
    如果一个都没有，就直接选分数最高的。
    """
    state = states[my_player_id]

    # 我当前的计划还缺哪些资源
    plan_moves = getPlans(states, my_player_id)
    if len(plan_moves) > 0:
        plan = plan_moves[0][0]
        builds = [] if plan.target_type == Buildable.ROAD else [plan.target_type]
        if plan.target_type == Buildable.SETTLEMENT or plan.target_type == Buildable.ROAD:
            builds.extend([Buildable.ROAD] * len(plan.road_path))
        need = getInsufficientRequiredResource(state, builds)
    else:
        need = {res: 0 for res in game.ResourceCard}

    # 手上拿着我缺的资源的玩家
    players_with_needed = []
    for player_id in valid_rob_players:
        hand = state.katan.players[player_id].resource_cards
        if any(need[resource] > 0 for resource in hand):
            players_with_needed.append(player_id)

    candidates = players_with_needed if len(players_with_needed) > 0 else valid_rob_players
    return max(candidates, key=lambda player_id: getWinRate(states[player_id]))

# ==========================================
# 决策入口
# ==========================================
def handleProduction(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.DICE:
        return current_stage.choose([])
    elif option_type == stage.OptionType.DEVELOPMENT_CARD_IN_HAND:
        # 判断是否需要打出发展卡
        dev_card = selectDevCardToplay(states, my_player_id, options)
        if dev_card == None:
            return current_stage.choose([])
        else:
            states[my_player_id].planned_action = PlanDevCardAction(dev_card)
            return current_stage.choose([dev_card])
    elif option_type == stage.OptionType.TERRIAN:
        # 选择盗贼的新位置
        return current_stage.choose([selectNewRobberLocation(states, my_player_id, options)])
    elif option_type == stage.OptionType.PLAYER:
        # 选择玩家抽取手牌
        return current_stage.choose([selectRobPlayer(states, my_player_id, options)])
    else:
        raise RuntimeError(f"ProductionStage里bot未知的option_type {option_type}")

def handleDiscardResource(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    """根据当前手牌和建造目标选择要丢弃的手牌"""
    if option_type != stage.OptionType.RESOURCE_CARD_IN_HAND:
        raise RuntimeError(f"DiscardResourceStage里bot未知的option_type {option_type}")

    state = states[my_player_id]
    discard_num = current_stage.discard_resource_num
    if discard_num <= 0:
        return current_stage.choose([])

    hand_num = len(options)
    if hand_num < discard_num:
        raise RuntimeError(f"Player {my_player_id} 需要弃 {discard_num} 张牌，但手里只有 {hand_num} 张")

    plan_moves = getPlans(states, my_player_id)
    if len(plan_moves) == 0:
        print(f"Warning: no plan_moves for player {my_player_id}")
        return current_stage.choose(random.sample(options, discard_num))

    hand_with_score = getResourceScoreInHand(state, plan_moves[0][0], options)
    discarded = [ resource for resource, _ in hand_with_score[:discard_num] ]

    return current_stage.choose(discarded)