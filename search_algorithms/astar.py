"""A* Search using f(n) = g(n) + h(n)."""

import heapq
from .common import Step, manhattan, waiting


def astar(maze):
    start = maze.start
    goal = maze.goal

    priority_queue = [(manhattan(start, goal), 0, start, [start])]
    g_cost = {start: 0}
    parent = {start: None}
    visited = set()
    order = 0

    while priority_queue:
        f_cost, _, current, path = heapq.heappop(priority_queue)

        if f_cost != g_cost[current] + manhattan(current, goal):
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
            new_cost = g_cost[current] + maze.step_cost(neighbor)
            if neighbor not in g_cost or new_cost < g_cost[neighbor]:
                g_cost[neighbor] = new_cost
                parent[neighbor] = current
                order += 1
                f = new_cost + manhattan(neighbor, goal)
                heapq.heappush(
                    priority_queue, (f, order, neighbor, path + [neighbor])
                )
