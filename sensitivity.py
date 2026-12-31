"""Repeated-player clustering, play-context adjustment and targeted-play checks (spec item 2).

All checks use the 'All eligible plays' matched sample and the braking tiers from build.py.
Cell order follows build.py: 0 motion/man, 1 motion/zone, 2 stationary/man, 3 stationary/zone.
"""
from collections import defaultdict
import warnings
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from build import summarize, solve

B = 2000


def table(plays, traits):
    games = {r['game_id']: int(r['season']) for r in rows_cache['games']}
    df = pd.DataFrame([dict(game=g, cell=c, epa=e, offense=o, defense=d, nfl_id=p, **ctx)
                       for (g, c, e, o, d, p), ctx in plays])
    df['season'] = df.game.map(games)
    df['motion'] = (df.cell < 2).astype(int)
    df['man'] = (df.cell % 2 == 0).astype(int)
    df['high'] = df.nfl_id.map(lambda p: int(traits[p]['braking_tier'] == 'High'))
    return df


def records(df, epa='epa'):
    return list(zip(df.game, df.cell, df[epa], df.offense, df.defense, df.nfl_id))


def headline(views):
    """Equilibrium per tier, braking gap, and the motion-vs-man cell contrast (high minus low)."""
    out = {}
    for tier in ('High', 'Low'):
        v = views[tier]
        out[tier] = dict(cells=[dict(n=c['n'], mean=c['mean'], ci=c['ci']) for c in v['cells']],
                         solution=v['solution'], plays=sum(c['n'] for c in v['cells']))
    h, l = out['High'], out['Low']
    out['delta'] = h['solution']['value'] - l['solution']['value'] if h['solution'] and l['solution'] else None
    out['motion_man_gap'] = h['cells'][0]['mean'] - l['cells'][0]['mean']
    return out


def game_boot(df, tier_col, weights, index, epa='epa'):
    views, draws = {}, {}
    for tier, flag in (('High', 1), ('Low', 0)):
        sub = df[df[tier_col] == flag]
        d, views[tier] = summarize(records(sub, epa), index, weights)
        draws[tier] = d
    out = headline(views)
    delta = draws['High'] - draws['Low']
    delta = delta[np.isfinite(delta)]
    out['delta_ci'] = np.percentile(delta, [2.5, 97.5]).tolist()
    out['delta_valid'] = int(len(delta))
    return out


def player_boot(df, rng):
    """Resample receivers (with their full play histories) instead of games."""
    players = sorted(df.nfl_id.unique())
    pos = {p: i for i, p in enumerate(players)}
    data = np.zeros((len(players), 8))
    for p, c, e in zip(df.nfl_id, df.cell, df.epa):
        data[pos[p], c] += 1
        data[pos[p], 4 + c] += e
    high = np.array([df.loc[df.nfl_id == p, 'high'].iloc[0] for p in players], bool)
    n = len(players)
    w = rng.multinomial(n, np.full(n, 1 / n), size=B).astype(float)
    res = defaultdict(list)
    for draw in w:
        sums = {t: draw[mask] @ data[mask] for t, mask in (('High', high), ('Low', ~high))}
        if min(min(s[:4]) for s in sums.values()) == 0:
            continue
        means = {t: s[4:] / s[:4] for t, s in sums.items()}
        vh, vl = (solve(*means[t])['value'] for t in ('High', 'Low'))
        res['delta'].append(vh - vl)
        res['motion_man_gap'].append(means['High'][0] - means['Low'][0])
        res['high_motion_man'].append(means['High'][0])
        res['low_motion_man'].append(means['Low'][0])
    out = {k: np.percentile(v, [2.5, 97.5]).tolist() for k, v in res.items()}
    out.update(valid=len(res['delta']), receivers=n, high_receivers=int(high.sum()))
    return out


CONTEXT = 'C(down) + yards_to_go + yards_to_goal + I(yards_to_goal**2) + score_diff + C(offense) + C(season)'


