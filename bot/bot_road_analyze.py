from collections import deque

import game
from bot.bot_state import BotState
from bot.bot_analyze import PlanMove, Buildable, calculateScoreWithSlot, roadCompete

# 为最长道路最多新修多少条路，超过这个数就不值得考虑了
MAX_EXTRA_ROADS = 8


# ==========================================
# 路网基础
# ==========================================
def buildRoadAdjacency(katan: game.Katan, player_id: int) -> dict[game.Slot, set[game.Slot]]:
    """把我方所有道路建成邻接表"""
    adjacency = {}
    for road in katan.roads:
        if road.player_id != player_id:
            continue
        adjacency.setdefault(road.slot1, set()).add(road.slot2)
        adjacency.setdefault(road.slot2, set()).add(road.slot1)
    return adjacency


def longestPathInGraph(adjacency: dict[game.Slot, set[game.Slot]],
                       player_id: int) -> tuple[int, list[game.Slot]]:
    """
    枚举所有简单路径，返回最长的一条（长度 = 边数）和它的顶点序列。
    口径和 game.updateLongestRoad 一致：遇到别人的房子就停，那条边仍然算长度。
    """
    best_length = 0
    best_path = []

    def dfs(node: game.Slot, visited: set, path: list):
        nonlocal best_length, best_path

        length = len(path) - 1
        if not best_path or length > best_length:
            best_length = length
            best_path = list(path)

        if node not in adjacency:
            return
        if node.player_id != -1 and node.player_id != player_id:
            return

        for neighbor in adjacency[node]:
            if neighbor in visited:
                continue
            visited.add(neighbor)
            path.append(neighbor)
            dfs(neighbor, visited, path)
            path.pop()
            visited.remove(neighbor)

    for start in adjacency:
        dfs(start, {start}, [start])

    return best_length, best_path


def getLongestRoadLength(katan: game.Katan, player_id: int) -> int:
    """当前最长道路长度，可以用来和 katan.players[id].road_length 对照"""
    adjacency = buildRoadAdjacency(katan, player_id)
    length, _ = longestPathInGraph(adjacency, player_id)
    return length


def getRoadComponents(katan: game.Katan, player_id: int,
                      adjacency: dict[game.Slot, set[game.Slot]]) -> list[set[game.Slot]]:
    """
    按"能不能走过去"切分连通分量。别人的房子不能穿过去，所以它会把路网切成多段。
    """
    components = []
    visited = set()

    for start in adjacency:
        if start in visited:
            continue

        component = set()
        stack = [start]
        visited.add(start)

        while stack:
            current = stack.pop()
            component.add(current)

            if current.player_id != -1 and current.player_id != player_id:
                continue

            for neighbor in adjacency.get(current, ()):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)

        components.append(component)

    return components


# ==========================================
# 建造可行性
# ==========================================
def _isAnchor(katan: game.Katan, player_id: int, slot: game.Slot) -> bool:
    """这个顶点能不能作为修路的起点（我的房子，或我的路端点且顶点空着/是我的）"""
    if slot.player_id == player_id:
        return True
    if slot.player_id != -1:
        return False

    for neighbor in katan.getNeighborSlots(slot):
        road = katan.getRoad(slot, neighbor)
        if road is not None and road.player_id == player_id:
            return True

    return False


def getExtendChains(katan: game.Katan, player_id: int, start: game.Slot,
                    depth: int) -> list[list[tuple[game.Slot, game.Slot]]]:
    """从 start 出发沿可建边向外走 depth 步，枚举所有长度为 depth 的链"""
    if depth <= 0:
        return [[]]

    results = []

    def dfs(node: game.Slot, edges: list, visited: set):
        if len(edges) == depth:
            results.append(list(edges))
            return

        # 别人的房子不能继续往外延伸，但走进它的那条边仍然算长度
        if node.player_id != -1 and node.player_id != player_id:
            return

        # 注意：这里不能用 _isAnchor 判断。
        # node 可能是"计划中要新建道路到达的顶点"，此时它还没有路，但修完就是锚点了。
        for neighbor in katan.getNeighborSlots(node):
            if neighbor in visited:
                continue
            if katan.getRoad(node, neighbor) is not None:
                continue

            edges.append((node, neighbor))
            visited.add(neighbor)
            dfs(neighbor, edges, visited)
            visited.remove(neighbor)
            edges.pop()

    dfs(start, [], {start})
    return results


