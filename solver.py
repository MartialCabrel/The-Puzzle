from collections import deque
import heapq

def bfs(puzzle, start):
    """Breadth-First Search — explores level by level"""
    queue = deque()
    queue.append((start, []))   # (current state, path so far)
    visited = {tuple(start)}
    
    while queue:
        state, path = queue.popleft()
        
        if puzzle.is_goal(state):
            return path  # solution found!
        
        for neighbor in puzzle.get_neighbors(state):
            key = tuple(neighbor)
            if key not in visited:
                visited.add(key)
                queue.append((neighbor, path + [neighbor]))
    
    return None  # no solution

def manhattan_distance(state, size):
    """Heuristic: how far is each tile from where it should be?"""
    distance = 0
    for i, tile in enumerate(state):
        if tile == 0:
            continue
        goal_row, goal_col = divmod(tile - 1, size)
        cur_row, cur_col = divmod(i, size)
        distance += abs(goal_row - cur_row) + abs(goal_col - cur_col)
    return distance

def astar(puzzle, start):
    """A* Search — smarter, uses heuristic to go straight to goal"""
    h = manhattan_distance(start, puzzle.size)
    # heap stores: (f_score, g_score, state, path)
    heap = [(h, 0, start, [])]
    visited = {}
    
    while heap:
        f, g, state, path = heapq.heappop(heap)
        key = tuple(state)
        
        if key in visited:
            continue
        visited[key] = True
        
        if puzzle.is_goal(state):
            return path
        
        for neighbor in puzzle.get_neighbors(state):
            nkey = tuple(neighbor)
            if nkey not in visited:
                ng = g + 1
                nh = manhattan_distance(neighbor, puzzle.size)
                heapq.heappush(heap, (ng + nh, ng, neighbor, path + [neighbor]))
    
    return None