#!/usr/bin/env python3
"""
Maze Solver -- BFS vs DFS on a grid graph (Graphs lecture project)

Every open cell is a vertex; two neighbouring open cells share an edge.
  * BFS  -> always returns a SHORTEST path (explores level by level, queue).
  * DFS  -> returns SOME path (goes deep first, stack); usually longer.

Examples
  python maze_solver.py                         # 21x41 maze, print BFS vs DFS
  python maze_solver.py --size 31 61 --seed 7 --png out.png --gif out.gif
  python maze_solver.py --load my_maze.txt      # '#' wall, ' ' open, S start, G goal
"""
from __future__ import annotations

import argparse
import random
import time
from collections import deque
from dataclasses import dataclass

Cell = tuple[int, int]
Grid = list[list[int]]          # 1 = wall, 0 = open
DIRS = ((-1, 0), (0, 1), (1, 0), (0, -1))


# ----------------------------------------------------------------- generation
def generate(height: int, width: int, seed: int | None = None, loops: float = 0.06) -> Grid:
    """Random maze with the iterative DFS 'recursive backtracker'.

    `loops` = chance to knock down extra walls, creating several routes
    (a perfect maze has exactly one path, so BFS and DFS would tie).
    """
    h, w = height | 1, width | 1                    # sizes must be odd
    rng = random.Random(seed)
    g: Grid = [[1] * w for _ in range(h)]
    g[1][1] = 0
    stack = [(1, 1)]
    while stack:
        r, c = stack[-1]
        options = [(r + 2 * dr, c + 2 * dc, dr, dc) for dr, dc in DIRS
                   if 0 < r + 2 * dr < h - 1 and 0 < c + 2 * dc < w - 1
                   and g[r + 2 * dr][c + 2 * dc]]
        if not options:
            stack.pop()
            continue
        nr, nc, dr, dc = rng.choice(options)
        g[r + dr][c + dc] = g[nr][nc] = 0
        stack.append((nr, nc))
    for r in range(1, h - 1):                       # add loops
        for c in range(1, w - 1):
            if g[r][c] and rng.random() < loops:
                vertical = not g[r - 1][c] and not g[r + 1][c]
                horizontal = not g[r][c - 1] and not g[r][c + 1]
                if vertical or horizontal:
                    g[r][c] = 0
    return g


# -------------------------------------------------------------------- solvers
@dataclass
class Result:
    name: str
    path: list[Cell]            # empty if no path exists
    order: list[Cell]           # cells in the order they were expanded
    seconds: float

    @property
    def found(self) -> bool:
        return bool(self.path)

    @property
    def length(self) -> int:    # number of steps (edges)
        return max(len(self.path) - 1, 0)

    @property
    def expanded(self) -> int:
        return len(self.order)


def neighbours(g: Grid, cell: Cell):
    r, c = cell
    for dr, dc in DIRS:
        nr, nc = r + dr, c + dc
        if 0 <= nr < len(g) and 0 <= nc < len(g[0]) and not g[nr][nc]:
            yield nr, nc


def _rebuild(parent: dict[Cell, Cell | None], goal: Cell) -> list[Cell]:
    path, cur = [], goal
    while cur is not None:
        path.append(cur)
        cur = parent[cur]
    return path[::-1]


def bfs(g: Grid, start: Cell, goal: Cell) -> Result:
    t0 = time.perf_counter()
    parent: dict[Cell, Cell | None] = {start: None}
    queue, order = deque([start]), []
    while queue:
        cur = queue.popleft()
        order.append(cur)
        if cur == goal:
            return Result("BFS", _rebuild(parent, goal), order, time.perf_counter() - t0)
        for n in neighbours(g, cur):
            if n not in parent:                      # mark on enqueue
                parent[n] = cur
                queue.append(n)
    return Result("BFS", [], order, time.perf_counter() - t0)


def dfs(g: Grid, start: Cell, goal: Cell) -> Result:
    t0 = time.perf_counter()
    parent: dict[Cell, Cell | None] = {}
    stack: list[tuple[Cell, Cell | None]] = [(start, None)]
    order = []
    while stack:
        cur, par = stack.pop()
        if cur in parent:                            # mark on visit (true DFS)
            continue
        parent[cur] = par
        order.append(cur)
        if cur == goal:
            return Result("DFS", _rebuild(parent, goal), order, time.perf_counter() - t0)
        for n in neighbours(g, cur):
            if n not in parent:
                stack.append((n, cur))
    return Result("DFS", [], order, time.perf_counter() - t0)


# ------------------------------------------------------------------------ I/O
def load(path: str) -> tuple[Grid, Cell, Cell]:
    with open(path, encoding="utf-8") as f:
        lines = [ln.rstrip("\n") for ln in f if ln.strip()]
    w = max(map(len, lines))
    g: Grid = []
    start = goal = None
    for r, ln in enumerate(lines):
        row = []
        for c, ch in enumerate(ln.ljust(w, "#")):
            if ch == "S":
                start = (r, c)
            elif ch == "G":
                goal = (r, c)
            row.append(1 if ch == "#" else 0)
        g.append(row)
    if start is None or goal is None:
        raise ValueError("maze file must contain one 'S' and one 'G'")
    return g, start, goal


