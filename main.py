"""
MAZE SOLVER & SEARCH ALGORITHM VISUALIZER  (Intro to AI)

    pip install pygame
    python main.py            (python main.py --seed 7  for the same random maze every time)

3 files:   maze.py = the world   |   algorithms.py = the AI   |   main.py = the visuals (this file)

Keys:  1-5 pick algorithm   SPACE run/pause   S step   +/- speed   N new maze
       L preset maze   A compare all   C clear   left-drag walls   right-drag mud   ESC quit
"""
import argparse
import math
import sys
import textwrap

import pygame

from algorithms import ALGORITHMS, SearchSession, run_all
from maze import PRESETS, Maze

# ------------------------------------------------------------------ settings
CELL, PANEL_W, PAD, MIN_HEIGHT, FPS = 16, 330, 16, 644, 60
SPEEDS = [1, 2, 4, 8, 16, 32, 64]   # search steps per frame
FADE_FRAMES = 22                    # how long a newly explored cell takes to cool down
MUD_PAINT_COST = 5

BG, PANEL_BG, WALL, FLOOR = (14, 16, 26), (21, 24, 38), (46, 52, 78), (27, 31, 47)
FRONTIER, WHITE, FLASH = (255, 205, 70), (255, 255, 255), (150, 235, 255)
PATH_FILL, PATH_LINE, PATH_GLOW = (34, 150, 92), (150, 255, 200), (60, 255, 150)
START_C, GOAL_C = (60, 255, 120), (255, 80, 90)
TEXT, DIM, BAD = (228, 232, 247), (122, 130, 160), (255, 95, 105)
BTN, BTN_HOVER, BTN_ACTIVE, CARD = (40, 45, 70), (58, 64, 98), (82, 112, 232), (30, 34, 54)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def shade(color, k):
    return tuple(min(255, int(v * k)) for v in color)


def mud_color(cost):
    return (70 + 10 * cost, 56 + 5 * cost, 44)          # heavier mud = darker orange


def explored_color(t):
    return (int(60 + 110 * t), int(130 - 50 * t), 255)  # blue (early) -> purple (late)


class Button:
    def __init__(self, rect, label, on_click, active=None):
        self.rect, self.label, self.on_click, self.active = pygame.Rect(rect), label, on_click, active

    def draw(self, screen, font, mouse):
        label = self.label() if callable(self.label) else self.label
        color = BTN_ACTIVE if (self.active and self.active()) else (BTN_HOVER if self.rect.collidepoint(mouse) else BTN)
        pygame.draw.rect(screen, color, self.rect, border_radius=8)
        img = font.render(label, True, TEXT)
        screen.blit(img, img.get_rect(center=self.rect.center))


