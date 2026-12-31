import csv
import json
from collections import defaultdict, Counter
from traits import extract
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parent
KAGGLE = next((p.parent for p in Path('/kaggle/input').rglob('players.csv')), None) if Path('/kaggle/input').exists() else None
DATA = KAGGLE if KAGGLE is not None else Path.home() / 'Downloads/nfl-big-data-bowl-2027/nfl-big-data-bowl-2027'
COVER = ['MAN_COVERAGE', 'ZONE_COVERAGE']
MOVE = ['TRUE', 'FALSE']


def rows(name):
    with (DATA / (name + '.csv')).open(newline='') as stream:
        yield from csv.DictReader(stream)


def sample(usage, context=None):
    games = {r['game_id']: (r['home_team_abbr'], r['visitor_team_abbr'])
             for r in rows('games') if r['season_type']=='REG'}
    receivers = defaultdict(list)
    for r in rows('player_play'):
        if r['lined_up_position'] == 'WR' and r['team_abbr'] == r['possession_team']:
            receivers[r['game_id'], r['play_id']].append(r)
    for (game, play), group in receivers.items():
        if len(group) != 1 or game not in games:
            continue
        r = group[0]
        m, c = r['in_motion_at_ball_snap'], r['team_coverage_man_zone']
        if (r['pass_result'] not in ('C','I','IN','S','R') or r['play_nullified_by_penalty'] != 'N' or r['route_ran'] in ('', 'NA')
                or m not in MOVE or c not in COVER or r['expected_points_added'] in ('', 'NA')):
            continue
        offense = r['team_abbr']
        home, away = games[game]
        assert offense in (home, away)
        defense = away if offense == home else home
        if offense == 'LA':
            offense = 'LAR'
        if defense == 'LA':
            defense = 'LAR'
        distance = int(r['yards_to_go'])
        band = '1–3' if distance <= 3 else '4–6' if distance <= 6 else '7+'
        down = r['down']
        label = ['1st','2nd','3rd','4th'][int(down)-1]
        buckets = ['All eligible plays',label+' down',label+' & '+band]
        if down in ('3','4'):
            buckets.append('3rd & 4th')
        u = usage[r['nfl_id']]
        u['motion_plays'] += int(m=='TRUE')
        u['targets'] += int(r['target']=='TRUE')
        u['known_targets'] += int(r['target'] in ('TRUE','FALSE'))
        if context is not None:
            side, number = r['yardline_side'], int(r['yardline_number'])
            home_score, away_score = int(r['pre_snap_home_score']), int(r['pre_snap_visitor_score'])
            context.append(dict(down=int(down), yards_to_go=distance,
                                yards_to_goal=100-number if side == r['possession_team'] else number,
                                score_diff=(home_score-away_score)*(1 if r['team_abbr'] == home else -1),
                                target=r['target'] == 'TRUE'))
        yield buckets, game, 2*MOVE.index(m)+COVER.index(c), float(r['expected_points_added']), offense, defense, r['nfl_id']


def solve(a, b, c, d):
    # Maximize the lower envelope of two lines, then minimize the upper envelope.
    delta = a - b - c + d
    def optimize(x, y, z, w, sign):
        candidates = [0., 1.]
        if delta:
            cross = (w - z) / delta
            if 0 < cross < 1:
                candidates.append(cross)
        scores = [min(sign*(t*x+(1-t)*z), sign*(t*y+(1-t)*w)) for t in candidates]
        best = max(scores)
        opts = [t for t, score in zip(candidates, scores) if abs(score-best)<1e-10]
        return [min(opts), max(opts)], sign*best
    p, v = optimize(a,b,c,d,1)
    q, loss = optimize(a,c,b,d,-1)
    assert abs(v-loss)<1e-8
    return dict(p=p, q=q, value=v)


def summarize(plays, index, weights):
    games = {}
    teams = defaultdict(lambda: [0,0,0,0])
    team_wrs = defaultdict(set)
    for game, cell, epa, off, defense, pid in plays:
        if game not in games:
            games[game] = np.zeros(8)
        games[game][cell] += 1
        games[game][4+cell] += epa
        teams[off][0] += int(cell < 2)
        teams[off][1] += 1
        team_wrs[off].add(pid)
        teams[defense][2] += int(cell % 2 == 0)
        teams[defense][3] += 1
    data = np.zeros((len(index),8))
    for game, stats in games.items():
        data[index[game]] = stats
    total = data.sum(axis=0)
    means = [float(total[i+4]/total[i]) if total[i] else None for i in range(4)]
    boot = weights @ data
    cells = []
    for i, mean in enumerate(means):
        valid = boot[:,i] > 0
        ci = np.percentile(boot[valid,i+4]/boot[valid,i], [2.5,97.5]).tolist() if mean is not None else None
        cells.append(dict(n=int(total[i]), mean=mean, ci=ci, valid=int(valid.sum()), games=int((data[:,i]>0).sum())))
    outcomes = Counter()
    values = np.full(len(boot),np.nan)
    for j,draw in enumerate(boot):
        if min(draw[:4]) == 0:
            continue
        sol = solve(*(draw[4:]/draw[:4]))
        values[j] = sol['value']
        p, q = sol['p'][0], sol['q'][0]
        outcomes[str(int(2*(1-p)+(1-q))) if p in (0,1) and q in (0,1) else 'mixed'] += 1
    solution = solve(*means) if None not in means else None
    gap = None
    if solution:
        a,b,c,d = means
        p = float(total[:2].sum()/total[:4].sum())
        q = float((total[0]+total[2])/total[:4].sum())
        v = solution['value']
        gap = dict(motion=p,man=q,offense=max(0,v-min(p*a+(1-p)*c,p*b+(1-p)*d)),
                   defense=max(0,max(q*a+(1-q)*b,q*c+(1-q)*d)-v))
    return values, dict(exploitability=gap,receivers=len({r[-1] for r in plays}), outcomes=outcomes, cells=cells, teams=teams, team_wrs={t:len(s) for t,s in team_wrs.items()}, games=len(games), solution=solution)


