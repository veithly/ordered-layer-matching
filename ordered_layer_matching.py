"""Maximum ordered matchings through sorted integer layers; no dependencies."""

from __future__ import annotations

from collections.abc import Iterable, Iterator

Layer = tuple[int, ...]
Layers = tuple[Layer, ...]
Match = tuple[int, ...]
Input = Iterable[Iterable[int]]


def _integer(value: int, label: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{label} must be an integer")
    if value < 0:
        raise ValueError(f"{label} must be nonnegative")
    return value


def _read(layers: Input) -> Layers:
    rows = tuple(tuple(row) for row in layers)
    if not rows:
        raise ValueError("expected at least one layer")
    for row in rows:
        if any(type(x) is not int for x in row):
            raise TypeError("layer positions must be integers")
        if any(a >= b for a, b in zip(row, row[1:])):
            raise ValueError("each layer must be strictly increasing")
    return rows


def _sweep(rows: Layers, limits: Layer) -> Iterator[Match]:
    if not all(rows):
        return
    size = len(rows)
    cursor = [0] * size
    while True:
        edge = 0
        while edge + 1 < size:
            left = rows[edge][cursor[edge]]
            right = rows[edge+1][cursor[edge+1]]
            bound = limits[edge]
            if left + bound < right:
                target, floor = edge, right - bound
            elif right + bound < left:
                target, floor = edge + 1, left - bound
            else:
                edge += 1
                continue
            values = rows[target]
            while cursor[target] < len(values) and values[cursor[target]] < floor:
                cursor[target] += 1
            if cursor[target] == len(values):
                return
            # Revisiting just the preceding edge suffices after a change.
            edge = max(0, target - 1)
        yield tuple(values[p] for values, p in zip(rows, cursor))
        for i, values in enumerate(rows):
            cursor[i] += 1
            if cursor[i] == len(values):
                return


def match(layers: Input, step: int | Iterable[int]) -> Iterator[Match]:
    """Yield a largest ordered matching, as tuples from first layer to last.

    Step can be one nonnegative integer or a sequence with one limit per gap.
    Inputs are validated and copied on call; matches are generated on demand.

    >>> list(match([[-5, 0, 8], [-4, 1, 4, 9], [-7, 3, 11]], [1, 2]))
    [(0, 1, 3), (8, 9, 11)]
    """
    rows = _read(layers)
    if isinstance(step, int):
        limits = (_integer(step, "step"),) * (len(rows) - 1)
    else:
        limits = tuple(_integer(x, "step") for x in step)
        if len(limits) != len(rows) - 1:
            raise ValueError("expected one limit per adjacent pair of layers")
    return _sweep(rows, limits)


def minimum_step(layers: Input, count: int) -> int | None:
    """Least uniform step for at least count matches; None if impossible.

    >>> minimum_step([[1, 9], [2, 12], [1, 13]], 2)
    3
    """
    count = _integer(count, "count")
    rows = _read(layers)
    if count == 0:
        return 0
    if any(len(row) < count for row in rows):
        return None
    lower = -1
    upper = max(row[-1] for row in rows) - min(row[0] for row in rows)
    while lower + 1 < upper:
        mid = (lower + upper) // 2
        moves = _sweep(rows, (mid,) * (len(rows) - 1))
        if all(next(moves, None) is not None for _ in range(count)):
            upper = mid
        else:
            lower = mid
    return upper
