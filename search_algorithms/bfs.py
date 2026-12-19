"""Breadth-First Search using a queue of complete paths."""

from collections import deque
from .common import Step


def bfs(maze):
    start = maze.start
    goal = maze.goal

    queue = deque([[start]])
    visited = set()
    parent = {start: None}

    while queue:
        path = queue.popleft()
        current = path[-1]

        # Keep the parent links in the format used by the GUI.
        for i in range(1, len(path)):
            parent.setdefault(path[i], path[i - 1])

        yield Step(current, [item[-1] for item in queue], dict(parent))

        if current == goal:
            return

        if current not in visited:
            visited.add(current)
            for neighbor in maze.neighbors(current):
                if neighbor not in visited:
                    new_path = list(path)
                    new_path.append(neighbor)
                    queue.append(new_path)
