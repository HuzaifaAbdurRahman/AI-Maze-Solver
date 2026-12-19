"""Uniform Cost Search using a priority queue and path costs."""

import heapq
from .common import Step, waiting


def ucs(maze):
    start = maze.start
    goal = maze.goal

    priority_queue = [(0, 0, start, [start])]
    best_cost = {start: 0}
    visited = set()
    order = 0
    parent = {start: None}

    while priority_queue:
        cost, _, current, path = heapq.heappop(priority_queue)

        if cost != best_cost.get(current):
            continue
        if current in visited:
            continue

        visited.add(current)
        for i in range(1, len(path)):
            parent[path[i]] = path[i - 1]

        yield Step(current, waiting(priority_queue, visited), dict(parent))

        if current == goal:
            return

        for neighbor in maze.neighbors(current):
            if neighbor in visited:
                continue
            new_cost = cost + maze.step_cost(neighbor)
            if new_cost < best_cost.get(neighbor, float("inf")):
                best_cost[neighbor] = new_cost
                order += 1
                heapq.heappush(priority_queue, (new_cost, order, neighbor, path + [neighbor]))
