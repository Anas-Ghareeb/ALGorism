import unittest
from collections import deque

from maze_solver import bfs, dfs, generate, neighbours

TINY = [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 1, 0, 1],
    [1, 0, 0, 0, 1],
    [1, 1, 1, 1, 1],
]


def reference_distance(g, s, t):
    dist, q = {s: 0}, deque([s])
    while q:
        u = q.popleft()
        for v in neighbours(g, u):
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist.get(t)


class MazeTests(unittest.TestCase):
    def valid(self, g, path, s, t):
        self.assertEqual((path[0], path[-1]), (s, t))
        for a, b in zip(path, path[1:]):
            self.assertEqual(abs(a[0] - b[0]) + abs(a[1] - b[1]), 1)
            self.assertEqual(g[b[0]][b[1]], 0)

    def test_tiny_shortest(self):
        r = bfs(TINY, (1, 1), (3, 3))
        self.assertEqual(r.length, 4)
        self.valid(TINY, r.path, (1, 1), (3, 3))

    def test_dfs_valid_path(self):
        r = dfs(TINY, (1, 1), (3, 3))
        self.assertTrue(r.found)
        self.valid(TINY, r.path, (1, 1), (3, 3))

    def test_unreachable(self):
        g = [row[:] for row in TINY]
        g[2][3] = g[3][2] = 1
        g[1][3] = 1
        self.assertFalse(bfs(g, (1, 1), (3, 3)).found)
        self.assertFalse(dfs(g, (1, 1), (3, 3)).found)

    def test_random_mazes(self):
        for seed in range(30):
            g = generate(21, 31, seed=seed, loops=0.1)
            s, t = (1, 1), (len(g) - 2, len(g[0]) - 2)
            b, d = bfs(g, s, t), dfs(g, s, t)
            self.assertEqual(b.length, reference_distance(g, s, t))
            self.assertGreaterEqual(d.length, b.length)
            self.valid(g, b.path, s, t)
            self.valid(g, d.path, s, t)

    def test_perfect_maze_has_unique_path(self):
        g = generate(21, 21, seed=3, loops=0)
        s, t = (1, 1), (19, 19)
        self.assertEqual(bfs(g, s, t).length, dfs(g, s, t).length)


if __name__ == "__main__":
    unittest.main()