def getConnectPath(katan: game.Katan, player_id: int,
                   from_slots: set[game.Slot],
                   to_slots: set[game.Slot]) -> list[tuple[game.Slot, game.Slot]] | None:
    """
    找到把两个分量连起来的最短新建路径。
    走自己的路代价 0，修一条新路代价 1，所以用 0-1 BFS。
    返回需要新建的边的有序列表；连不上返回 None。
    """
    if not from_slots or not to_slots:
        return None

    to_slots = set(to_slots)
    infinity = float("inf")

    distance = {slot: 0 for slot in from_slots}
    # slot -> (上一个顶点, 走到它用的新边 或 None)
    previous = {slot: None for slot in from_slots}
    queue = deque(from_slots)

    while queue:
        current = queue.popleft()

        if current in to_slots:
            edges = []
            node = current
            while previous[node] is not None:
                prev_node, edge = previous[node]
                if edge is not None:
                    edges.append(edge)
                node = prev_node
            edges.reverse()
            return edges

        # 别人的房子不能穿过去
        if current.player_id != -1 and current.player_id != player_id:
            continue

        for neighbor in katan.getNeighborSlots(current):
            road = katan.getRoad(current, neighbor)

            if road is not None:
                if road.player_id != player_id:
                    continue
                cost = 0
            else:
                # 自己的锚点，或者"计划中新建道路到达的顶点"（它修完就是锚点）
                if not (_isAnchor(katan, player_id, current) or distance[current] > 0):
                    continue
                cost = 1

            new_distance = distance[current] + cost
            if new_distance < distance.get(neighbor, infinity):
                distance[neighbor] = new_distance
                previous[neighbor] = (current, None if cost == 0 else (current, neighbor))
                if cost == 0:
                    queue.appendleft(neighbor)
                else:
                    queue.append(neighbor)

    return None


# ==========================================
# 评估
# ==========================================
def _chainTouchesNetwork(chain: list[tuple[game.Slot, game.Slot]],
                         network_vertices: set) -> bool:
    """
    延伸链有没有绕回自己已有的路网。
    没绕回时长度一定等于 直径 + 链长；绕回会成环，实际长度要重新算。
    """
    for _, slot2 in chain:
        if slot2 in network_vertices:
            return True
    return False


def _simulateLongestPath(katan: game.Katan, player_id: int,
                         extra_edges: list[tuple[game.Slot, game.Slot]]
                         ) -> tuple[int, list[game.Slot]]:
    """把我方道路和新修的路合并后重新计算最长路径"""
    adjacency = buildRoadAdjacency(katan, player_id)
    for slot1, slot2 in extra_edges:
        adjacency.setdefault(slot1, set()).add(slot2)
        adjacency.setdefault(slot2, set()).add(slot1)
    return longestPathInGraph(adjacency, player_id)


def _settlementSpotScores(state: BotState) -> dict[game.Slot, float]:
    """
    预计算所有可建聚居地点的产能增量。
    只用来在"新路数相同"的方案之间做第二排序键。
    """
    katan = state.katan
    base_score = state.getScore()
    scores = {}

    for row in katan.slots:
        for slot in row:
            if not katan.validForBuildSettlement(slot):
                continue
            scores[slot] = calculateScoreWithSlot(state, slot) - base_score

    return scores


# ==========================================
# 主函数
# ==========================================
def getRoadPlanCompeteRate(states: list[BotState], my_player_id: int,
                           edges: list[tuple[game.Slot, game.Slot]]) -> float:
    """
    这条计划能全部抢到手的概率，口径和 maxWinPotential 里聚居地计划的连乘一致。
    每一条路都用 roadCompete 算，前面已建的路作为 assumed_roads 传进去。
    """
    rate = 1.0
    for index, edge in enumerate(edges):
        rate *= roadCompete(states, my_player_id, edge, assumed_roads=edges[:index])
        if rate <= 0.0:
            return 0.0
    return rate


