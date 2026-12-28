"""马道一线下行。时间为影片秒数，水位为米，体积为立方米。

用模型的近似库容曲线计算水量，采用稳定循环的起始池水位。
四段等长只为展示。工况、来源及近似范围见 references/过闸水位依据.md。
"""
from math import hypot, isfinite, pi, sqrt

UP, DN = 62.10, 35.00
STAGES = [
    (35.0, 40.0, '一级省水池'),
    (40.0, 45.0, '二级省水池'),
    (45.0, 50.0, '三级省水池'),
    (50.0, 55.0, '下游引航道'),
]
# Per exchange at both filling and emptying. Illustrative, not an operating preset.
RESIDUAL = 0.30

# The static water polygon extends 340 m between the two parallel mitres.
# Below the upstream sill, the wedge over that sill does not store water.
SILL = 49.8
_GATE_OFFSET = -0.96 * hypot(17.35, 7.5) / 17.35
_X_UP_MEAN = -164 + _GATE_OFFSET - (7.5 + 0.35 * 7.5 / 17.35) / 2
AREA_HIGH = (176 + 164) * 34
AREA_LOW = AREA_HIGH - (-163.9 - _X_UP_MEAN) * 34

# Major displacements from locks.py and machinery.py, per bank. Small
# reinforcements, chamber niches and bevels are ignored. Pool II has one
# sloping bank, so storage in that basin is quadratic rather than linear.
AREA_1 = (276 * 51.5 - 2 * 17 * 21 - 32 * pi * 0.785**2
          - 24 * 1.41 * 1.64 - 4 * 1.22 * 7.30 - 2 * pi * 0.33**2)
AREA_2_BASE = 372 * 41 - 23 * 19 - 42 * 1.27 * 1.53
AREA_2_GRADIENT = 372 * 1.5
AREA_3 = 276 * 49.5 - 553 * pi * 0.75**2
FLOORS = (48.65, 43.60, 38.55)
BASES = (AREA_1, AREA_2_BASE, AREA_3)
GRADIENTS = (0., AREA_2_GRADIENT, 0.)


def _chamber(z):
    """Storage above the downstream datum, with the sill dry below 49.8 m."""
    return AREA_LOW * (z - DN) + (AREA_HIGH - AREA_LOW) * max(z - SILL, 0.)


def _pool(i, z):
    """Relative storage. Only differences within the operating band are used."""
    h = z - FLOORS[i]
    return h * (BASES[i] + 0.5 * GRADIENTS[i] * h)


def _pool_z(i, v):
    # Stable positive root of v = A h + B h²/2, including B=0.
    a = BASES[i]
    return FLOORS[i] + 2 * v / (a + sqrt(a*a + 2 * GRADIENTS[i] * v))


def _exchange(chamber, pond, i, down):
    """Solve for a common final volume, leaving the specified head difference."""
    delta = RESIDUAL if down else -RESIDUAL
    lo, hi = sorted((chamber, pond + delta))
    total = _chamber(chamber) + _pool(i, pond)
    for _ in range(54):
        mid = (lo + hi) * 0.5
        if _chamber(mid) + _pool(i, mid - delta) < total:
            lo = mid
        else:
            hi = mid
    z = (lo + hi) * 0.5
    return z, z - delta


def _cycle():
    # The end of an ascent supplies the initial pool levels for the next descent.
    # The old static poses are merely the first guesses for this fixed point.
    ponds = [51.1, 47.4, 40.0]
    for _ in range(128):
        states = [(UP, *ponds)]
        chamber = UP
        for i in (0, 1, 2):
            chamber, ponds[i] = _exchange(chamber, ponds[i], i, True)
            states.append((chamber, *ponds))
        states.append((DN, *ponds))
        chamber = DN
        for i in (2, 1, 0):
            chamber, ponds[i] = _exchange(chamber, ponds[i], i, False)
        if max(abs(a-b) for a, b in zip(ponds, states[0][1:])) < 1e-11:
            return tuple(states)
    raise ArithmeticError('过闸示意水量收支未收敛')


CHECKPOINTS = _cycle()


def levels(seconds):
    """Return (闸室, 一级高池, 二级中池, 三级低池) water elevations in metres."""
    t = float(seconds)
    if not isfinite(t):
        raise ValueError('时间须为有限秒数')
    for i, (start, end, _) in enumerate(STAGES):
        before, after = CHECKPOINTS[i:i+2]
        if t <= start:
            return before
        if t < end:
            u = (t - start) / (end - start)
            w = u*u*(3. - 2.*u)
            h = before[0] + (after[0] - before[0]) * w
            ponds = list(before[1:])
            if i < 3:
                released = _chamber(before[0]) - _chamber(h)
                ponds[i] = _pool_z(i, _pool(i, ponds[i]) + released)
            return h, *ponds
    return CHECKPOINTS[-1]


def volumes(seconds):
    """Cumulative volumes sent to pools I, II, III and the lower reach."""
    h, *ponds = levels(seconds)
    stored = tuple(_pool(i, z) - _pool(i, CHECKPOINTS[0][i+1])
                   for i, z in enumerate(ponds))
    released = max(0., _chamber(CHECKPOINTS[-2][0]) - _chamber(h))
    return *stored, released


def check():
    """Test every frame of the 90-second example and the four boundaries."""
    prev = levels(0)
    worst = 0.
    for f in range(2701):
        t = f / 30.
        cur = levels(t)
        assert DN <= cur[0] <= prev[0] <= UP
        assert all(x <= y for x, y in zip(prev[1:], cur[1:]))
        assert 49.15 <= cur[1] <= 57.75 and 43.6 < cur[2] < 52.60
        assert 39.55 < cur[3] <= 45.85 < 46.34 < 46.85
        moved = _chamber(UP) - _chamber(cur[0])
        worst = max(worst, abs(moved - sum(volumes(t))))
        for i, (start, end, _) in enumerate(STAGES[:3]):
            assert start < t <= end or cur[i+1] == prev[i+1]
            if start <= t <= end:
                assert cur[0] >= cur[i+1] + RESIDUAL - 1e-10
        prev = cur
    assert worst < 1e-6
    assert levels(0) == levels(35) and levels(55) == levels(90)
    assert all(abs(CHECKPOINTS[i+1][0] - CHECKPOINTS[i+1][i+1] - RESIDUAL) < 1e-9
               for i in range(3))
    return worst


if __name__ == '__main__':
    print('各段终点水位及累计水量')
    for t in (35, 40, 45, 50, 55):
        print(t, tuple(round(x, 4) for x in levels(t)),
              tuple(round(x, 2) for x in volumes(t)))
    print('守恒最大绝对误差 (m³)', check())
    print('本例暂存比例', sum(volumes(55)[:3]) / sum(volumes(55)))

