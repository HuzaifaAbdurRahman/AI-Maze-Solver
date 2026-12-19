"""Compatibility file used by main.py.

The actual algorithms are stored separately in the search_algorithms folder.
"""

from search_algorithms import ALGORITHMS, SearchSession, run_all

__all__ = ["ALGORITHMS", "SearchSession", "run_all"]


if __name__ == "__main__":
    from maze import PRESETS, Maze

    mazes = [
        (f"Random maze (seed {seed})", Maze.random(seed=seed))
        for seed in range(3)
    ]

    mazes += [
        (name, make())
        for name, make in PRESETS.items()
    ]

    for label, maze in mazes:
        results = run_all(maze, ALGORITHMS)

        print("\n" + label)
        print(f"{'Algorithm':10}{'Explored':>10}{'Steps':>8}{'Cost':>8}{'Time':>10}")

        for result in results.values():
            print(
                f"{result.algorithm:10}"
                f"{result.explored:10}"
                f"{str(result.path_length):>8}"
                f"{str(result.path_cost):>8}"
                f"{result.time_ms:10.2f}"
            )

        cheapest = min(
            result.path_cost
            for result in results.values()
            if result.found
        )

        fewest_steps = min(
            result.path_length
            for result in results.values()
            if result.found
        )

        assert results["UCS"].path_cost == cheapest
        assert results["A*"].path_cost == cheapest
        assert results["BFS"].path_length == fewest_steps

    print("\nAll checks passed.")