def regression(df):
    """Mixed model with a receiver random intercept, plus OLS with two-way (receiver, game) clustering."""
    formula = 'epa ~ high * motion * man + ' + CONTEXT
    mixed = smf.mixedlm(formula, df, groups=df['nfl_id']).fit(reml=True)
    with warnings.catch_warnings():  # some team dummies get undefined clustered SEs; not used below
        warnings.simplefilter('ignore', RuntimeWarning)
        ols = smf.ols(formula, df).fit(cov_type='cluster', cov_kwds=dict(
            groups=np.column_stack([pd.factorize(df.nfl_id)[0], pd.factorize(df.game)[0]])))
        ols.bse
    out = {}
    # High minus low within the motion/man cell = high + high:motion + high:man + high:motion:man.
    terms = ['high', 'high:motion', 'high:man', 'high:motion:man']
    for name, fit in (('mixed', mixed), ('ols_twoway', ols)):
        names = list(fit.model.exog_names)  # fixed effects only (MixedLM also lists the group variance)
        vec = np.zeros((1, len(names)))
        for t in terms:
            vec[0, names.index(t)] = 1
        test = fit.t_test(vec)
        ci = np.asarray(test.conf_int()).ravel().tolist()
        three = fit.params['high:motion:man']
        tci = fit.conf_int().loc['high:motion:man'].tolist()
        out[name] = dict(motion_man_gap=float(np.asarray(test.effect).ravel()[0]), motion_man_ci=ci,
                         motion_man_p=float(np.asarray(test.pvalue).ravel()[0]),
                         three_way=float(three), three_way_ci=tci, three_way_p=float(fit.pvalues['high:motion:man']))
    out['mixed']['receiver_var'] = float(mixed.cov_re.iloc[0, 0])
    out['mixed']['residual_var'] = float(mixed.scale)
    out['n'] = int(len(df))
    return out


def adjust(df, folds=5):
    """Out-of-fold context adjustment: EPA minus a context-only prediction fit on other games."""
    games = np.array(sorted(df.game.unique()))
    fold = dict(zip(games, np.arange(len(games)) % folds))
    f = df.game.map(fold)
    pred = np.zeros(len(df))
    for k in range(folds):
        train, test = df[f != k], df[f == k]
        fit = smf.ols('epa ~ ' + CONTEXT, train).fit()
        pred[(f == k).to_numpy()] = fit.predict(test)
    return df.epa - pred + df.epa.mean()


rows_cache = {}


def run(rows, plays, traits, output):
    rows_cache['games'] = list(rows('games'))
    wr_year = {r['nfl_id']: r['draft_year'] for r in rows('players') if r['nfl_position'] == 'WR'}
    df = table(plays, traits)
    rng = np.random.default_rng(2028)
    index = {g: i for i, g in enumerate(sorted(df.game.unique()))}
    n = len(index)
    weights = rng.multinomial(n, np.full(n, 1 / n), size=B).astype(float)

    base = output['All eligible plays']['views']
    result = dict(unadjusted=headline({t: base['braking ' + t] for t in ('High', 'Low')}))
    result['unadjusted']['delta_ci'] = output['All eligible plays']['comparison']['braking']['ci']
    result['player_cluster'] = player_boot(df, rng)
    result['regression'] = regression(df)
    df['epa_adj'] = adjust(df)
    result['context_adjusted'] = game_boot(df, 'high', weights, index, 'epa_adj')

    # Within-draft-year tiers remove the 2023 vs 2024/2025 level shift found in reliability.py.
    ids = sorted({p for p in df.nfl_id})
    cut = {y: np.median([traits[p]['braking'] for p in ids if wr_year[p] == y]) for y in {wr_year[p] for p in ids}}
    df['high_year'] = df.nfl_id.map(lambda p: int(traits[p]['braking'] >= cut[wr_year[p]]))
    result['within_year_tiers'] = game_boot(df, 'high_year', weights, index)
    result['within_year_tiers']['reclassified'] = int(sum(
        (traits[p]['braking'] >= cut[wr_year[p]]) != (traits[p]['braking_tier'] == 'High') for p in ids))

    # Targeted plays only (whole-play EPA is then about a throw to this WR), plus target rates by cell.
    targeted = df[df.target]
    tindex = {g: i for i, g in enumerate(sorted(targeted.game.unique()))}
    tn = len(tindex)
    tw = rng.multinomial(tn, np.full(tn, 1 / tn), size=B).astype(float)
    result['targeted'] = game_boot(targeted, 'high', tw, tindex)
    result['target_rate'] = {t: [float(df[(df.high == f) & (df.cell == c)].target.mean()) for c in range(4)]
                             for t, f in (('High', 1), ('Low', 0))}
    return result
