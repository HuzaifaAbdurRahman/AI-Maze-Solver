"""Shared items used by the search algorithms."""

from dataclasses import dataclass


@dataclass
class Step:
    current: tuple
    frontier: list
    parent: dict


def manhattan(a, b):
    """Grid distance between two cells."""

    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def waiting(heap, seen):
    """Return cells waiting inside a priority queue."""

    return [
        entry[2]
        for entry in heap
        if entry[2] not in seen
    ]
