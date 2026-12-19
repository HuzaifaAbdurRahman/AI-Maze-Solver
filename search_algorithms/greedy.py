"""Greedy Best-First Search using Manhattan heuristic values."""

import heapq
from .common import Step, manhattan, waiting


def greedy(maze):
    start = maze.start
    goal = maze.goal

    open_list = [(manhattan(start, goal), 0, start, [start])]
    visited = set()
    parent = {start: None}
    order = 0

    while open_list:
        _, _, current, path = heapq.heappop(open_list)

        if current in visited:
            continue

        visited.add(current)
        for i in range(1, len(path)):
            parent[path[i]] = path[i - 1]

        yield Step(current, waiting(open_list, visited), dict(parent))

        if current == goal:
            return

        for neighbor in maze.neighbors(current):
            if neighbor not in visited:
                order += 1
                heapq.heappush(
                    open_list,
                    (manhattan(neighbor, goal), order, neighbor, path + [neighbor])
                )
