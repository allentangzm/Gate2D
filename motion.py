"""Offline planar open-loop execution. Units: inputs in 0.20 m ticks, errors in cm.

A 46 x 23 cm footprint is conservatively enclosed in a disk. Contact means the
swept disk touches a closed 30 cm axis-aligned square, not a planning buffer.
A detected contact flags the trial; it does not alter the modeled endpoint.
"""
import math
import numpy as np

UNIT = 0.20
HALF_BOX = 0.15
BODY = math.hypot(0.23, 0.115)
RHO = 0.75


def _contact(x, y, centres):
    """Continuous segment–box separation, all legs and trials in parallel.

    x, y are (waypoints, trials) in metres. For disjoint segments and squares,
    a closest pair includes an endpoint of the segment or a square vertex.
    Test intersections separately using the three possible separating axes.
    """
    if not len(centres):
        return np.zeros(x.shape[1], dtype=bool)
    h = HALF_BOX
    r2 = BODY**2 + 1e-14   # round-off allowance for exact tangency
    # Axes: leg (or waypoint), trial, box
    px = x[:, :, None] - centres[:, 0]
    py = y[:, :, None] - centres[:, 1]
    near = np.maximum(abs(px)-h, 0)**2 + np.maximum(abs(py)-h, 0)**2 <= r2
    result = near.any(axis=(0, 2))

    dx, dy = np.diff(x, axis=0)[:, :, None], np.diff(y, axis=0)[:, :, None]
    a, b = px[:-1], py[:-1]
    cross = a*dy - b*dx
    intersects = ((abs(a + dx/2) <= h + abs(dx)/2) &
                  (abs(b + dy/2) <= h + abs(dy)/2) &
                  (abs(cross) <= h*(abs(dx) + abs(dy))))
    result |= intersects.any(axis=(0, 2))

    # Interior projections of box vertices onto segments. For projections
    # outside the segment the endpoint tests already give the decision.
    length2 = dx*dx + dy*dy
    for sx, sy in ((-h, -h), (-h, h), (h, -h), (h, h)):
        along = (sx-a)*dx + (sy-b)*dy
        area = cross - sx*dy + sy*dx
        close = ((length2 > 0) & (along >= 0) & (along <= length2) &
                 (area*area <= r2*length2))
        result |= close.any(axis=(0, 2))
    return result


def simulate(path, boxes, seed, n=256, turn_deg=3.0, mode='reference',
             *, prealigned=False):
    """Return (endpoint errors in cm, contact flags) for n open-loop trials.

    Supply a solved path from (0,0) with consecutive collinear legs merged.
    Use the same integer seed and n across methods on the same scene. Each
    leg index receives matched innovations, even when a turn is skipped.
    Reference: 2% distance SD, 1 degree setup SD and turn_deg SD at each
    actual turn. Start facing +x unless prealigned=True (Day 4 replay).
    'bias' adds +1 degree at every commanded turn, left or right.
    'correlated' gives distance errors correlation 0.75, same marginal SD.
    All perturbations are Gaussian; heading error accumulates, no feedback.
    """
    if mode not in ('reference', 'bias', 'correlated'):
        raise ValueError('Unknown error model')
    if turn_deg < 0 or n < 1:
        raise ValueError('Require n >= 1 and nonnegative turn SD')
    points = np.asarray(path, dtype=float)
    if points.ndim != 2 or points.shape[1] != 2 or len(points) < 2 or points[0].any():
        raise ValueError('Expected a solved route from (0,0)')
    legs = np.diff(points, axis=0)
    if np.any(legs[:, 0] <= 0):
        raise ValueError('All legs must advance in x')
    k = len(legs)
    turns = np.empty(k, dtype=bool)
    turns[0] = not prealigned and legs[0, 1] != 0
    turns[1:] = legs[:-1, 0]*legs[1:, 1] != legs[:-1, 1]*legs[1:, 0]
    if not turns[1:].all():
        raise ValueError('Merge straight continuations before simulation')

    # Preserve Day 4 draw order: scale 0, scale 1, setup, turn 1.
    # Next: startup turn, shared scale, then pairs for additional legs.
    z = np.random.default_rng(seed).standard_normal((6+2*max(0, k-2), n))
    distance = z[([0, 1] + list(range(6, len(z), 2)))[:k]]
    angle = z[([4, 3] + list(range(7, len(z), 2)))[:k]]
    if mode == 'correlated':
        distance = math.sqrt(RHO)*z[5] + math.sqrt(1-RHO)*distance
    turn_error = turns[:, None] * (turn_deg*angle + float(mode == 'bias'))
    heading = np.deg2rad(z[2] + np.cumsum(turn_error, axis=0))
    # Rotate each nominal vector by its accumulated heading error.
    nominal = (legs[:, 0] + 1j*legs[:, 1])[:, None]*UNIT
    step = nominal * (1 + 0.02*distance) * np.exp(1j*heading)
    track = np.zeros((k+1, n), dtype=complex)
    np.cumsum(step, axis=0, out=track[1:])
    err_cm = 100*abs(track[-1] - complex(*points[-1])*UNIT)
    bump = _contact(track.real, track.imag, np.asarray(boxes, dtype=float)*UNIT)
    return err_cm, bump


def self_check():
    """Check pre-aligned historic replay and contacts missed by point sampling."""
    for mid, expected in [((2, 2), 7.4737), ((6, 0), 4.9608)]:
        errors, hits = simulate([(0,0), mid, (8,2)], [], 41027, n=4000,
                                prealigned=True)
        assert abs(np.sqrt(np.mean(errors**2)) - expected) < 0.0001
        assert not hits.any()
    # Sweep across a square; detect exact tangency but not a 0.1 mm miss.
    h = HALF_BOX + BODY
    x = np.array([[-1., -1., -1.], [1., 1., 1.]])
    y = np.array([[0., h, h + .0001]]*2)
    assert _contact(x, y, np.array([[0., 0.]])).tolist() == [True, True, False]
    # A corner of the expanded bounding box lies outside the rounded envelope.
    x = np.array([[.39], [.40]])
    y = np.array([[.40], [.39]])
    assert not _contact(x, y, np.array([[0., 0.]])).any()


if __name__ == '__main__':
    self_check()
    print('Day 4 replay and continuous geometry checks passed.')
