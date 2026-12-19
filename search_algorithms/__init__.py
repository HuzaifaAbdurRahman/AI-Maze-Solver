"""Algorithm registry: connects each search algorithm to the project."""

from dataclasses import dataclass

from .bfs import bfs
from .dfs import dfs
from .ucs import ucs
from .greedy import greedy
from .astar import astar
from .session import SearchSession, run_all


@dataclass
class Algorithm:
    name: str
    search: object
    structure: str
    info: str


ALGORITHMS = [
    Algorithm(
        "BFS",
        bfs,
        "Queue (FIFO)",
        "Explores level by level. Finds the fewest steps but ignores mud cost."
    ),
    Algorithm(
        "DFS",
        dfs,
        "Stack (LIFO)",
        "Goes deep before backtracking. Does not guarantee the cheapest path."
    ),
    Algorithm(
        "UCS",
        ucs,
        "Priority queue by g(n)",
        "Expands the lowest cost so far. Guarantees the cheapest path."
    ),
    Algorithm(
        "Greedy",
        greedy,
        "Priority queue by h(n)",
        "Uses distance to the goal only. Fast, but not always optimal."
    ),
    Algorithm(
        "A*",
        astar,
        "Priority queue by g(n)+h(n)",
        "Uses cost so far plus estimated distance. Finds a cheapest path."
    )
]
