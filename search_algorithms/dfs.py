"""Depth-First Search using a stack of complete paths."""

from .common import Step


def dfs(maze):
    start = maze.start
    goal = maze.goal

    stack = [[start]]
    visited = set()
    parent = {start: None}

    while stack:
        path = stack.pop()
        current = path[-1]

        if current in visited:
            continue

        visited.add(current)
        for i in range(1, len(path)):
            parent[path[i]] = path[i - 1]

        yield Step(current, [item[-1] for item in stack], dict(parent))

        if current == goal:
            return

        for neighbor in maze.neighbors(current):
            if neighbor not in visited:
                new_path = list(path)
                new_path.append(neighbor)
                stack.append(new_path)
