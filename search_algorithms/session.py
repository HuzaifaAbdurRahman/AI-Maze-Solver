"""Runs a search algorithm step by step and stores its results."""

import time
from dataclasses import dataclass

from . import common


def reconstruct_path(parent, goal):
    path = []
    cell = goal

    while cell is not None:
        path.append(cell)
        cell = parent[cell]

    return path[::-1]


@dataclass
class Result:
    algorithm: str
    found: bool
    explored: int
    path_length: int
    path_cost: int
    time_ms: float


class SearchSession:
    def __init__(self, maze, algorithm):
        self.maze = maze
        self.algorithm = algorithm
        self.generator = algorithm.search(maze)

        self.current = None
        self.frontier = []
        self.parent = {}
        self.explored = {}

        self.path = []
        self.path_cost = None

        self.finished = False
        self.found = False
        self.elapsed = 0.0

    def step(self):
        if self.finished:
            return False

        start_time = time.perf_counter()
        step_data = next(self.generator, None)
        self.elapsed += time.perf_counter() - start_time

        if step_data is None:
            self.finished = True
            return False

        self.current = step_data.current
        self.frontier = step_data.frontier
        self.parent = step_data.parent

        self.explored[step_data.current] = len(self.explored)

        if step_data.current == self.maze.goal:
            self.finished = True
            self.found = True

            self.path = reconstruct_path(
                self.parent,
                self.maze.goal
            )

            self.path_cost = sum(
                self.maze.step_cost(cell)
                for cell in self.path[1:]
            )

            return False

        return True

    def run_to_end(self):
        while self.step():
            pass

        return self

    @property
    def result(self):
        path_length = len(self.path) - 1 if self.found else None

        return Result(
            self.algorithm.name,
            self.found,
            len(self.explored),
            path_length,
            self.path_cost,
            self.elapsed * 1000
        )


def run_all(maze, algorithms):
    results = {}

    for algorithm in algorithms:
        session = SearchSession(maze, algorithm)
        session.run_to_end()
        results[algorithm.name] = session.result

    return results
