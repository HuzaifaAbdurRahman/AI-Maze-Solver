MAZE SOLVER - UNIVERSITY FLOOR PLAN EDITION

PROJECT FILES
-------------
main.py                    Pygame graphical interface
maze.py                    University floor plan, random and preset mazes
algorithms.py               Compatibility file imported by main.py
search_algorithms/
    __init__.py             Algorithm registry
    common.py               Shared Step class and Manhattan distance
    bfs.py                  Breadth-First Search
    dfs.py                  Depth-First Search
    ucs.py                  Uniform Cost Search
    greedy.py               Greedy Best-First Search
    astar.py                A* Search
    session.py              Step-by-step execution and result statistics

HOW TO RUN
----------
1. Install pygame:
       pip install pygame

2. Keep main.py, maze.py, algorithms.py and the search_algorithms folder
   together in the same project folder.

3. Run the visual project:
       python main.py

4. Run the console comparison:
       python algorithms.py

UNIVERSITY FLOOR PLAN
---------------------
The project now opens with the university floor-plan maze.
The central lobby is the start, and the West stairs are the default goal.
Press L to cycle through the five staircase exit goals:
West, East, South, South-East, and Spiral stairs.
The floor-plan geometry is taken from the coordinates in the supplied
fire-evacuation script and converted into open and blocked maze cells.

This version uses the floor plan for pathfinding. It does not yet simulate
fire spread, smoke, moving students, or evacuation statistics.

OTHER CONTROLS
--------------
1-5 pick algorithm   SPACE run/pause   S step   +/- speed
N new random maze    L next preset     A compare all
C clear              left-drag walls  right-drag mud
ESC quit

IMPORTANT
---------
Do not move the search_algorithms folder away from the other Python files.
main.py imports the algorithms through algorithms.py, which forwards the
names from the search_algorithms folder.