def interval(draws):
    valid = draws[np.isfinite(draws)]
    return dict(valid=len(valid), ci=np.percentile(valid,[2.5,97.5]).tolist() if len(valid) else None)


def analyze(records, traits, rng):
    index = {g:i for i,g in enumerate(sorted({r[0] for r in records}))}
    # Common draws preserve correlations between the two competing splits.
    n = len(index)
    weights = rng.multinomial(n, np.full(n,1/n),size=2000).astype(float)
    views = {'All matched':summarize(records,index,weights)[1]}
    comparisons = {}
    paired = {}
    for metric in ('braking','forty'):
        values = []
        estimates = []
        for tier in ('High','Low'):
            key = metric+' '+tier
            selected = [r for r in records if traits[r[-1]][metric+'_tier']==tier]
            draws, result = summarize(selected,index,weights)
            views[key] = result
            values.append(draws)
            estimates.append(result['solution']['value'] if result['solution'] else None)
        paired[metric] = values[0]-values[1]
        comparisons[metric] = dict(delta=estimates[0]-estimates[1] if None not in estimates else None,
                                   **interval(paired[metric]))
    comparisons['contrast'] = interval(abs(paired['braking'])-abs(paired['forty']))
    x,y = (comparisons[k]['delta'] for k in ('braking','forty'))
    comparisons['contrast']['delta'] = abs(x)-abs(y) if None not in (x,y) else None
    return dict(views=views,comparison=comparisons)


def main():
    traits,audit = extract(rows)
    usage = defaultdict(Counter)
    context = []
    plays = list(sample(usage, context))
    counts = Counter(r[-1] for r in plays)
    matched = {pid for pid in counts if pid in traits and traits[pid]['forty'] is not None}
    audit.update(regular_plays=len(plays),matched_wr=len(matched),matched_plays=sum(counts[p] for p in matched))
    for metric in ('braking','forty'):
        cut = float(np.median([traits[p][metric] for p in matched]))
        audit[metric] = cut
        for pid in matched:
            x = traits[pid][metric]
            high = x>=cut if metric=='braking' else x<=cut
            traits[pid][metric+'_tier'] = 'High' if high else 'Low'
    with (ROOT/'wr_traits.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=['nfl_id','attempts','braking','launch','forty','braking_tier','forty_tier','eligible_plays','approach_speed','motion_plays','targets','known_targets'])
        writer.writeheader()
        for pid in sorted(traits):
            writer.writerow(dict(nfl_id=pid,eligible_plays=counts[pid],**traits[pid],**usage[pid]))
    groups = defaultdict(list)
    for buckets,*record in plays:
        if record[-1] in matched:
            for key in buckets:
                groups[key].append(record)
    rng = np.random.default_rng(2027)
    output = {key:analyze(groups[key],traits,rng) for key in sorted(groups)}
    print(audit)
    payload = json.dumps(dict(audit=audit,groups=output),allow_nan=False)
    (ROOT/'results.json').write_text(payload)
    # Robustness checks (reliability, draft year, clustering, context, targets) go to a separate file
    # so the results.json schema used by dashboard.html and check.js stays unchanged.
    from reliability import audit as reliability_audit
    from sensitivity import run as sensitivity_run
    matched_plays = [(record, ctx) for (buckets, *record), ctx in zip(plays, context) if record[-1] in matched]
    robust = dict(reliability=reliability_audit(rows, traits), sensitivity=sensitivity_run(rows, matched_plays, traits, output))
    robust_json = json.dumps(robust, indent=1, allow_nan=False)
    (ROOT/'robustness.json').write_text(robust_json)
    if (ROOT/'template.html').exists():
        (ROOT/'dashboard.html').write_text((ROOT/'template.html').read_text().replace('__DATA__',payload).replace('__ROBUST__',robust_json))


if __name__ == '__main__':
    main()
