from build import rows, np, defaultdict
split={r['nfl_id']:float(r['forty'])-float(r['ten_yd_split']) for r in rows('combine_results') if 'NA' not in (r['forty'],r['ten_yd_split'])}
runs=defaultdict(list)
for r in rows('combine_tracking'):
    if r['drill_name']=='FORTY_YARD_DASH' and r['entity_type']=='PLAYER' and r['nfl_id'] in split:
        runs[r['nfl_id'],r['event_id'],r['attempt']].append((r['time'],float(r['s']),float(r['x'])))
distance=[]
for (pid,_,_),v in runs.items():
    time,s,x=zip(*sorted(v))
    if abs(x[0]-10)>.75 or max(x)<49: continue
    t=np.arange(len(s))*.1
    start=np.interp(20,x,t)
    if start+split[pid]>t[-1]:continue
    grid=np.linspace(start,start+split[pid],101)
    distance.append(np.trapezoid(np.interp(grid,t,s),grid))
print(len(runs),len(distance),np.percentile(distance,[25,50,75]))
