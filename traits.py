from collections import Counter, defaultdict
from datetime import datetime
import numpy as np


def curl_attempt(frames):
    """Return (exclusion reason, None) or (None, [braking, launch, entry speed]) for one curl trace."""
    t, speed = zip(*sorted(frames))
    if any((b-a).total_seconds()!=.1 for a,b in zip(t,t[1:])) or not np.isfinite(speed).all():
        return 'invalid cadence or speed', None
    s = np.array(speed)
    # First sustained approach, avoiding acceleration after the catch.
    approach = np.flatnonzero(s>=5)
    if not len(approach) or approach[0]<4 or s[0]>2:
        return 'no full approach', None
    start = approach[0]
    end = min(len(s),start+21)
    change = (s[4:]-s[:-4])/.4
    if end-start<5 or min(s[start:end])>3:
        return 'no clear slowdown', None
    braking = -min(change[start:end-4])
    launch = max(change[:start-3])
    i = start + int(np.argmin(change[start:end-4]))
    return None, [braking,launch,s[i]]


def extract(rows):
    wr = {r['nfl_id']:r['draft_year'] for r in rows('players') if r['nfl_position']=='WR'}
    times = {r['nfl_id']:float(r['forty']) for r in rows('combine_results')
             if r['forty'] not in ('NA','') and r['draft_year']==wr.get(r['nfl_id'])}
    drills = defaultdict(set)
    attempts = defaultdict(list)
    for r in rows('combine_tracking'):
        pid = r['nfl_id']
        if r['entity_type']!='PLAYER' or wr.get(pid)!=r['draft_year']:
            continue
        drills[r['drill_name']].add(pid)
        if r['drill_name']=='CURL_ROUTE_RIGHT':
            attempts[pid,r['event_id'],r['attempt']].append((datetime.fromisoformat(r['time']),float(r['s'])))
    valid = defaultdict(list)
    audit = Counter()
    for (pid,_,_), frames in attempts.items():
        reason, values = curl_attempt(frames)
        if reason:
            audit[reason]+=1
        else:
            valid[pid].append(values)
    metrics = {p:dict(braking=float(x),launch=float(y),approach_speed=float(z),forty=times.get(p),attempts=len(valid[p]))
               for p in valid for x,y,z in [np.median(valid[p],axis=0)]}
    return metrics, dict(wr=len(wr),drills={k:len(v) for k,v in drills.items()},
                         attempts=len(attempts),excluded=dict(audit),usable=len(metrics),timed=len(times))
