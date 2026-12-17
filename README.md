# ordered-layer-matching

Match detections across an ordered sequence of one-dimensional sensor frames.
A match uses one position from every frame. Different matches must be strictly
ordered in every frame: no reused detections and no crossings. A position can
move by at most a given number of ticks between frames. The limits may vary
by gap.

This single-file Python 3.10+ module returns a **maximum-cardinality** matching,
not just independent pairwise assignments. It also finds the smallest uniform
step that permits a requested number of matches. No third-party packages or
network access are needed.

## Quick start

Copy `ordered_layer_matching.py` into your project. Here are three frames and a
uniform tolerance of two ticks:

```pycon
>>> from ordered_layer_matching import match, minimum_step
>>> frames = [[0, 5, 12], [1, 6, 9, 14], [3, 7, 16]]
>>> list(match(frames, 2))
[(0, 1, 3), (5, 6, 7), (12, 14, 16)]
>>> list(match(frames, [1, 2]))
[(0, 1, 3), (5, 6, 7)]
>>> minimum_step(frames, 3)
2
>>> minimum_step(frames, 4) is None
True

```

Pairwise answers can be misleading: here each adjacent pair can match at
distance zero, but the two pairs would use different middle detections.

```pycon
>>> list(match([[0], [0, 10], [10]], 0))
[]

```

## Contract

- Supply at least one finite layer. Each layer must already be strictly increasing
  and contain only Python integers. Negative positions are allowed; repeated
  positions, floats and booleans are rejected. An empty layer permits zero matches.
- `match(layers, step)` accepts either a nonnegative integer or one nonnegative
  integer per adjacent gap. Validation copies the input immediately. The returned
  iterator yields one tuple per match, in increasing order.
- `minimum_step(layers, count)` accepts a nonnegative integer count and returns
  an integer or `None` if there are too few detections. Zero requested matches
  always need zero step.
- We optimize count, not total displacement or a weighted tracking score.

## Why it works

Keep the first unused position of each frame. If adjacent positions violate
their tolerance, the smaller cannot possibly pair with the larger or anything
later in that other frame. Drop every such unusable position and revisit any
affected edge. Once all edges are valid the current heads form a match no later
in any frame than the first match of any solution. Replacing that first match
by these heads preserves all later matches. Consume the heads and repeat.
An exhausted frame certifies that no further complete match is possible.

For N detections and K frames the scan takes O(N+K) integer operations. Each
backtrack discards at least one point; each completed pass emits K positions.
The copied input costs O(N+K) storage and the cursors O(K). Binary search for
the uniform tolerance adds a factor O(log(S+2)) for input coordinate span S.
Large Python integers have their usual bit-operation cost.

## Tests

```sh
python3 -B -m unittest -v
python3 -B -m doctest README.md *.py
```

The suite compares 16,384 tiny instances with independent longest-chain
enumeration, 800 seeded instances with vertex-capacitated network flow, and
720 inverse queries with thresholds from separately computed flow tables.
It also exercises missing detections, invalid input, big integers and a
1,501-frame backtracking case.

MIT license.
