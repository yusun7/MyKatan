import random
from collections import deque
import game
import stage
from bot.bot_state import BotState, number_to_score_map
from bot.bot_analyze import calculateScoreWithSlot, roadCompete, settlementCompete, getBuildableSlotsAtDistance

# ==========================================
# 辅助工具
# ==========================================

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

def chooseInitialRoad(states: list[BotState], my_player_id: int, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]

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

    target_moves = getBuildableSlotsAtDistance(state.katan, state.player_id, distance=2, target_slot=my_slot)
    best_target = None
    max_score = -1

    max_slots = []
    for target_move in target_moves:
        score = calculateScoreWithSlot(state, target_move.build_location)

        road_to_target = target_move.road_path[0] if len(target_move.road_path) > 0 else None
        mid_slot = road_to_target[1] if road_to_target != None else None

        if mid_slot == None or road_to_target == None:
            continue

        if score >= max_score:
            road_compete_coefficient = roadCompete(states, my_player_id, target_move.road_path[1], 0, no_res_build = True)
            settlement_compete_coefficient = settlementCompete(states, my_player_id, target_move, assumed_roads=[target_move.road_path[1]])

            real_score = score * road_compete_coefficient * settlement_compete_coefficient
            if real_score > max_score:
                max_score = real_score
                max_slots = [road_to_target]
            elif real_score == max_score:
                max_slots.append(road_to_target)

    if len(max_slots) > 0:
        best_target = random.choice(max_slots)
        return current_stage.choose([best_target])
    else:
        return current_stage.choose([random.choice(options)])

# ==========================================
# 决策入口
# ==========================================

def handleInitialSettlementRound1(states: list[BotState], my_player_id: int,
                                  option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if option_type == stage.OptionType.SLOT:
        is_last_player = (state.player_id == state.katan.num_player - 1)

        if is_last_player and len(options) > 1:
            max_joint_score = -1
            best_pairs = []
            for i in range(len(options)):
                for j in range(i + 1, len(options)):
                    if options[j] in state.katan.getNeighborSlots(options[i]):
                        continue

                    score = calculateJointScore(state, options[i], options[j])
                    if score > max_joint_score:
                        max_joint_score = score
                        best_pairs = [(options[i], options[j])]
                    elif score == max_joint_score:
                        best_pairs.append((options[i], options[j]))

            chosen_pair = random.choice(best_pairs)
            state.planned_move = chosen_pair[1]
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
        return chooseInitialRoad(states, my_player_id, options, current_stage)
    else:
        raise RuntimeError(f"InitialSelectSettlementRound1Stage里bot未知的option_type {option_type}")

def handleInitialSettlementRound2(states: list[BotState], my_player_id: int,
                                  option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if option_type == stage.OptionType.SLOT:
        if state.planned_move is not None and state.planned_move in options:
            print(f"|||Player {state.player_id} Round 1 Select {state.planned_move}")
            chosen_slot = state.planned_move
            state.planned_move = None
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
        return chooseInitialRoad(states, my_player_id, options, current_stage)
    else:
        raise RuntimeError(f"InitialSelectSettlementRound2Stage里bot未知的option_type {option_type}")