def to_ascii(g: Grid, start: Cell, goal: Cell, path: list[Cell] | None = None) -> str:
    on_path = set(path or [])
    out = []
    for r, row in enumerate(g):
        line = []
        for c, v in enumerate(row):
            if (r, c) == start:
                line.append("S")
            elif (r, c) == goal:
                line.append("G")
            elif v:
                line.append("█")
            else:
                line.append("·" if (r, c) in on_path else " ")
        out.append("".join(line))
    return "\n".join(out)


def _colour_image(g: Grid, start: Cell, goal: Cell, res: Result, upto: int | None = None):
    import numpy as np
    img = np.zeros((len(g), len(g[0]), 3))
    for r, row in enumerate(g):
        for c, v in enumerate(row):
            img[r, c] = (0.12, 0.13, 0.17) if v else (0.97, 0.97, 0.95)
    shown = res.order if upto is None else res.order[:upto]
    for r, c in shown:
        img[r, c] = (0.70, 0.82, 0.96)               # explored
    if upto is None or upto >= len(res.order):
        for r, c in res.path:
            img[r, c] = (0.93, 0.35, 0.25)           # final path
    img[start] = (0.15, 0.65, 0.35)
    img[goal] = (0.95, 0.70, 0.10)
    return img


def save_png(g, start, goal, results: list[Result], path: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(results), figsize=(6 * len(results), 6 * len(g) / len(g[0]) + 1))
    axes = [axes] if len(results) == 1 else axes
    for ax, res in zip(axes, results):
        ax.imshow(_colour_image(g, start, goal, res), interpolation="nearest")
        ax.set_title(f"{res.name}: path {res.length} steps, explored {res.expanded} cells")
        ax.axis("off")
    fig.tight_layout()
    fig.savefig(path, dpi=140)
    plt.close(fig)


def save_gif(g, start, goal, results: list[Result], path: str, frames: int = 80) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.animation import FuncAnimation, PillowWriter
    fig, axes = plt.subplots(1, len(results), figsize=(5 * len(results), 5 * len(g) / len(g[0]) + 0.8))
    axes = [axes] if len(results) == 1 else axes
    longest = max(r.expanded for r in results)
    step = max(1, longest // frames)
    ims = []
    for ax, res in zip(axes, results):
        ims.append(ax.imshow(_colour_image(g, start, goal, res, 0), interpolation="nearest"))
        ax.set_title(res.name)
        ax.axis("off")

    def update(k):
        for im, res in zip(ims, results):
            im.set_data(_colour_image(g, start, goal, res, k * step))
        return ims

    FuncAnimation(fig, update, frames=longest // step + 8, blit=False).save(
        path, writer=PillowWriter(fps=15))
    plt.close(fig)


# ------------------------------------------------------------------------ CLI
def report(results: list[Result]) -> str:
    rows = [f"{'Algorithm':<10}{'Found':<7}{'Path length':<13}{'Cells explored':<16}{'Time (ms)':<10}"]
    for r in results:
        rows.append(f"{r.name:<10}{str(r.found):<7}{r.length:<13}{r.expanded:<16}{r.seconds * 1000:<10.3f}")
    return "\n".join(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description="Maze solver: BFS vs DFS")
    ap.add_argument("--size", nargs=2, type=int, default=[21, 41], metavar=("H", "W"))
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--loops", type=float, default=0.06, help="extra-wall removal chance (0 = perfect maze)")
    ap.add_argument("--load", help="read a maze from a text file instead of generating one")
    ap.add_argument("--png", help="save a BFS-vs-DFS comparison image")
    ap.add_argument("--gif", help="save an animated GIF of the search")
    ap.add_argument("--no-ascii", action="store_true", help="do not print the maze in the terminal")
    a = ap.parse_args()

    if a.load:
        g, start, goal = load(a.load)
    else:
        g = generate(*a.size, seed=a.seed, loops=a.loops)
        start, goal = (1, 1), (len(g) - 2, len(g[0]) - 2)

    results = [bfs(g, start, goal), dfs(g, start, goal)]
    if not a.no_ascii:
        for r in results:
            print(f"\n=== {r.name} ===")
            print(to_ascii(g, start, goal, r.path))
    print("\n" + report(results))
    if results[0].found:
        extra = results[1].length - results[0].length
        print(f"\nBFS is optimal. DFS path is {extra} steps longer.")
    else:
        print("\nNo path between S and G.")
    if a.png:
        save_png(g, start, goal, results, a.png)
        print("saved", a.png)
    if a.gif:
        save_gif(g, start, goal, results, a.gif)
        print("saved", a.gif)


if __name__ == "__main__":
    main()
