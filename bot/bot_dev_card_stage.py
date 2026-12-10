from bot.bot_state import BotState
from bot.bot_analyze import getPlans, calculateScoreWithNewRobber, getWinRate
import game
import stage
import random

# ==========================================
# 辅助工具
# ==========================================
def getRoadToBuild(states: list[BotState], my_player_id: int, options: list[tuple[game.Slot, game.Slot]]) -> tuple[game.Slot, game.Slot]:
    plans = getPlans(states, my_player_id)
    for plan, _ in plans:
        if len(plan.road_path) > 0:
            return plan.road_path[0]

    return random.choice(options)

def selectRobberTerrian(states: list[BotState], my_player_id: int, valid_terrian_slots: list[game.TerrianSlot]) -> game.TerrianSlot:
    terrian_slot_with_score:list[tuple[game.TerrianSlot, float]] = []
    win_rate_target_players:list[tuple[int, float]] = []

    for state in states:
        if state.player_id == my_player_id:
            continue
        player_win_rate = getWinRate(state)
        win_rate_target_players.append((state.player_id, player_win_rate))
    win_rate_target_players.sort(key=lambda x: x[1], reverse=True)

    # 计算所有地块的分数，让越接近胜利的玩家越伤的分越高
    my_initial_score = states[my_player_id].getScore()
    for terrian_slot in valid_terrian_slots:
        score = 0
        end_score = calculateScoreWithNewRobber(states[my_player_id], terrian_slot)
        if (end_score < my_initial_score):
            if win_rate_target_players[0][1] < 7:
                continue
            else:
                score = (end_score - my_initial_score) * 2 * win_rate_target_players[0][1]

        for player_id, win_rate in win_rate_target_players:
            initial_score = states[player_id].getScore()
            end_score = calculateScoreWithNewRobber(states[player_id], terrian_slot)
            score += (initial_score - end_score) * win_rate

        terrian_slot_with_score.append((terrian_slot, score))

    terrian_slot_with_score.sort(key=lambda x: x[1], reverse=True)


    resource_target_players:list[int] = []
    if len(states[my_player_id].planned_action.resources) > 0:
        resource_needed = states[my_player_id].planned_action.resources[0]
        for state in states:
            if resource_needed in state.katan.players[state.player_id].resource_cards:
                resource_target_players.append(state.player_id)
        for terrian_slot, score in terrian_slot_with_score:
            slots = states[my_player_id].katan.getTerrianSlotNeighborSlots(terrian_slot)
            for slot in slots:
                if slot.player_id in resource_target_players:
                    return terrian_slot
    else:
        return terrian_slot_with_score[0][0]

    return random.choice(valid_terrian_slots)

def selectRobberPlayer(states: list[BotState], my_player_id: int, valid_players: list[int]) -> int:
    state = states[my_player_id]
    resource_needed = None
    if len(state.planned_action.resources) > 0:
        resource_needed = state.planned_action.resources[0]

    player_data = []
    for player_id in valid_players:
        if resource_needed is None:
            win_rate = getWinRate(states[player_id])
            player_data.append((player_id, win_rate))
        else:
            resource_count = state.katan.players[player_id].resource_cards.count(resource_needed)
            player_data.append((player_id, resource_count))

    player_data.sort(key=lambda x: x[1], reverse=True)
    return player_data[0][0]

# ==========================================
# 决策入口
# ==========================================
def handleMonopoly(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if state.planned_action is None or state.planned_action.dev_card != game.DevelopmentCard.MONOPOLY:
        raise RuntimeError("在未打出Monopoly时进入MonopolyStage")

    resources = state.planned_action.resources
    success, animations = current_stage.choose(resources)
    if success:
        state.planned_move = None
        return True, animations
    else:
        raise RuntimeError(f"handleMonopolyStage: RESOURCE决策失败 resources={resources} options={options}")

def handleRoadBuilding(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if state.planned_action is None or state.planned_action.dev_card != game.DevelopmentCard.ROAD_BUILDING:
        raise RuntimeError("在未打出RoadBuilding时进入RoadBuildingStage")

    road = None
    if state.planned_action.roads is None or len(state.planned_action.roads) == 0:
        slot1, slot2 = getRoadToBuild(states, my_player_id, options)
        road = (slot1, slot2)
    else:
        road = state.planned_action.roads.pop(0)

    success, animations = current_stage.choose([road])
    if success:
        return True, animations
    else:
        raise RuntimeError(f"handleRoadBuilding: ROAD决策失败 road={road} options={options}")

def handleInvention(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if state.planned_action is None or state.planned_action.dev_card != game.DevelopmentCard.INVENTION:
        raise RuntimeError("在未打出Invention时进入InventionStage")

    resources = state.planned_action.resources
    rare_resource = min(state.resource_score, key=state.resource_score.get)
    resources.extend([rare_resource] * (2 - len(resources)))

    success, animations = current_stage.choose(resources)
    if success:
        return True, animations
    else:
        raise RuntimeError(f"handleInvention: RESOURCE决策失败 resources={resources} options={options}")

def handleKnight(states: list[BotState], my_player_id: int, option_type: stage.OptionType, options: list, current_stage: stage.Stage) -> tuple[bool, list]:
    state = states[my_player_id]
    if state.planned_action is None or state.planned_action.dev_card != game.DevelopmentCard.KNIGHT:
        raise RuntimeError("在未打出Knight时进入KnightStage")

    if option_type == stage.OptionType.TERRIAN:
        terrian_slot = selectRobberTerrian(states, my_player_id, options)
        success, animations = current_stage.choose([terrian_slot])
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handleKnight: TERRIAN决策失败 terrian_slot={terrian_slot} options={options}")
    elif option_type == stage.OptionType.PLAYER:
        player_id = selectRobberPlayer(states, my_player_id, options)
        success, animations = current_stage.choose([player_id])
        if success:
            return True, animations
        else:
            raise RuntimeError(f"handleKnight: PLAYER决策失败 player_id={player_id} options={options}")
    else:
        raise RuntimeError(f"未知handleKnight的option_type: {option_type}")