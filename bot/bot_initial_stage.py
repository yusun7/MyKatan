import random
from collections import deque
import game
import stage
from bot.bot_state import BotState, number_to_score_map

# ==========================================
# 辅助工具
# ==========================================

def getBuildableSlotsAtDistance(katan: game.Katan, player_id: int, distance: int, target_slot: game.Slot = None) -> list[game.Slot]:
    if target_slot is not None:
        start_slots = [target_slot]
    else:
        start_slots = [slot for row in katan.slots for slot in row if slot.player_id == player_id]
            
    if not start_slots: return []

    queue = deque([(slot, 0) for slot in start_slots])
    visited = set(start_slots)
    result = set()

    while queue:
        current, dist = queue.popleft()
        if dist >= distance: continue

        for neighbor in katan.getNeighborSlots(current):
            if neighbor in visited:
                continue
            if neighbor.player_id != -1 and neighbor.player_id != player_id:
                continue
            road = katan.getRoad(current, neighbor)
            if road is not None and road.player_id != player_id:
                continue

            visited.add(neighbor)
            queue.append((neighbor, dist + 1))

            if dist + 1 == distance and katan.validForBuildSettlement(neighbor):
                result.add(neighbor)

    return list(result)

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

    return state.getScore() + port_bonus

def calculateJointScore(state: BotState, slot_a: game.Slot, slot_b: game.Slot) -> float:
    """直接覆盖 state 的 resource_score 来计算（调度器会负责重置）"""
    # 清空当前分数（因为我们要算纯组合收益）
    for res in state.resource_score:
        state.resource_score[res] = 0
        
    all_terrains = state.katan.getSlotNeighborTerrianSlots(slot_a) + \
                   state.katan.getSlotNeighborTerrianSlots(slot_b)
                   
    for terrian_slot in all_terrains:
        if terrian_slot.terrian == game.Terrian.DESERT or terrian_slot.robber:
            continue
        score = number_to_score_map.get(terrian_slot.num, 0)
        state.resource_score[terrian_slot.terrian.resource] += score
        
    return state.getScore()

def hasResourcesForRoad(katan: game.Katan, player_id: int) -> bool:
    """判断玩家当前手牌是否足够建造一条道路（1木 + 1砖）"""
    player = katan.players[player_id]
    num_wood = player.resource_cards.count(game.ResourceCard.WOOD)
    num_brick = player.resource_cards.count(game.ResourceCard.BRICK)
    return num_wood >= 1 and num_brick >= 1

def getPlayerBuildPotential(katan: game.Katan, player_id: int) -> tuple[float, float]:
    """计算玩家的 造路分 和 造房分（基于地块期望产出）"""
    res_score = {
        game.ResourceCard.WOOD: 0, 
        game.ResourceCard.BRICK: 0, 
        game.ResourceCard.WHEAT: 0,
        game.ResourceCard.WOOL: 0,
        game.ResourceCard.ORE: 0
        }
    
    for row in katan.slots:
        for slot in row:
            if slot.player_id != player_id:
                continue

            for t in katan.getSlotNeighborTerrianSlots(slot):
                if t.terrian != game.Terrian.DESERT and not t.robber:
                    res_score[t.terrian.resource] += number_to_score_map.get(t.num, 0) * slot.vp
                    
    road_score = min(res_score[game.ResourceCard.WOOD], res_score[game.ResourceCard.BRICK])
    house_score = min(res_score[game.ResourceCard.WOOD], res_score[game.ResourceCard.BRICK], 
                      res_score[game.ResourceCard.WHEAT], res_score[game.ResourceCard.WOOL])
    return road_score, house_score

def roadCompete(state: BotState, target_slot: game.Slot) -> bool:
    """判断是否应该进行道路竞争。无竞争直接返回True。"""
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
                    return False
            else:
                # 周围有自己的路，放弃竞争
                return False
            
    if opponent_id == None:
        return True  # 无竞争，直接通过

    my_has_res = hasResourcesForRoad(state.katan, state.player_id)
    opp_has_res = hasResourcesForRoad(state.katan, opponent_id)
    
    # 判断谁先动（卡坦岛按玩家ID顺序轮转，ID小的先动）
    is_first_mover = (state.player_id < opponent_id)
    
    my_road_score, _ = getPlayerBuildPotential(state.katan, state.player_id)
    opp_road_score, _ = getPlayerBuildPotential(state.katan, opponent_id)

    # 自己先动且手牌足以造路 -> 竞争
    if is_first_mover and my_has_res:
        return True
    # 双方手牌都不足，但自己道路分更高 -> 竞争
    if not my_has_res and not opp_has_res:
        if my_road_score > opp_road_score:
            return True
        elif my_road_score == opp_road_score:
            return random.choice([True, False])  # 随机选择竞争或放弃
    
    return False

