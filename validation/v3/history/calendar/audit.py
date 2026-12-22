"""Independent route validator and shortest-length oracle for the 7 x 7 grid.

All coordinates are integer pairs in units of 0.20 m. No planning routines
are called. Neither the oracle nor its geometry cache counts as planner work.
"""
from functools import lru_cache
from math import hypot, inf


START = (0, 0)
GRID = frozenset((x, y) for x in range(0, 13, 2) for y in range(-6, 7, 2))


@lru_cache(maxsize=180000)
def _far_enough(a, b, box):
    """Exact integer squared-distance test against (0.55 / 0.20)^2 = 121/16."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    u, v = box[0] - a[0], box[1] - a[1]
    k = dx*u + dy*v
    norm2 = dx*dx + dy*dy
    if k <= 0:
        return 16*(u*u + v*v) >= 121
    if k >= norm2:
        return 16*((u-dx)**2 + (v-dy)**2) >= 121
    return 16*(dx*v - dy*u)**2 >= 121*norm2


def audit(path, goal, boxes):
    """Raise AssertionError on an invalid returned path; nodes may be merged."""
    if not path:
        raise AssertionError("Pass only nonempty paths to audit; use optimal for no-route checks.")
    route = tuple(map(tuple, path))
    obstacles = tuple(map(tuple, boxes))
    if route[0] != START or route[-1] != tuple(goal):
        raise AssertionError(f"Wrong endpoints: {route}")
    heading = (1, 0)
    for a, b in zip(route, route[1:]):
        x, y = b[0]-a[0], b[1]-a[1]
        if b not in GRID or x <= 0:
            raise AssertionError(f"Not a forward grid edge: {a} -> {b}")
        if x*heading[0] + y*heading[1] <= 0:
            raise AssertionError(f"Turn of at least 90 degrees at {a}: {route}")
        for box in obstacles:
            if not _far_enough(a, b, box):
                raise AssertionError(f"Clearance violation: {a} -> {b} near {box}")
        heading = x, y
    return True


@lru_cache(maxsize=100)
def _graph(goal, near):
    """Construct a forward DAG in increasing x. Other nodes at goal x are dead ends."""
    nodes = [START] + sorted(p for p in GRID if 0 < p[0] < goal[0]) + [goal]
    edges = []
    for i, a in enumerate(nodes):
        outgoing = []
        for j in range(i+1, len(nodes)):
            b = nodes[j]
            x, y = b[0]-a[0], b[1]-a[1]
            if x > 0 and (not near or (x == 2 and abs(y) <= 2)):
                outgoing.append((j, b, x, y, hypot(x, y)))
        edges.append((a, outgoing))
    return edges


def optimal(goal, boxes, near=False):
    """Minimum path length in metres, or infinity. near=True means three-neighbor steps.

    Each incoming edge has one label: the least cost of reaching that node
    through that edge. Once all its predecessors have been processed, scan
    labels from cheapest to dearest for the first admissible heading. This
    computes the exact optimum on the finite DAG, without heuristic search.
    """
    goal = tuple(goal)
    if goal not in GRID or goal[0] <= 0:
        raise ValueError("Expected a goal on a later grid row")
    obstacles = tuple(map(tuple, boxes))
    graph = _graph(goal, near)
    labels = [[] for _ in graph]
    labels[0].append((0., 1, 0))
    for i, (a, outgoing) in enumerate(graph):
        incoming = labels[i]
        if not incoming:
            continue
        incoming.sort()
        for j, b, x, y, length in outgoing:
            for cost, dx, dy in incoming:
                if x*dx + y*dy > 0:
                    if all(_far_enough(a, b, c) for c in obstacles):
                        labels[j].append((cost+length, x, y))
                    break
    return min((entry[0] for entry in labels[-1]), default=inf) * 0.20


if __name__ == "__main__":
    g = (12, 2)
    B, C, D = [(6, 1)], [(4, 3), (8, -1)], [(6, -4), (6, 0), (6, 4)]
    audit([START, (4, 4), (6, 4), g], g, B)
    audit([START, (2, -2), (10, 4), g], g, C)
    assert round(optimal(g, B), 4) == 2.7963
    assert round(optimal(g, C), 4) == 3.1314
    assert optimal(g, C, near=True) == inf
    assert optimal(g, D) == inf
    for invalid, boxes in [([START, g], B), ([START, (2, 2), (4, 0), g], [])]:
        try:
            audit(invalid, g, boxes)
        except AssertionError:
            continue
        raise AssertionError(f"Unexpectedly accepted {invalid}")
    print("Independent geometry and shortest-path checks passed: layouts B, C, D")
