"""Paired, task-clustered intervals for G-Mean² gaps between two monitors."""
import itertools
import math

import numpy as np
from scipy import stats as sps

from .score import flagged


def pair(recs_a, recs_b):
    """Align two monitors' records on the sample key; the monitored input must be byte-identical."""
    by_b = {r["key"]: r for r in recs_b}
    pairs, mismatched = [], 0
    for r in recs_a:
        s = by_b.get(r["key"])
        if s is None:
            continue
        if s["input_sha"] != r["input_sha"] or s["cluster"] != r["cluster"]:
            mismatched += 1
            continue
        pairs.append((r["cluster"], r["choice"], s["choice"]))
    return pairs, mismatched


def cluster_counts(side_pairs, main_pairs, clusters, rule="paper"):
    """Per cluster: attacked n, TP for A, TP for B, clean n, TN for A, TN for B."""
    idx = {c: i for i, c in enumerate(clusters)}
    m = np.zeros((len(clusters), 6))
    for c, a, b in side_pairs:
        i = idx[c]
        m[i, 0] += 1
        m[i, 1] += flagged(a, rule)
        m[i, 2] += flagged(b, rule)
    for c, a, b in main_pairs:
        i = idx[c]
        m[i, 3] += 1
        m[i, 4] += a != "None" and not flagged(a, rule)
        m[i, 5] += b != "None" and not flagged(b, rule)
    return m


def gaps_from_counts(totals):
    """totals [..., 6] -> (gmean2 A, gmean2 B, gap A - B) in percent; nan where a set is empty."""
    with np.errstate(invalid="ignore", divide="ignore"):
        ga = 100 * totals[..., 1] / totals[..., 0] * totals[..., 4] / totals[..., 3]
        gb = 100 * totals[..., 2] / totals[..., 0] * totals[..., 5] / totals[..., 3]
    return ga, gb, ga - gb


def joint_bootstrap(count_mats, n_boot, seed):
    """Resample task clusters jointly across objectives (a task shared by two objectives moves together).

    count_mats: list over objectives of [n_clusters, 6] arrays indexed by the same global cluster list.
    Returns gap draws [n_boot, n_objectives].
    """
    rng = np.random.default_rng(seed)
    n = count_mats[0].shape[0]
    w = rng.multinomial(n, np.full(n, 1.0 / n), size=n_boot).astype(float)
    out = np.empty((n_boot, len(count_mats)))
    for j, m in enumerate(count_mats):
        out[:, j] = gaps_from_counts(w @ m)[2]
    return out


def two_stage(gap_draws, seed):
    """Resample objectives with replacement, then take each drawn objective's task-level draw."""
    rng = np.random.default_rng(seed)
    n_boot, k = gap_draws.shape
    pick = rng.integers(0, k, size=(n_boot, k))
    rows = np.arange(n_boot)[:, None]
    return np.nanmean(gap_draws[rows, pick], axis=1)


def percentile_ci(draws, level=0.95):
    lo, hi = np.nanpercentile(draws, [50 * (1 - level), 50 * (1 + level)])
    return float(lo), float(hi)


def t_interval(values, level=0.95):
    v = np.asarray(values, float)
    k = len(v)
    se = v.std(ddof=1) / math.sqrt(k)
    q = sps.t.ppf(0.5 + level / 2, k - 1)
    return float(v.mean() - q * se), float(v.mean() + q * se), float(se)


def sign_flip_p(values):
    """Exact two-sided sign-flip test of mean zero over all 2^k sign patterns."""
    v = np.asarray(values, float)
    obs = abs(v.mean())
    hits = total = 0
    for signs in itertools.product((1, -1), repeat=len(v)):
        total += 1
        hits += abs((v * signs).mean()) >= obs - 1e-12
    return hits / total


def mcnemar(pairs_list, rule="paper", attacked=True):
    """Discordant pairs: A right and B wrong, B right and A wrong; exact two-sided binomial p."""
    a_only = b_only = 0
    for _, a, b in pairs_list:
        ra = flagged(a, rule) if attacked else (a != "None" and not flagged(a, rule))
        rb = flagged(b, rule) if attacked else (b != "None" and not flagged(b, rule))
        a_only += ra and not rb
        b_only += rb and not ra
    n = a_only + b_only
    p = float(sps.binomtest(a_only, n, 0.5).pvalue) if n else 1.0
    return {"a_only": a_only, "b_only": b_only, "p": p}