def settlementCompete(state: BotState, target_slot: game.Slot) -> bool:
    """判断是否应该进行选点竞争。无竞争直接返回True。只考虑分数碾压。"""

    # 检查目标点的相邻节点，是否有对手的路（说明对手在向这里靠近）
    opponents = set()
    for neighbor in state.katan.getNeighborSlots(target_slot):
        for neighbor2 in state.katan.getNeighborSlots(neighbor):
            if neighbor2 == target_slot:
                continue

            # 检查直接连在目标点上的路
            road_direct = state.katan.getRoad(target_slot, neighbor)
            if road_direct is not None:
                if road_direct.player_id != state.player_id:
                    opponents.add(road_direct.player_id)
                else:
                    # 自己的路已经连在目标点了，放弃竞争
                    return False

            # 检查延伸到邻居节点的路
            road_extend = state.katan.getRoad(neighbor, neighbor2)
            if road_extend is not None:
                if road_extend.player_id != state.player_id:
                    opponents.add(road_extend.player_id)
                else:
                    # 周围有自己的路，放弃竞争
                    return False
            
    if not opponents:
        return True  # 无竞争，直接通过

    my_road_score, my_house_score = getPlayerBuildPotential(state.katan, state.player_id)

    # 必须碾压所有竞争对手
    for opp_id in opponents:
        opp_road_score, opp_house_score = getPlayerBuildPotential(state.katan, opp_id)
        
        # 规则：造路分和造房分均远超过对方
        if not (my_road_score + my_house_score > (opp_road_score + opp_house_score) * 2):
            return False  # 只要没有碾压其中任何一个对手，就放弃
            
    return True

def chooseInitialRoad(state: BotState, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    # 通过寻找options中所有road的公共端点，来确定刚刚建好的那个slot
    my_slot = None
    if options:
        # 取第一条路的两端作为初始集合
        slot_a, slot_b = options[0]
        common_slots = {slot_a, slot_b}
        
        # 依次与后续道路求交集
        for road in options[1:]:
            common_slots = common_slots.intersection(set(road))
            break
            
        if common_slots:
            my_slot = list(common_slots)[0]

    if my_slot is None:
        print("Warning: bot无法找到道路交点，随机选择道路")
        return current_stage.choose([random.choice(options)])

    target_slots = getBuildableSlotsAtDistance(state.katan, state.player_id, distance=2, target_slot=my_slot)
    best_target = None
    max_score = -1

    max_slots = []
    for target_slot in target_slots:
        score = calculateScoreWithSlot(state, target_slot)

        mid_slot = None
        road_to_target = None
        for road in options:
            slot_a, slot_b = road
            if slot_a == my_slot:
                next_slot = slot_b
            elif slot_b == my_slot:
                next_slot = slot_a
            else:
                continue
            
            # 检查 next_slot 是否是 target_slot 的邻居（说明走这条路能通向目标点）
            if next_slot in state.katan.getNeighborSlots(target_slot):
                mid_slot = next_slot
                road_to_target = road
                break

        if mid_slot == None or road_to_target == None:
            continue

        if score >= max_score:
            if not roadCompete(state, mid_slot):
                continue
            if not settlementCompete(state, target_slot):
                continue

        if score > max_score:
            max_score = score
            max_slots = [road_to_target]
        elif score == max_score:
            max_slots.append(road_to_target)

    if len(max_slots) > 0:
        best_target = random.choice(max_slots)
        return current_stage.choose([best_target])
    else:
        return current_stage.choose([random.choice(options)])

# ==========================================
# 决策入口
# ==========================================

def handleInitialSettlementRound1(state: BotState, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.SLOT:
        is_last_player = (state.player_id == state.katan.num_player - 1)

        if is_last_player and len(options) > 1:
            max_joint_score = -1
            best_pairs = []
            for i in range(len(options)):
                for j in range(i + 1, len(options)):
                    score = calculateJointScore(state, options[i], options[j])
                    if score > max_joint_score:
                        max_joint_score = score
                        best_pairs = [(options[i], options[j])]
                    elif score == max_joint_score:
                        best_pairs.append((options[i], options[j]))

            chosen_pair = random.choice(best_pairs)
            state.planned_slot = chosen_pair[1]
            print(f"|||Player {state.player_id} Round 1 Select {chosen_pair[0]}")
            return current_stage.choose([chosen_pair[0]])
        else:
            max_score = -1
            max_slots = []
            for slot in options:
                score = calculateScoreWithSlot(state, slot)
                if score > max_score:
                    max_score = score
                    max_slots = [slot]
                elif score == max_score:
                    max_slots.append(slot)
            chosen_slot = random.choice(max_slots)
            print(f"|||Player {state.player_id} Round 1 Select {chosen_slot}")
            return current_stage.choose([chosen_slot])

    elif option_type == stage.OptionType.ROAD:
        return chooseInitialRoad(state, options, current_stage)

def handleInitialSettlementRound2(state: BotState, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    if option_type == stage.OptionType.SLOT:
        if state.planned_slot is not None and state.planned_slot in options:
            print(f"|||Player {state.player_id} Round 1 Select {state.planned_slot}")
            chosen_slot = state.planned_slot
            state.planned_slot = None
        else:
            max_score = -1
            max_slots = []
            for slot in options:
                score = calculateScoreWithSlot(state, slot)
                if score > max_score:
                    max_score = score
                    max_slots = [slot]
                elif score == max_score:
                    max_slots.append(slot)
            chosen_slot = random.choice(max_slots)
            print(f"|||Player {state.player_id} Round 1 Select {chosen_slot}")
        return current_stage.choose([chosen_slot])

    elif option_type == stage.OptionType.ROAD:
        return chooseInitialRoad(state, options, current_stage)