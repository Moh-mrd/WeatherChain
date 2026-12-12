"""First-order Markov chain: the next state depends only on the current one."""
import numpy as np


def valid(percent):
    """True if every value is in 0..100 and every row sums to 100."""
    M = np.asarray(percent, dtype=float)
    return bool(np.all((M >= 0) & (M <= 100)) and np.allclose(M.sum(axis=1), 100, atol=.01, rtol=0))


def forecast(P, start, days):
    d = [np.eye(len(P))[start]]
    for _ in range(days):
        d.append(d[-1] @ P)
    return np.array(d)


def stationary(P):
    n = len(P)
    A = np.vstack([P.T - np.eye(n), np.ones(n)])
    return np.linalg.lstsq(A, np.r_[np.zeros(n), 1], rcond=None)[0]


def simulate(P, start, days, paths, seed=1):
    g = np.random.default_rng(seed)
    out = np.full((paths, days + 1), start)
    cdf = P.cumsum(axis=1)
    for t in range(1, days + 1):
        out[:, t] = np.minimum((g.random(paths)[:, None] > cdf[out[:, t - 1]]).sum(axis=1), len(P) - 1)
    return out