def getLongestRoadPlan(states: list[BotState], my_player_id: int, length: int,
                       max_extra_roads: int = MAX_EXTRA_ROADS,
                       max_compete_checks: int = 8) -> tuple[PlanMove, float] | None:
    """
    找出让 road_length 达到 length 的方案。
    - 已经达标：返回 (空 road_path 的 PlanMove, 1.0)
    - 达不到：返回 None
    - 候选先按"新路数最少、沿途资源分最高"排序，再对最省的几套算竞争胜率，
      最后按 胜率 / 新路数 挑选（等价于单位回合的期望得分效率），并返回这个胜率，
      调用方可以据此把计划的分数按风险打折。
    """
    state = states[my_player_id]
    katan = state.katan
    player_id = my_player_id

    adjacency = buildRoadAdjacency(katan, player_id)
    if not adjacency:
        return None

    # 1. 每个分量的直径和直径路径
    component_info = []
    for component in getRoadComponents(katan, player_id, adjacency):
        sub_adjacency = {
            vertex: {neighbor for neighbor in adjacency[vertex] if neighbor in component}
            for vertex in component if vertex in adjacency
        }
        road_length, path = longestPathInGraph(sub_adjacency, player_id)
        component_info.append((component, road_length, path))

    component_info.sort(key=lambda info: info[1], reverse=True)

    if component_info[0][1] >= length:
        return PlanMove(Buildable.ROAD, None, []), 1.0

    # 2. 资源分只在需要排序时才预计算
    spot_scores = None

    def scoreEdges(edges: list[tuple[game.Slot, game.Slot]]) -> float:
        nonlocal spot_scores
        if spot_scores is None:
            spot_scores = _settlementSpotScores(state)

        best = 0.0
        for slot1, slot2 in edges:
            for vertex in (slot1, slot2):
                if vertex in spot_scores:
                    best = max(best, spot_scores[vertex])
        return best

    candidates = []   # (要建的边, 达成后的长度, 沿途资源分)

    network_vertices = set()
    for slot1, slot2 in ((road.slot1, road.slot2) for road in katan.roads if road.player_id == player_id):
        network_vertices.add(slot1)
        network_vertices.add(slot2)

    # 方案 A：从各分量直径的两端往外延伸
    for component, road_length, path in component_info:
        need = length - road_length
        if need <= 0 or need > max_extra_roads:
            continue

        for endpoint in {path[0], path[-1]}:
            for chain in getExtendChains(katan, player_id, endpoint, need):
                # 没绕回自己路网时，长度一定是 road_length + need
                if _chainTouchesNetwork(chain, network_vertices):
                    real_length, _ = _simulateLongestPath(katan, player_id, chain)
                else:
                    real_length = road_length + need

                if real_length >= length:
                    candidates.append((chain, real_length, scoreEdges(chain)))

    # 方案 B：先连接两个分量，不够再延伸
    main_component, main_length, main_path = component_info[0]
    for component, road_length, path in component_info[1:]:
        connectors = getConnectPath(katan, player_id, main_component, component)
        if connectors is None:
            continue

        new_length, new_path = _simulateLongestPath(katan, player_id, connectors)

        if new_length >= length:
            candidates.append((connectors, new_length, scoreEdges(connectors)))
            continue

        need = length - new_length
        if need > max_extra_roads:
            continue

        for endpoint in {new_path[0], new_path[-1]}:
            for chain in getExtendChains(katan, player_id, endpoint, need):
                edges = connectors + chain
                candidates.append((edges, length, scoreEdges(edges)))

    if not candidates:
        return None

    # 3. 先按新路数最少、沿途资源分最高排序
    candidates.sort(key=lambda candidate: (len(candidate[0]), -candidate[2]))

    # 4. 只对最省的几套算竞争胜率，避免 roadCompete 调用爆炸
    checked = []
    for edges, _, _ in candidates[:max_compete_checks]:
        rate = getRoadPlanCompeteRate(states, player_id, edges)
        checked.append((edges, rate))

    # 5. 赢面 / 路数 越高越好（等价于单位回合的期望收益），全被抢的计划自然排到最后
    checked.sort(key=lambda item: (-(item[1] / max(len(item[0]), 1)), len(item[0])))
    edges, rate = checked[0]

    plan = PlanMove(Buildable.ROAD, edges[-1][1] if edges else None, edges)
    return plan, rate
