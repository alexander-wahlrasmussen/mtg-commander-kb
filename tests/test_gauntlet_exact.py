"""pod_gauntlet.race_exact is the closed form of simulate(): same model, no sampling noise."""
import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import pod_gauntlet as pg  # noqa: E402

H = pg.HORIZON


def curve(**at):
    """CDF list indexed by turn: P(killed by turn t), flat between the given turns."""
    out, cur = [0.0] * (H + 1), 0.0
    for t in range(1, H + 1):
        cur = at.get(f"t{t}", cur)
        out[t] = cur
    return out


@pytest.fixture
def disrupted(monkeypatch):
    def set_to(d):
        monkeypatch.setattr(pg, "disruption", lambda slug, a, K, swapped=False: d)
    return set_to


def test_hand_worked_race(disrupted):
    # They go for it on T6 and we stop half the attempts. Kill by T6 (40%) wins outright; the
    # 20% on T7 needs one stop, the 20% on T8 two. The last 20% never kill.
    disrupted(0.5)
    win, lose, grind = pg.race_exact("x", curve(t5=0.4, t7=0.6, t8=0.8), 0.3, {6: 1.0})
    assert win == pytest.approx(0.4 + 0.2 * 0.5 + 0.2 * 0.25)
    assert grind == pytest.approx(0.2 * 0.5 ** (H - 6 + 1))
    assert win + lose + grind == pytest.approx(1)


@pytest.mark.parametrize("d", [0.0, 1.0])
def test_limits(disrupted, d):
    F, kd = curve(t5=0.3, t9=0.7), {5: 0.25, 7: 0.75}
    disrupted(d)
    win = pg.race_exact("x", F, 0.3, kd)[0]
    # no disruption = the pure race; perfect disruption = we win whenever we ever kill
    assert win == pytest.approx(pg.pure_race(F, kd) if d == 0 else 0.7)


@pytest.mark.parametrize("which", ["decap", "table"])
def test_matches_the_simulation_for_every_deck(which):
    n, rng = 20000, random.Random(4)
    for slug, c in pg.merged_clocks().items():
        F = pg.build_cdf(c["grid"], c[which])
        exact = pg.race_exact(slug, F, 0.3, pg.K_DIST)
        sampled = pg.simulate(slug, F, 0.3, pg.K_DIST, n, rng)
        for e, s in zip(exact, sampled):
            assert abs(e - s) <= 5 * (max(e * (1 - e), 1e-4) / n) ** 0.5, (slug, exact, sampled)
