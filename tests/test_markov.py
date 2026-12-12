import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import numpy as np
from engine.markov import valid, forecast, stationary, simulate
from states import DEFAULT


def test_chain():
    P = np.array(DEFAULT) / 100
    assert valid(DEFAULT) and not valid([[50, 40, 0]] * 3)
    pi = stationary(P)
    assert np.allclose(pi @ P, pi) and np.isclose(pi.sum(), 1)
    assert np.allclose(forecast(P, 0, 1)[1], P[0])
    assert simulate(P, 0, 10, 50).shape == (50, 11)