class App:
    def __init__(self, maze, name):
        pygame.init()
        pygame.display.set_caption("Maze Solver & Search Algorithm Visualizer")
        mono = "consolas,menlo,dejavusansmono,couriernew,monospace"
        self.f_small = pygame.font.SysFont(mono, 12)
        self.f = pygame.font.SysFont(mono, 14)
        self.f_big = pygame.font.SysFont(mono, 22, bold=True)
        self.f_title = pygame.font.SysFont(mono, 26, bold=True)
        self.digits = {c: self.f_small.render(str(c), True, (240, 205, 160)) for c in range(2, 10)}
        self.clock = pygame.time.Clock()
        self.algo = ALGORITHMS[0]
        self.speed_i, self.frame, self.preset_i, self.drag = 3, 0, -1, None
        self.set_maze(maze, name)

    # ============================================================ state changes
    def set_maze(self, maze, name):
        self.maze, self.maze_name, self.results = maze, name, {}
        self.reset_search()
        self.screen = pygame.display.set_mode((maze.width * CELL + PANEL_W, max(maze.height * CELL, MIN_HEIGHT)))
        self.buttons = self.build_buttons()

    def reset_search(self):
        self.session, self.state, self.path_shown = None, "idle", 0   # state: idle/running/paused/done
        self.born, self.history = {}, []     # frame each cell was expanded; frontier size over time

    def new_random_maze(self):
        self.set_maze(Maze.random(self.maze.width, self.maze.height), "Random")

    def next_preset(self):
        self.preset_i = (self.preset_i + 1) % len(PRESETS)
        name = list(PRESETS)[self.preset_i]
        self.set_maze(PRESETS[name](), name)

    def pick(self, algo):
        self.algo = algo
        self.reset_search()

    def change_speed(self, d):
        self.speed_i = max(0, min(len(SPEEDS) - 1, self.speed_i + d))

    def start_session(self):
        if self.state == "done":
            self.reset_search()
        if self.session is None:
            self.session = SearchSession(self.maze, self.algo)

    def toggle_run(self):
        if self.state == "running":
            self.state = "paused"
        else:
            self.start_session()
            self.state = "running"

    def single_step(self):
        self.start_session()
        self.state = "paused"
        self.advance()

    def advance(self):
        s = self.session
        before = len(s.explored)
        running = s.step()
        if len(s.explored) > before:
            self.born[s.current] = self.frame
            self.history.append(len(s.frontier))
        if not running:
            self.state = "done"
            self.results[self.algo.name] = s.result

    def compare_all(self):
        self.results = run_all(self.maze, ALGORITHMS)
        self.reset_search()

    def build_buttons(self):
        x, full, gap = self.maze.width * CELL + PAD, PANEL_W - 2 * PAD, 4
        w = (full - gap * (len(ALGORITHMS) - 1)) // len(ALGORITHMS)
        b = [Button((x + i * (w + gap), 44, w, 32), a.name, lambda a=a: self.pick(a), lambda a=a: self.algo is a)
             for i, a in enumerate(ALGORITHMS)]
        run = lambda: {"running": "PAUSE", "done": "RUN AGAIN"}.get(self.state, "RUN")
        b += [Button((x, 134, 140, 32), run, self.toggle_run, lambda: self.state == "running"),
              Button((x + 144, 134, 74, 32), "STEP", self.single_step),
              Button((x + 222, 134, 76, 32), "CLEAR", self.reset_search),
              Button((x, 172, 92, 30), "NEW MAZE", self.new_random_maze),
              Button((x + 96, 172, 92, 30), "PRESET", self.next_preset),
              Button((x + 192, 172, 106, 30), "COMPARE ALL", self.compare_all),
              Button((x, 210, 28, 24), "-", lambda: self.change_speed(-1)),
              Button((x + 196, 210, 28, 24), "+", lambda: self.change_speed(1))]
        return b

    # ================================================================== input
    def cell_at(self, pos):
        cell = (pos[0] // CELL, pos[1] // CELL)
        return cell if pos[0] < self.maze.width * CELL and self.maze.in_bounds(cell) else None

    def paint(self, cell):
        if not self.maze.is_editable(cell):
            return
        kind, value = self.drag
        if kind == "wall":
            self.maze.set_wall(cell, value)
        else:
            self.maze.set_cost(cell, MUD_PAINT_COST if value else 1)
        self.results = {}       # old results don't match the edited maze any more
        self.reset_search()

    def handle_event(self, e):
        if e.type == pygame.QUIT or (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE):
            pygame.quit()
            sys.exit()
        if e.type == pygame.KEYDOWN:
            k = e.key
            if pygame.K_1 <= k < pygame.K_1 + len(ALGORITHMS): self.pick(ALGORITHMS[k - pygame.K_1])
            elif k == pygame.K_SPACE: self.toggle_run()
            elif k == pygame.K_s: self.single_step()
            elif k in (pygame.K_UP, pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS): self.change_speed(1)
            elif k in (pygame.K_DOWN, pygame.K_MINUS, pygame.K_KP_MINUS): self.change_speed(-1)
            elif k == pygame.K_n: self.new_random_maze()
            elif k == pygame.K_l: self.next_preset()
            elif k == pygame.K_c: self.reset_search()
            elif k == pygame.K_a: self.compare_all()
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button in (1, 3):
            cell = self.cell_at(e.pos)
            if cell:
                x, y = cell
                self.drag = ("wall", not self.maze.walls[y][x]) if e.button == 1 else ("mud", self.maze.cost[y][x] == 1)
                self.paint(cell)
            elif e.button == 1:
                for button in self.buttons:
                    if button.rect.collidepoint(e.pos):
                        button.on_click()
                        break
        elif e.type == pygame.MOUSEBUTTONUP:
            self.drag = None
        elif e.type == pygame.MOUSEMOTION and self.drag:
            cell = self.cell_at(e.pos)
            if cell:
                self.paint(cell)

    # ================================================================ drawing
    def text(self, s, x, y, color=TEXT, font=None, right=False):
        img = (font or self.f).render(s, True, color)
        self.screen.blit(img, (x - img.get_width() if right else x, y))

    def glow(self, center, radius, color, alpha=110):
        surf = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
        for r in range(radius, 2, -2):      # big faint circle first, small strong circle last
            pygame.draw.circle(surf, (*color, int(alpha * (1 - r / radius))), (radius, radius), r)
        self.screen.blit(surf, (center[0] - radius, center[1] - radius))

    def center(self, cell):
        return cell[0] * CELL + CELL // 2, cell[1] * CELL + CELL // 2

    def draw_grid(self):
        m, s = self.maze, self.session
        explored = s.explored if s else {}
        frontier = set(s.frontier) if s else set()
        on_path = set(s.path[:self.path_shown]) if s else set()
        spread = max(1.0, 0.6 * m.open_count)
        for y in range(m.height):
            for x in range(m.width):
                cell, cost = (x, y), m.cost[y][x]
                if m.walls[y][x]:
                    color = WALL
                elif cell in on_path:
                    color = PATH_FILL
                elif s and cell == s.current and not s.finished:
                    color = WHITE
                elif cell in frontier:      # shimmer wave travelling across the frontier
                    color = shade(FRONTIER, 0.86 + 0.14 * math.sin(self.frame * 0.15 + (x + y) * 0.6))
                elif cell in explored:      # new cells flash cyan, then cool down to blue/purple
                    cooled = min((self.frame - self.born.get(cell, -999)) / FADE_FRAMES, 1)
                    color = lerp(FLASH, explored_color(min(explored[cell] / spread, 1)), cooled)
                else:
                    color = mud_color(cost) if cost > 1 else FLOOR
                pygame.draw.rect(self.screen, color, (x * CELL + 1, y * CELL + 1, CELL - 2, CELL - 2), border_radius=6)
                if cost > 1 and not m.walls[y][x]:      # mud shows its cost
                    self.screen.blit(self.digits[cost], self.digits[cost].get_rect(center=self.center(cell)))

        if s and self.path_shown >= 2:      # glowing path line
            pts = [self.center(c) for c in s.path[:self.path_shown]]
            pygame.draw.lines(self.screen, PATH_GLOW, False, pts, 12)
            pygame.draw.lines(self.screen, PATH_LINE, False, pts, 4)
        if s and s.found and self.path_shown >= len(s.path):    # the "agent" walks the path forever
            t = (self.frame * 0.25) % (len(s.path) - 1)
            i, f = int(t), t - int(t)
            (x1, y1), (x2, y2) = self.center(s.path[i]), self.center(s.path[i + 1])
            pos = (x1 + (x2 - x1) * f, y1 + (y2 - y1) * f)
            self.glow(pos, 20, WHITE)
            pygame.draw.circle(self.screen, WHITE, pos, 6)
        if s and s.current and not s.finished:
            self.glow(self.center(s.current), 24, WHITE)
        pulse = 2 * math.sin(self.frame * 0.12)
        for cell, color, r in ((m.start, START_C, CELL // 2 - 3), (m.goal, GOAL_C, CELL // 2 - 3 + pulse)):
            pygame.draw.circle(self.screen, color, self.center(cell), r)
            pygame.draw.circle(self.screen, BG, self.center(cell), r, 2)

    def draw_panel(self):
        m, s = self.maze, self.session
        px = m.width * CELL
        x, w = px + PAD, PANEL_W - 2 * PAD
        pygame.draw.rect(self.screen, PANEL_BG, (px, 0, PANEL_W, self.screen.get_height()))
        self.text("MAZE SOLVER", x, 8, font=self.f_title)
        self.text(self.maze_name, x + w, 16, DIM, self.f_small, right=True)

        mouse = pygame.mouse.get_pos()
        for b in self.buttons:
            b.draw(self.screen, self.f, mouse)

        self.text(self.algo.structure, x, 84, FRONTIER, self.f_small)      # what this algorithm uses
        for i, line in enumerate(textwrap.wrap(self.algo.info, 40)[:2]):
            self.text(line, x, 100 + i * 15, DIM, self.f_small)

        for i in range(len(SPEEDS)):                                       # speed meter
            color = BTN_ACTIVE if i <= self.speed_i else BTN
            pygame.draw.rect(self.screen, color, (x + 36 + i * 22, 212, 18, 20), border_radius=4)
        self.text(f"{SPEEDS[self.speed_i]}x", x + w, 212, TEXT, self.f, right=True)

        # status line
        if self.state == "done":
            msg, color = ("Path found!", PATH_LINE) if s.found else ("No path!", BAD)
        else:
            msg, color = {"idle": ("Ready", DIM), "running": ("Searching...", FRONTIER), "paused": ("Paused", DIM)}[self.state]
        self.text(msg, x, 244, color, self.f_big)
        if s:
            self.text(f"{s.elapsed * 1000:.2f} ms compute", x + w, 250, DIM, self.f_small, right=True)

        # stat cards
        ok = bool(s and s.found)
        cards = [("EXPLORED", len(s.explored) if s else "-"), ("FRONTIER", len(s.frontier) if s else "-"),
                 ("STEPS", len(s.path) - 1 if ok else "-"), ("COST", s.path_cost if ok else "-")]
        cw = (w - 3 * 6) // 4
        for i, (label, value) in enumerate(cards):
            cx = x + i * (cw + 6)
            pygame.draw.rect(self.screen, CARD, (cx, 276, cw, 52), border_radius=8)
            self.text(label, cx + 6, 282, DIM, self.f_small)
            self.text(str(value), cx + 6, 300, TEXT, self.f_big)

        # frontier-size chart: BFS grows wide, DFS stays thin -> shows memory use
        peak = max(self.history, default=0)
        self.text("FRONTIER SIZE OVER TIME", x, 338, DIM, self.f_small)
        self.text(f"peak {peak}", x + w, 338, FRONTIER, self.f_small, right=True)
        box = pygame.Rect(x, 354, w, 50)
        pygame.draw.rect(self.screen, CARD, box, border_radius=8)
        if len(self.history) > 1:
            n = len(self.history)
            pts = [(box.x + 4 + i / (n - 1) * (box.w - 8), box.bottom - 4 - v / max(peak, 1) * (box.h - 8))
                   for i, v in enumerate(self.history)]
            pygame.draw.lines(self.screen, FRONTIER, False, pts, 2)

        # comparison bars
        self.text("ALGO", x, 414, DIM, self.f_small)
        self.text("EXPLORED", x + 58, 414, DIM, self.f_small)
        self.text("COST", x + 190, 414, DIM, self.f_small)
        self.text("STEPS", x + 246, 414, DIM, self.f_small)
        found = [r.path_cost for r in self.results.values() if r.found]
        best = min(found) if found else None
        most = max((r.explored for r in self.results.values()), default=1)
        for i, a in enumerate(ALGORITHMS):
            y, r = 432 + i * 24, self.results.get(a.name)
            self.text(a.name, x, y, TEXT if a is self.algo else DIM, self.f)
            if r is None:
                self.text("-", x + 58, y, DIM, self.f)
            elif not r.found:
                self.text("no path", x + 58, y, BAD, self.f)
            else:
                bar = max(4, int(84 * r.explored / most))
                top = r.path_cost == best
                pygame.draw.rect(self.screen, PATH_GLOW if top else BTN_ACTIVE, (x + 58, y + 2, bar, 14), border_radius=4)
                self.text(str(r.explored), x + 58 + bar + 5, y, DIM, self.f_small)
                self.text(str(r.path_cost), x + 190, y, PATH_LINE if top else TEXT, self.f)
                self.text(str(r.path_length), x + 246, y, TEXT, self.f)

        # legend + help
        lx = x
        for color, label in ((FRONTIER, "Frontier"), (explored_color(0.5), "Explored"), (PATH_LINE, "Path"), (mud_color(5), "Mud")):
            pygame.draw.rect(self.screen, color, (lx, 565, 10, 10), border_radius=3)
            self.text(label, lx + 14, 563, DIM, self.f_small)
            lx += 78
        for i, line in enumerate(("1-5 algo   SPACE run   S step   +/- speed", "N new maze   L preset   A compare all",
                                  "L-drag walls   R-drag mud   ESC quit")):
            self.text(line, x, 590 + i * 15, DIM, self.f_small)

    # ================================================================== loop
    def update(self):
        self.frame += 1
        if self.state == "running":
            for _ in range(SPEEDS[self.speed_i]):
                if self.state == "running":
                    self.advance()
        if self.state == "done" and self.session.found and self.path_shown < len(self.session.path):
            self.path_shown += 2        # the final path draws itself

    def run(self):
        while True:
            for event in pygame.event.get():
                self.handle_event(event)
            self.update()
            self.screen.fill(BG)
            self.draw_grid()
            self.draw_panel()
            pygame.display.flip()
            self.clock.tick(FPS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Maze Solver & Search Algorithm Visualizer")
    parser.add_argument("--seed", type=int, help="seed for the random maze")
    args = parser.parse_args()
    App(PRESETS["University - West Exit"](), "University - West Exit").run()
