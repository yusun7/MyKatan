from bot.bot_state import BotState, PlanDevCardAction
from bot.bot_analyze import PlanMove, Buildable, getPlans, getInsufficientRequiredResource, getTurnsToGetResources, getWinRate
import bot.bot_road_analyze as bot_road_analyze
import game
from game_play_stage import MainStage, PlayerTradeStage
import stage

# ==========================================
# 辅助工具
# ==========================================
def fallbackBankTradePlan(states: list[BotState], my_player_id: int) -> bool:
    """
    无法完成整个计划，尝试完成部分计划，每次尝试换出一条路所需的资源。
    """
    state = states[my_player_id]
    plan_move = state.planned_move

    tradable_resources = { res: 0 for res in game.ResourceCard}
    for resource in state.katan.players[my_player_id].resource_cards:
        tradable_resources[resource] += 1        

    if not ((plan_move.target_type == Buildable.ROAD and len(plan_move.road_path) > 1) or
            plan_move.target_type == Buildable.SETTLEMENT and len(plan_move.road_path)) > 0:
        # 计划无法拆分
        return False

    def getTradeOutResources(num_resource_needed: int) -> list[game.ResourceCard]:
        resource_rate_score = [ (res, state.katan.players[my_player_id].trade_rates[res], state.resource_score[res]) for res in game.ResourceCard ]
        resource_rate_score.sort(key=lambda x: x[2], reverse=True)

        trade_out = []
        for resource, rate, score in resource_rate_score:
            if score < 4:
                continue
            worth = min(tradable_resources[resource] // rate, num_resource_needed)
            num_resource_needed -= worth
            trade_out.extend([resource] * worth * rate)
            if num_resource_needed == 0:
                break

        if num_resource_needed == 0:
            return trade_out
        else:
            return None

    if tradable_resources[game.ResourceCard.WOOD] > 0 and tradable_resources[game.ResourceCard.BRICK] > 0:
        # 已经有一条道路的资源，不用交换
        return False
    elif tradable_resources[game.ResourceCard.WOOD] > 0 and tradable_resources[game.ResourceCard.BRICK] == 0:
        tradable_resources[game.ResourceCard.WOOD] -= 1
        trade_out = getTradeOutResources(1)
        if trade_out is not None:
            state.trade_resources = (trade_out, [game.ResourceCard.BRICK])
            return True
    elif tradable_resources[game.ResourceCard.WOOD] == 0 and tradable_resources[game.ResourceCard.BRICK] > 0:
        tradable_resources[game.ResourceCard.BRICK] -= 1
        trade_out = getTradeOutResources(1)
        if trade_out is not None:
            state.trade_resources = (trade_out, [game.ResourceCard.WOOD])
            return True
    else:
        trade_out = getTradeOutResources(2)
        if trade_out is not None:
            state.trade_resources = (trade_out, [game.ResourceCard.WOOD, game.ResourceCard.BRICK])
            return True

    return False

def bankTradePlan(states: list[BotState], my_player_id: int,
                  tradable_resources: dict[game.ResourceCard, int], required_resources: list[game.ResourceCard]) -> bool:
    """
    将交易计划存入trade_resources里，如果有计划返回True。
    这个计划必须满足所有的required_resources
    """
    state = states[my_player_id]
    state.trade_resources = None

    if len(required_resources) == 0:
        return False

    trade_in_num = len(required_resources)

    trade_rate = state.katan.players[my_player_id].trade_rates
    resource_score = [ (res, score) for res, score in state.resource_score.items() ]

    # 优先消耗最容易获得的资源（自己产能高、不稀有的）
    resource_score.sort(key=lambda item: item[1], reverse=True)
    trade_out = []
    remaining = trade_in_num
    for res, _ in resource_score:
        use = min(tradable_resources[res] // trade_rate[res], remaining)
        trade_out.extend([res] * (use * trade_rate[res]))
        remaining -= use
        if remaining == 0:
            break

    # 凑不够
    if remaining > 0:
        return False

    state.trade_resources = (trade_out, list(required_resources))
    return True

def playerTradePlan(states: list[BotState], my_player_id: int,
                    tradable_resources: dict[game.ResourceCard, int], required_resources: list[game.ResourceCard]) -> bool:
    """
    将交易计划存入trade_resources里，如果有计划返回True。
    这个计划必须满足所有的required_resources。
    """
    state = states[my_player_id]
    state.trade_resources = None

    if len(required_resources) == 0:
        return False

    win_rate = getWinRate(state)
    if win_rate >= 7:
        return False

    # 我对每种资源愿意付出的最高比例
    max_ratio = 2 if win_rate < 4 else 3
    my_ratio_limit = {res: min(state.resource_score[res] // 3  + 1, max_ratio) for res in game.ResourceCard}

    trade_in_num = len(required_resources)
    required_count = {res: required_resources.count(res) for res in game.ResourceCard}

    best_trade_out = None
    for player_id in range(len(states)):
        if player_id == my_player_id:
            continue

        # 对手必须能拿出全部 required_resources
        hand = state.katan.players[player_id].resource_cards
        if any(hand.count(res) < required_count[res] for res in game.ResourceCard):
            continue

        # 逐资源算比例，筛掉"这个比例我现在不能给"的资源
        opponent_state = states[player_id]
        pools = []   # (比例, 能换几份, 资源)
        for resource in game.ResourceCard:
            count = tradable_resources.get(resource, 0)
            if count <= 0:
                continue

            ratio = opponent_state.resource_score[resource] // 3 + 1
            if ratio > my_ratio_limit[resource]:
                continue          # 我舍不得按这个比例给

            units = count // ratio
            if units > 0:
                pools.append((ratio, units, resource))     

        # 付出最多牌：优先消耗比例高的资源（自己产能高、不稀有的）
        pools.sort(key=lambda item: item[0], reverse=True)
        trade_out = []
        remaining = trade_in_num
        for ratio, units, resource in pools:
            use = min(units, remaining)
            trade_out.extend([resource] * (use * ratio))
            remaining -= use
            if remaining == 0:
                break

        # 凑不够，看下一个对手
        if remaining > 0:
            continue

        if best_trade_out is None or len(trade_out) > len(best_trade_out):
            best_trade_out = trade_out

    if best_trade_out is None:
        return False

    state.trade_resources = (best_trade_out, list(required_resources))
    return True

def playerCounterTradePlan(states: list[BotState], my_player_id: int, offer_player_id: int,
                           trade_out: dict[game.ResourceCard, int], trade_in: dict[game.ResourceCard, int]) -> bool:
    """
    是否接受或提出counter trade
    如果接受或提出counter trade，返回True，否则返回False。
    """
    opp_win_rate = getWinRate(states[offer_player_id])
    if opp_win_rate >= 7:
        return False

    
    # TODO 我没有对方需要的资源时拒绝。
    # 获取所有计划、资源分list。计算出当前期望分最高的计划。在所有计划中取资源分最多的5个，加当前最好的计划。
    # 每一个计划看对方是否有我需要的资源，和是否能以对方和我都接受的比例兑换（我是优势方所以比例要大于等于1：1），如果没有则这个计划作废，如果有计算并记录期望分。
    # 找出所有期望分最高的计划和counter trade的组合，如果counter trade和对方提出的不一样需要提出counter trade。
    # 如果没有超过现有期望分最高的counter trade，那么拒绝交易

def longestRoadPlan(states: list[BotState], my_player_id: int) -> PlanMove:
    """
    在以下情况下返回最长道路计划
    1. 在修建两条以下路的情况下本回合可以抢到最长道路成就
    2. 在对手下回合可能威胁我的最长道路成就时
    """
    state = states[my_player_id]
    target_length = None
    if state.katan.longest_road_player_id == my_player_id:
        my_road_length = state.katan.players[my_player_id].road_length
        for player_id in range(len(states)):
            if player_id == my_player_id:
                continue
            opp_plan = bot_road_analyze.getLongestRoadPlan(states, player_id, my_road_length + 1)
            if opp_plan:
                plan_move, _ = opp_plan
                insufficient_res = getInsufficientRequiredResource(states[player_id], [Buildable.ROAD] * len(plan_move.road_path))
                rounds_need = getTurnsToGetResources(states[player_id], insufficient_res)
                if 0 <= rounds_need <= 1:
                    target_length = my_road_length + 1
                    break
    else:
        longest_road_length = 0
        for player_id in range(len(states)):
            if player_id == my_player_id:
                continue
            else:
                longest_road_length = max(longest_road_length,
                                          state.katan.players[player_id].road_length)
        target_length = max(5, longest_road_length + 1)

    if target_length is None:
        return None

    longest_road_plan = bot_road_analyze.getLongestRoadPlan(states, my_player_id, target_length)
    if longest_road_plan is not None:
        plan_move, _ = longest_road_plan
        if len(plan_move.road_path) <= 2 and state.katan.players[my_player_id].roads >= len(plan_move.road_path):
            insufficient_res = getInsufficientRequiredResource(state, [Buildable.ROAD] * len(plan_move.road_path))
            rounds_need = getTurnsToGetResources(state, insufficient_res)
            if rounds_need == 0:
                return plan_move

    return None

def resourceOperation(states: list[BotState], my_player_id: int,
                      required_resources: list[game.ResourceCard], available_options: list[MainStage.Substage],
                      usable_dev_card: list[game.DevelopmentCard]) -> MainStage.Substage:
    """
    规划资源，使主计划能当回合完成。
    """
    state = states[my_player_id]
    player = state.katan.players[my_player_id]
    plan_move = state.planned_move

    # 缺木头或砖时, 如果可能先使用Road Building发展卡
    if (MainStage.Substage.USE_DEV_CARD in available_options and 
            game.DevelopmentCard.ROAD_BUILDING in usable_dev_card and 
            len(plan_move.road_path) > 0):
        if game.ResourceCard.WOOD in required_resources or game.ResourceCard.BRICK in required_resources:
            state.planned_action = PlanDevCardAction(game.DevelopmentCard.ROAD_BUILDING)
            state.planned_action.roads = plan_move.road_path
            return MainStage.Substage.USE_DEV_CARD

    tradable_resources = {res: max(0, player.resource_cards.count(res) - plan_move.required_resources[res]) for res in game.ResourceCard}
    win_rate = getWinRate(state)
    if (win_rate < 4 and
            not state.player_trade_complete and 
            playerTradePlan(states, my_player_id, tradable_resources, required_resources)):
        return MainStage.Substage.TRADE_WITH_PLAYER

    if (MainStage.Substage.USE_DEV_CARD in available_options and
            game.DevelopmentCard.INVENTION in usable_dev_card and
            len(required_resources) <= 2):
        state.planned_action = PlanDevCardAction(game.DevelopmentCard.INVENTION)
        state.planned_action.resources = required_resources
        return MainStage.Substage.USE_DEV_CARD

    if (MainStage.Substage.USE_DEV_CARD in available_options and
            game.DevelopmentCard.MONOPOLY in usable_dev_card):
        need_count = {res: required_resources.count(res) for res in game.ResourceCard}
        trade_rate = state.katan.players[my_player_id].trade_rates

        best_resource = None
        best_gain = 0
        for resource in game.ResourceCard:
            # 抢这张牌能拿到几张
            gain = sum(state.katan.players[pid].resource_cards.count(resource)
                    for pid in range(len(states)) if pid != my_player_id)

            new_need = dict(need_count)
            new_tradable = dict(tradable_resources)

            used_for_need = min(new_need[resource], gain)
            new_need[resource] -= used_for_need
            new_tradable[resource] += gain - used_for_need

            num_required = sum(count for _, count in new_need.items())
            for res, count in new_tradable.items():
                num_required -= count // trade_rate[res]
                if num_required <= 0:
                    break

            if num_required > 0:
                continue

            if gain > best_gain:
                best_gain = gain
                best_resource = resource
            elif gain == best_gain and resource in required_resources:
                best_resource = resource

        if best_resource is not None:
            state.planned_action = PlanDevCardAction(game.DevelopmentCard.MONOPOLY)
            state.planned_action.resources = [best_resource]
            return MainStage.Substage.USE_DEV_CARD

    if (MainStage.Substage.USE_DEV_CARD in available_options and
            game.DevelopmentCard.KNIGHT in usable_dev_card and
            len(required_resources) == 1):
        state.planned_action = PlanDevCardAction(game.DevelopmentCard.KNIGHT)
        state.planned_action.resources = required_resources
        return MainStage.Substage.USE_DEV_CARD

    if bankTradePlan(states, my_player_id, tradable_resources, required_resources):
        return MainStage.Substage.TRADE_WITH_BANK

    if (win_rate >= 4 and win_rate < 7 and
            not state.player_trade_complete and 
            playerTradePlan(states, my_player_id, tradable_resources, required_resources)):
        return MainStage.Substage.TRADE_WITH_PLAYER

    return None

def nextMovement(states: list[BotState], my_player_id: int,
                 options: list[MainStage.Substage], main_stage:MainStage) -> MainStage.Substage:
    state = states[my_player_id]
    player = state.katan.players[my_player_id]

    if state.planned_move == None:
        plan_moves = getPlans(states, my_player_id)
        if len(plan_moves) > 0:
            state.planned_move = plan_moves[0][0]
            if len(state.planned_move.road_path) == 0:
                state.backup_planned_move = next((plan for plan, _ in plan_moves if len(plan.road_path) > 0), None)
        else:
            # 完全没有计划时，抽发展卡
            print(f"Warning: player {my_player_id} 没有任何计划")
            state.planned_move = PlanMove(Buildable.DEV_CARD, None)

    builds = [] if state.planned_move.target_type == Buildable.ROAD else [state.planned_move.target_type]
    if state.planned_move.target_type == Buildable.SETTLEMENT or state.planned_move.target_type == Buildable.ROAD:
        builds.extend([Buildable.ROAD] * len(state.planned_move.road_path))
    insufficient_resource_map = getInsufficientRequiredResource(state, builds)
    insufficient_resources = [card for card, count in insufficient_resource_map.items() for _ in range(count)]

    usable_dev_card = list(player.development_cards)
    for dev_card in main_stage.new_draw_dev_card:
        if dev_card in usable_dev_card:
            usable_dev_card.remove(dev_card)

    # 已经有所有资源，直接执行计划
    if len(insufficient_resources) == 0:
        if state.planned_move.target_type == Buildable.SETTLEMENT:
            if len(state.planned_move.road_path) > 0:
                return MainStage.Substage.BUILD_ROAD
            else:
                return MainStage.Substage.BUILD_SETTLEMENT
        elif state.planned_move.target_type == Buildable.CITY:
            return MainStage.Substage.BUILD_CITY
        elif state.planned_move.target_type == Buildable.ROAD:
            return MainStage.Substage.BUILD_ROAD
        elif state.planned_move.target_type == Buildable.DEV_CARD:
            return MainStage.Substage.BUILD_DEV_CARD
        else:
            raise RuntimeError(f"未知Buildable值: {state.planned_move.target_type}")
    else:
        action = resourceOperation(states, my_player_id, insufficient_resources, options, usable_dev_card)
        if action != None:
            return action

        if getWinRate(state) > 4:
            plan_move = longestRoadPlan(states, my_player_id)
            if plan_move is not None:
                # 主计划无法执行的情况下，在中局后尝试获得、保住最长道路成就
                state.backup_planned_move = state.planned_move
                state.planned_move = plan_move

        if fallbackBankTradePlan(states, my_player_id):
            return MainStage.Substage.TRADE_WITH_BANK

        if state.planned_move.target_type in (Buildable.SETTLEMENT, Buildable.ROAD) \
                and len(state.planned_move.road_path) > 0 \
                and MainStage.Substage.BUILD_ROAD in options:
            return MainStage.Substage.BUILD_ROAD

    if (MainStage.Substage.USE_DEV_CARD in options and
            game.DevelopmentCard.KNIGHT in usable_dev_card):
        my_army_size = player.army_size
        max_opp_army_size = 2
        for player_id in range(len(states)):
            if player_id == my_player_id:
                continue
            max_opp_army_size = max(max_opp_army_size, state.katan.players[player_id].army_size)

        if my_army_size == max_opp_army_size:
            state.planned_action = PlanDevCardAction(game.DevelopmentCard.KNIGHT)
            return MainStage.Substage.USE_DEV_CARD

    resource_scores = [ (res, score) for res, score in state.resource_score.items() ]
    total_score = sum(score for _, score in resource_scores)
    if len(player.resource_cards) + total_score / 5 / 2 > 7:
        # 手牌过多
        plan_move = state.planned_move
        if state.planned_move.target_type == Buildable.ROAD and state.backup_planned_move is not None:
            plan_move = state.backup_planned_move
        tradable_resources = {res: max(0, player.resource_cards.count(res) - plan_move.required_resources[res]) for res in game.ResourceCard}

        # 尝试交换发展卡
        if MainStage.Substage.BUILD_DEV_CARD in options and \
                (tradable_resources[game.ResourceCard.WHEAT] > 0 and 
                 tradable_resources[game.ResourceCard.WOOL] > 0 and
                 tradable_resources[game.ResourceCard.ORE] > 0):
            return MainStage.Substage.BUILD_DEV_CARD

        # 尝试使用bank trade交换需要的稀有资源
        resource_scores.sort(key=lambda item: item[1])
        trade_rates = player.trade_rates
        trade_out = []
        trade_in = []
        for resource, count in tradable_resources.items():
            if len(player.resource_cards) + total_score / 5 / 2 - len(trade_out) <= 7:
                # 手牌够少了，不用继续换了
                break

            trade_in_count = count // trade_rates[resource]
            if trade_in_count == 0:
                continue

            # 找trade_in的元素
            remain = trade_in_count
            for res, _ in resource_scores:
                trade_count = min(remain, insufficient_resource_map[res])
                trade_in.extend([res] * trade_count)
                insufficient_resource_map[res] -= trade_count
                remain -= trade_count
                if remain == 0:
                    break

            trade_out.extend([resource] * (trade_in_count - remain) * trade_rates[resource])

        if len(trade_out) > 0:
            state.trade_resources = (trade_out, trade_in)
            return MainStage.Substage.TRADE_WITH_BANK

        if MainStage.Substage.BUILD_ROAD in options and \
                (tradable_resources[game.ResourceCard.WOOD] > 0 and
                tradable_resources[game.ResourceCard.BRICK] > 0) and \
                (state.backup_planned_move is not None and len(state.backup_planned_move.road_path) > 0):
            return MainStage.Substage.BUILD_ROAD
        
    state.cleanUp()
    return MainStage.Substage.END

def buildRoad(states: list[BotState], my_player_id: int, options: list[tuple[game.Slot, game.Slot]], current_stage: MainStage) -> list:
    state = states[my_player_id]
    source = None
    if len(state.planned_move.road_path) > 0:
        source = state.planned_move
    elif len(state.backup_planned_move.road_path) > 0:
        source = state.backup_planned_move
    else:
        raise RuntimeError(f"handleMain: 计划里没有道路却进入道路分支")

    road = source.road_path[0]
    slot1, slot2 = game.Katan.orderSlots(road[0], road[1])
    if (slot1, slot2) not in options:
        raise RuntimeError(f"handleMain: 计划里的道路不在可建造道路里 state={state} options={options}")
    
    success, animations = current_stage.choose([(slot1, slot2)])
    if success:
        trimmed = None
        if source.target_type == Buildable.ROAD and len(source.road_path) > 0:
            if len(source.road_path) > 1:
                trimmed = PlanMove(source.target_type, source.build_location, source.road_path[1:])
            else:
                trimmed = None
        elif source.target_type == Buildable.SETTLEMENT and len(source.road_path) > 0:
            trimmed = PlanMove(source.target_type, source.build_location, source.road_path[1:])
        else:
            raise RuntimeError("handleMain: 未找到需要删除的道路")
        
        if source is state.planned_move:
            state.planned_move = trimmed
        else:
            state.backup_planned_move = trimmed
        
        return animations
    else:
        raise RuntimeError(f"handleMain: ROAD决策失败 road={road}, options={options}")


# ==========================================
# 决策入口
# ==========================================
def handleMain(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.MAIN_STEP:
        next_move = nextMovement(states, my_player_id, options, current_stage)
        success, animations = current_stage.choose([next_move])
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handleMain:MAIN_STEP决策失败 next_move={next_move}, options={options}")
    elif option_type == stage.OptionType.ROAD:
        animations = buildRoad(states, my_player_id, options, current_stage)
        return True, animations
    elif option_type == stage.OptionType.SLOT:
        slot = states[my_player_id].planned_move.build_location
        if slot is not None and slot in options:
            success, animations = current_stage.choose([slot])
            if success:
                states[my_player_id].planned_move = None
                return True, animations

        raise RuntimeError(f"handleMain: SLOT决策失败 slot={slot}, options={options}")
    elif option_type == stage.OptionType.RESOURCE_CARD_IN_HAND:
        trade_out = states[my_player_id].trade_resources[0]
        success, animations = current_stage.choose(trade_out)
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handleMain: RESOURCE_CARD_IN_HAND决策失败 trade_out={trade_out}, options={options}")
    elif option_type == stage.OptionType.RESOURCE:
        trade_in = states[my_player_id].trade_resources[1]
        success, animations = current_stage.choose(trade_in)
        if success:
            if current_stage.substage == MainStage.Substage.TRADE_WITH_PLAYER_2:
                states[my_player_id].player_trade_complete = True
            return True, animations
        else:
            raise RuntimeError(f"handleMain: RESOURCE决策失败 trade_in={trade_in}, options={options}")
    elif option_type == stage.OptionType.DEVELOPMENT_CARD_IN_HAND:
        dev_card = states[my_player_id].planned_action.dev_card
        success, animations = current_stage.choose([dev_card])
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handleMain:DEVELOPMENT_CARD_IN_HAND决策失败 dev_card={dev_card}, options={options}")
    else:
        raise RuntimeError(f"未知handleMain的option_type: {option_type}")

def handlePlayerTrade(states: list[BotState], my_player_id: int, offer_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.TRADE_OFFER:
        accept = False
        if playerCounterTradePlan(states, my_player_id, offer_player_id, options[0], options[1]):
            if states[my_player_id].trade_resources is None:
                accept = True
            else:
                accept = PlayerTradeStage.Substage.COUNTER_OFFER

        success, animations = current_stage.choose([accept])
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handlePlanerTrade:TRADE_OFFER决策失败 accept={accept} options={options}")
    elif option_type == stage.OptionType.RESOURCE_CARD_IN_HAND:
        pass
    elif option_type == stage.OptionType.RESOURCE:
        # TODO 结束时需要清理state
        pass
    else:
        raise RuntimeError(f"未知handlePlayerTrade的option_type: {option_type}")

# TODO 处理两个trade stage

