"""Combine braking reliability and draft-year audit (spec item 1).

1. Test-retest: WRs with 2+ valid CURL_ROUTE_RIGHT attempts (ICC(3,1) on first two attempts).
2. Alternate forms: generic peak 0.4 s braking in other WR deceleration drills vs curl braking.
3. Draft year: one-way ANOVA and Kruskal-Wallis of curl braking and launch across 2023/2024/2025.
"""
from collections import defaultdict
from datetime import datetime
import numpy as np
from scipy import stats
from traits import curl_attempt

ALT_DRILLS = ['COMEBACK_ROUTE_RIGHT', 'SPEED_OUT_ROUTE_LEFT', 'SHORT_SHUTTLE', 'THREE_CONE_DRILL']


def icc31(x, y):
    """Two-way mixed, consistency, single measure ICC(3,1) for two sessions."""
    data = np.column_stack([x, y])
    n, k = data.shape
    grand = data.mean()
    ss_rows = k * ((data.mean(axis=1) - grand) ** 2).sum()
    ss_cols = n * ((data.mean(axis=0) - grand) ** 2).sum()
    ss_err = ((data - grand) ** 2).sum() - ss_rows - ss_cols
    ms_rows = ss_rows / (n - 1)
    ms_err = ss_err / ((n - 1) * (k - 1))
    return float((ms_rows - ms_err) / (ms_rows + (k - 1) * ms_err))


def generic_braking(frames):
    """Largest 0.4 s speed loss anywhere in a uniformly sampled trace (yards/s^2)."""
    t, s = zip(*sorted(frames))
    if len(s) < 6 or any((b - a).total_seconds() != .1 for a, b in zip(t, t[1:])):
        return None
    s = np.array(s)
    if not np.isfinite(s).all():
        return None
    return float(-min((s[4:] - s[:-4]) / .4))


def corr(a, b):
    a, b = np.asarray(a), np.asarray(b)
    if len(a) < 4:
        return dict(n=int(len(a)), pearson=None, spearman=None, spearman_p=None)
    rho, p = stats.spearmanr(a, b)
    return dict(n=int(len(a)), pearson=float(np.corrcoef(a, b)[0, 1]), spearman=float(rho), spearman_p=float(p))


def audit(rows, traits):
    wr = {r['nfl_id']: r['draft_year'] for r in rows('players') if r['nfl_position'] == 'WR'}
    traces = defaultdict(list)
    for r in rows('combine_tracking'):
        if r['entity_type'] != 'PLAYER' or wr.get(r['nfl_id']) != r['draft_year']:
            continue
        if r['drill_name'] == 'CURL_ROUTE_RIGHT' or r['drill_name'] in ALT_DRILLS:
            traces[r['drill_name'], r['nfl_id'], r['event_id'], r['attempt']].append(
                (datetime.fromisoformat(r['time']), float(r['s'])))

    # 1. Test-retest on curl attempts, in time order.
    curl = defaultdict(list)
    generic = defaultdict(lambda: defaultdict(list))
    for (drill, pid, _, _), frames in sorted(traces.items(), key=lambda kv: min(kv[1])[0]):
        if drill == 'CURL_ROUTE_RIGHT':
            reason, values = curl_attempt(frames)
            if not reason:
                curl[pid].append(values[0])
        g = generic_braking(frames)
        if g is not None:
            generic[drill][pid].append(g)
    repeat = [v[:2] for v in curl.values() if len(v) >= 2]
    retest = dict(n_wr=len(repeat), wr_with_curl=len(curl))
    if len(repeat) >= 3:
        a, b = np.array(repeat).T
        retest.update(icc=icc31(a, b), pearson=float(np.corrcoef(a, b)[0, 1]),
                      mean_abs_diff=float(np.mean(np.abs(a - b))),
                      sem=float(np.std(a - b, ddof=1) / np.sqrt(2)))

    # 2. Alternate forms against each WR's curl braking (the trait used in build.py).
    alt = {}
    for drill in ['CURL_ROUTE_RIGHT'] + ALT_DRILLS:
        pairs = [(traits[p]['braking'], np.median(v)) for p, v in generic[drill].items() if p in traits]
        alt[drill] = corr(*zip(*pairs)) if pairs else corr([], [])

    # 3. Draft-year artifact check.
    years = {}
    for metric in ('braking', 'launch'):
        groups = defaultdict(list)
        for p, t in traits.items():
            groups[wr[p]].append(t[metric])
        keys = sorted(groups)
        f, pf = stats.f_oneway(*(groups[k] for k in keys))
        h, ph = stats.kruskal(*(groups[k] for k in keys))
        years[metric] = dict(anova_f=float(f), anova_p=float(pf), kruskal_h=float(h), kruskal_p=float(ph),
                             by_year={k: dict(n=len(groups[k]), mean=float(np.mean(groups[k])),
                                              median=float(np.median(groups[k])),
                                              sd=float(np.std(groups[k], ddof=1))) for k in keys})
    return dict(retest=retest, alternate_forms=alt, draft_year=years)
