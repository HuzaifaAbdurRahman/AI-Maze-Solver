"""Maze world: random mazes, terrain costs, and the university floor plan."""

import random

DIRECTIONS = ((0, -1), (1, 0), (0, 1), (-1, 0))


class Maze:
    def __init__(self, walls, cost, start, goal):
        self.walls = walls
        self.cost = cost
        self.start = start
        self.goal = goal

    @property
    def width(self):
        return len(self.walls[0])

    @property
    def height(self):
        return len(self.walls)

    @property
    def open_count(self):
        return sum(not wall for row in self.walls for wall in row)

    def in_bounds(self, cell):
        return 0 <= cell[0] < self.width and 0 <= cell[1] < self.height

    def is_wall(self, cell):
        return self.walls[cell[1]][cell[0]]

    def step_cost(self, cell):
        return self.cost[cell[1]][cell[0]]

    def neighbors(self, cell):
        x, y = cell
        result = []

        for dx, dy in DIRECTIONS:
            next_cell = (x + dx, y + dy)
            if self.in_bounds(next_cell) and not self.is_wall(next_cell):
                result.append(next_cell)

        return result

    def is_editable(self, cell):
        x, y = cell
        return (
            cell not in (self.start, self.goal)
            and 0 < x < self.width - 1
            and 0 < y < self.height - 1
        )

    def set_wall(self, cell, wall):
        if self.is_editable(cell):
            self.walls[cell[1]][cell[0]] = wall
            self.cost[cell[1]][cell[0]] = 1

    def set_cost(self, cell, cost):
        if self.is_editable(cell) and not self.is_wall(cell):
            self.cost[cell[1]][cell[0]] = cost

    @classmethod
    def random(cls, cols=31, rows=23, seed=None, loops=50,
               mud_chance=0.15, mud_cost=5):
        rng = random.Random(seed)
        cols += 1 - cols % 2
        rows += 1 - rows % 2

        walls = [[True] * cols for _ in range(rows)]
        walls[1][1] = False
        stack = [(1, 1)]

        while stack:
            x, y = stack[-1]
            options = [
                (x + dx, y + dy, dx, dy)
                for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2))
                if 0 < x + dx < cols - 1
                and 0 < y + dy < rows - 1
                and walls[y + dy][x + dx]
            ]

            if options:
                nx, ny, dx, dy = rng.choice(options)
                walls[y + dy // 2][x + dx // 2] = False
                walls[ny][nx] = False
                stack.append((nx, ny))
            else:
                stack.pop()

        for _ in range(loops):
            walls[rng.randint(1, rows - 2)][rng.randint(1, cols - 2)] = False

        start = (1, 1)
        goal = (cols - 2, rows - 2)
        cost = [[1] * cols for _ in range(rows)]

        for y in range(rows):
            for x in range(cols):
                if not walls[y][x] and (x, y) not in (start, goal):
                    if rng.random() < mud_chance:
                        cost[y][x] = mud_cost

        return cls(walls, cost, start, goal)


def _blank(cols=31, rows=23):
    walls = [
        [x in (0, cols - 1) or y in (0, rows - 1) for x in range(cols)]
        for y in range(rows)
    ]
    return walls, [[1] * cols for _ in range(rows)], (1, 1), (cols - 2, rows - 2)


def open_field():
    walls, cost, start, goal = _blank()
    for y in range(1, 16):
        walls[y][8] = True
        walls[y][24] = True
    for y in range(7, 22):
        walls[y][16] = True
    for y in range(3, 10):
        for x in range(10, 15):
            cost[y][x] = 6
    return Maze(walls, cost, start, goal)


def mud_river():
    walls, cost, start, goal = _blank()
    for y in range(1, 22):
        for x in range(14, 17):
            cost[y][x] = 9
    for y in (3, 4):
        for x in range(14, 17):
            cost[y][x] = 1
    blocked_cells = (
        (6, 8), (7, 8), (6, 9), (22, 14), (23, 14),
        (22, 15), (10, 17), (11, 17), (25, 6), (25, 7)
    )
    for x, y in blocked_cells:
        walls[y][x] = True
    return Maze(walls, cost, start, goal)


# University fire-evacuation floor plan, converted to the maze grid.
FLOOR_CELL = 24
FLOOR_WIDTH = 880 // FLOOR_CELL
FLOOR_HEIGHT = 1190 // FLOOR_CELL


def _inside(px, py, x1, y1, x2, y2):
    return x1 <= px <= x2 and y1 <= py <= y2


def _floor_is_open(px, py):
    if (((px - 365) / 200) ** 2 + ((py - 225) / 185) ** 2 <= 1
            or _inside(px, py, 170, 225, 560, 400)):
        open_space = True
    elif (_inside(px, py, 195, 400, 505, 730)
          or _inside(px, py, 35, 440, 200, 820)
          or _inside(px, py, 505, 460, 805, 810)):
        open_space = True
    elif ((py >= 1000 and ((px - 390) / 190) ** 2 + ((py - 1000) / 180) ** 2 <= 1)
          or _inside(px, py, 200, 730, 300, 1000)
          or _inside(px, py, 470, 730, 580, 1000)):
        open_space = True
    elif (px - 680) ** 2 + (py - 940) ** 2 <= 110 ** 2:
        open_space = True
    else:
        return False

    barriers = (
        (285, 255, 450, 520), (30, 445, 190, 555),
        (45, 705, 190, 815), (545, 460, 800, 585),
        (560, 705, 805, 810), (295, 720, 475, 1035)
    )

    for barrier in barriers:
        if _inside(px, py, *barrier):
            return False

    return open_space


def _nearest_open_cell(open_cells, px, py):
    return min(
        open_cells,
        key=lambda cell: (cell[0] * FLOOR_CELL - px) ** 2
                          + (cell[1] * FLOOR_CELL - py) ** 2
    )


FLOOR_EXITS = {
    "West stairs": (110, 405),
    "East stairs": (630, 395),
    "South stairs": (300, 1150),
    "South-E stairs": (520, 1060),
    "Spiral stairs": (680, 940)
}


def university_floor_plan(exit_name="West stairs"):
    open_cells = {
        (x, y)
        for y in range(FLOOR_HEIGHT)
        for x in range(FLOOR_WIDTH)
        if _floor_is_open((x + 0.5) * FLOOR_CELL, (y + 0.5) * FLOOR_CELL)
    }

    walls = [
        [(x, y) not in open_cells for x in range(FLOOR_WIDTH)]
        for y in range(FLOOR_HEIGHT)
    ]
    cost = [[1] * FLOOR_WIDTH for _ in range(FLOOR_HEIGHT)]

    # Central lobby is the starting point; choose one staircase as the goal.
    start = _nearest_open_cell(open_cells, 365, 565)
    goal = _nearest_open_cell(open_cells, *FLOOR_EXITS[exit_name])

    return Maze(walls, cost, start, goal)


PRESETS = {
    "University - West Exit": lambda: university_floor_plan("West stairs"),
    "University - East Exit": lambda: university_floor_plan("East stairs"),
    "University - South Exit": lambda: university_floor_plan("South stairs"),
    "University - South-East Exit": lambda: university_floor_plan("South-E stairs"),
    "University - Spiral Exit": lambda: university_floor_plan("Spiral stairs"),
    "Mud River": mud_river,
    "Open Field": open_field
}
