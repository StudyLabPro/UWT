from pathlib import Path

import numpy as np
import pytest

from uwt_modeling.anchor_budget import choose, predict, read_site, score, select


def geometry():
    return np.array([[0., 0., 0.], [10., 0., 0.], [0., 10., 0.], [1., 1., 2.],
                     [1., 2., 0.], [2., 1., 0.], [3., 3., 0.], [2., 2., -3.]])


@pytest.mark.parametrize("z", [-1., 1., 0.])
@pytest.mark.parametrize("side", [-1., 1.])
def test_exact_reflection(z, side):
    layout = geometry()
    layout[7, 2] *= side
    point = np.array([1.5, 2., z])
    samples = np.repeat(np.linalg.norm(layout[:7] - point, axis=1)[:, None], 10, axis=1)
    case = score(layout, samples, point)
    assert case["unique_exact"] == {"extra": True, "repeat": z == 0.}
    assert case["error_m"]["extra"] < 1e-6
    if z:
        assert case["error_m"]["repeat"] > .001


def test_planar_probe_retains_ambiguity():
    layout = geometry()
    layout[3, 2] = 0.
    point = np.array([2., 1., 1.])
    readings = np.repeat(np.linalg.norm(layout[:7] - point, axis=1)[:, None], 10, axis=1)
    guesses, unique = predict(layout, readings)
    assert not unique["extra"] and not unique["repeat"]
    assert guesses["extra"] == pytest.approx(guesses["repeat"])


def test_blind_budget_and_invalid_ranges():
    layout = geometry()
    assert choose(layout)[:2] == ([0, 1, 2], 3)
    samples = np.arange(1., 71.).reshape(7, 10)
    before = predict(layout, samples)
    assert before[0]["extra_median"] == np.median(np.r_[1:6, 11:16, 21:26, 31:36])
    assert before[0]["repeat_median"] == np.median(np.r_[1:11, 11:16, 21:26])
    samples[1:, 5:] += 100
    samples[4:] *= 10
    samples[5, 7] = np.nan
    assert before == predict(layout, samples)
    with pytest.raises(ValueError):
        predict(layout, np.zeros((7, 10)))
    with pytest.raises(ValueError):
        predict(layout, np.ones((8, 10)))
    with pytest.raises(ValueError):
        choose(np.zeros_like(layout))


def test_predeclared_positions_are_order_invariant():
    names = [f"data_set/raw_data/environment{i}/data/{j}/ch1_A1.csv"
             for i in range(4) for j in range(20)]
    assert len(select(names)) == 48
    assert select(names) == select(names[::-1])
    with pytest.raises(ValueError):
        select(names[:30])


def test_short_block_is_not_imputed(tmp_path: Path):
    (tmp_path / "ch1_A1.csv").write_text("v1.1\na,b,c,d,e,f,g,h,NLOS,RANGE,FP_INDEX\n1.0\n")
    with pytest.raises(ValueError, match="missing block"):
        read_site(tmp_path)


@pytest.mark.parametrize("label", ["", "RANGE,"])
def test_zenodo_header_variants(tmp_path, label):
    header = "v1.1\nTAG_ID,ANCHOR_ID,X_TAG,Y_TAG,Z_TAG,X_ANCHOR,Y_ANCHOR,Z_ANCHOR,NLOS,"
    for index in range(1, 9):
        row = f"1,2,1,2,3,0,0,{index},LOS,2.15,753\n"
        (tmp_path / f"ch1_A{index}.csv").write_text(header + label + "FP_INDEX\n" + row * 10)
    _, blocks, _ = read_site(tmp_path)
    assert np.all(blocks == 2.15)
