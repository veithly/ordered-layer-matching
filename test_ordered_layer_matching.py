"""Independent longest-chain and unit-capacity flow checks."""

import itertools
import random
import unittest
from collections import defaultdict, deque

from ordered_layer_matching import match, minimum_step


def chain_oracle(rows, limits):
    # Enumerate possible tuples and do longest-path DP in the product order.
    depths = {}
    for cur in itertools.product(*rows):
        if all(abs(b-a) <= d for a,b,d in zip(cur,cur[1:],limits)):
            depths[cur] = 1 + max((length for prev,length in depths.items()
                                   if all(a < b for a,b in zip(prev,cur))), default=0)
    return max(depths.values(), default=0)


def flow_oracle(rows, limits):
    # Disjoint paths: split every position into an entrance and an exit.
    graph = defaultdict(set)
    src, dst = "in", "out"
    for i, row in enumerate(rows):
        for x in row:
            graph[i,x,0].add((i,x,1))
            if not i:
                graph[src].add((i,x,0))
            if i == len(rows)-1:
                graph[i,x,1].add(dst)
            else:
                for y in rows[i+1]:
                    if abs(y-x) <= limits[i]:
                        graph[i,x,1].add((i+1,y,0))
    value = 0
    while True:
        parent = {src: None}
        q = deque([src])
        while q and dst not in parent:
            u = q.popleft()
            for v in graph[u]:
                if v not in parent:
                    parent[v] = u
                    q.append(v)
        if dst not in parent:
            return value
        v = dst
        while v != src:
            u = parent[v]
            graph[u].remove(v)
            graph[v].add(u)
            v = u
        value += 1


class MatchingTests(unittest.TestCase):
    def check_solution(self, rows, limits, expected):
        result = list(match(rows, limits))
        self.assertEqual(len(result), expected)
        for item in result:
            self.assertEqual(len(item), len(rows))
            self.assertTrue(all(x in row for x,row in zip(item, rows)))
            self.assertTrue(all(abs(b-a) <= d for a,b,d in zip(item,item[1:],limits)))
        for left,right in zip(result,result[1:]):
            self.assertTrue(all(a < b for a,b in zip(left,right)))

    def test_exhaustive(self):
        subsets = [tuple(p for p in range(-1,3) if mask & (1 << (p+1)))
                   for mask in range(16)]
        for rows in itertools.product(subsets, repeat=3):
            for limits in [(0,0), (1,1), (0,2), (3,1)]:
                self.check_solution(rows, limits, chain_oracle(rows, limits))

    def test_flow(self):
        rng = random.Random(7021)
        for _ in range(800):
            k = rng.randint(1,7)
            rows = [sorted(rng.sample(range(-20,21), rng.randint(1,9))) for _ in range(k)]
            limits = [rng.randint(0,16) for _ in range(k-1)]
            self.check_solution(rows, limits, flow_oracle(rows, limits))

    def test_uniform_inverse(self):
        rng = random.Random(930)
        for _ in range(120):
            rows = [sorted(rng.sample(range(-6,7), 4)) for _ in range(4)]
            capacities = [flow_oracle(rows, [i]*3) for i in range(13)]
            for goal in range(6):
                expected = next((i for i,n in enumerate(capacities) if n >= goal), None)
                self.assertEqual(minimum_step(rows, goal), expected)

    def test_middle_bottleneck(self):
        rows = [[0], [0,10], [10]]
        self.assertEqual(list(match(rows, 0)), [])
        self.assertEqual(minimum_step(rows, 1), 10)

    def test_long_backtrack(self):
        rows = [[0,4]]*1500 + [[4]]
        self.assertEqual(list(match(rows, 0)), [(4,)*len(rows)])

    def test_degenerate(self):
        self.assertEqual(list(match([[-1,0,7]], [])), [(-1,), (0,), (7,)])
        self.assertEqual(list(match([[1], [], [1]], 99)), [])
        self.assertIsNone(minimum_step([[]], 1))
        self.assertEqual(minimum_step([[]], 0), 0)
        self.assertEqual(minimum_step([[-10**40], [10**40]], 1), 2*10**40)
        rows = (iter(row) for row in [[1,3,5], [3], [1,3,6]])
        self.assertEqual(list(match(rows, iter([0,0]))), [(3,3,3)])

    def test_invalid(self):
        for rows,step in [([],0), ([[1,1]],0), ([[1,0]],0), ([[1]],-1),
                          ([[1],[2]],[]), ([[1],[2]],[-3])]:
            with self.assertRaises(ValueError):
                match(rows,step)
        with self.assertRaises(TypeError):
            match([[True]], 1)
        with self.assertRaises(TypeError):
            match([[1]], False)
        with self.assertRaises(TypeError):
            minimum_step([[1]], 0.5)
        with self.assertRaises(ValueError):
            minimum_step([[1]], -1)


if __name__ == "__main__":
    unittest.main()
