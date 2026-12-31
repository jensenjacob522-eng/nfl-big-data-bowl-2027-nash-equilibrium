import json
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap

root=Path(__file__).parent
out=root/'figures'
out.mkdir(exist_ok=True)
data=json.loads((root/'results.json').read_text())['groups']['All eligible plays']
ink='#122f40'
gray='#475c6b'
plt.rcParams.update({'font.family':'DejaVu Sans','text.color':ink,'xtick.color':ink,'ytick.color':ink,'font.size':12})
def num(x):
    return f'{x:+.3f}'.replace('-','−')
def ci(row):
    return '['+', '.join(map(num,row['ci']))+']'
def heading(fig,title,sub):
    fig.text(.035,.92,title,weight='bold',fontsize=21)
    fig.text(.035,.855,sub,color=gray,fontsize=12)
def save(fig,name):
    fig.savefig(out/(name+'.png'),dpi=320,facecolor='white')
    plt.close(fig)

fig,axes=plt.subplots(1,2,figsize=(14,6.4))
fig.subplots_adjust(left=.101,right=.98,top=.68,bottom=.16,wspace=.31)
heading(fig,'Where the equilibrium changes','Offensive EPA per play   /   2023–2025 regular season   /   71 matched receivers')
colors=LinearSegmentedColormap.from_list('epa',['#f0a572','#f4f6f5','#6ec5bf'])
for ax,tier in zip(axes,['High','Low']):
    v=data['views']['braking '+tier]
    sol=v['solution']
    ax.set(xlim=(0,2),ylim=(2,0))
    ax.axis('off')
    ax.set_title(f"{tier} braking   ·   {v['receivers']} WRs",fontsize=16,weight='bold',pad=40)
    for j,label in enumerate(['Man','Zone']):
        ax.text(j+.5,-.06,label,ha='center',weight='bold')
    for j,label in enumerate(['Motion','Stationary']):
        ax.text(-.035,j+.5,label,ha='right',va='center',weight='bold')
    for i,c in enumerate(v['cells']):
        x,y=i%2,i//2
        corner=(1-y,1-x)==(sol['p'][0],sol['q'][0])
        ax.add_patch(Rectangle((x+.015,y+.02),.97,.96,facecolor=colors(.5+c['mean']/.5),edgecolor=ink if corner else 'none',lw=3))
        for dy,text,size in [(.32,num(c['mean']),22),(.56,ci(c),12),(.76,f"n = {c['n']:,}",12)]:
            ax.text(x+.5,y+dy,text,ha='center',va='center',fontsize=size,weight='bold' if size==22 else 'normal')
fig.text(.035,.061,'Dark outlines mark Nash equilibria. Brackets show 95% game bootstrap intervals. Orange indicates negative EPA and teal positive EPA.',color=gray)
save(fig,'payoff_matrix_heatmaps')

fig,ax=plt.subplots(figsize=(13,5.6))
fig.subplots_adjust(left=.285,right=.68,top=.77,bottom=.24)
heading(fig,'Neither split clearly separates equilibrium values','Difference in equilibrium EPA per play   /   2,000 paired game bootstrap resamples')
ax.axvline(0,color=ink,lw=1.3,ls='--')
ax.set(xlim=(-.38,.31),ylim=(-.55,2.55),yticks=[],xlabel='EPA per play')
ax.spines[:].set_visible(False)
ax.tick_params(length=0,pad=8)
ax.grid(axis='x',alpha=.18)
for y,k,title,color in [(2,'braking','High − low braking','#00766f'),(1,'forty','Faster − slower 40','#325597'),(0,'contrast','Paired difference¹','#943e21')]:
    c=data['comparison'][k]
    ax.plot(c['ci'],[y,y],lw=4,c=color,solid_capstyle='round')
    ax.scatter(c['delta'],y,s=140,color=color,edgecolor='white',zorder=3)
    ax.text(-.47,y,title,transform=ax.get_yaxis_transform(),weight='bold',va='center',fontsize=13)
    ax.text(1.045,y,num(c['delta'])+'   '+ci(c),transform=ax.get_yaxis_transform(),va='center',fontsize=13,weight='bold')
fig.text(.035,.048,'¹ Absolute braking gap minus absolute 40 gap. Points show estimates and lines show 95% percentile intervals.',color=gray)
save(fig,'bootstrap_contrasts')

# Robustness figures (spec item 3). Read aggregates only from robustness.json.
robust=json.loads((root/'robustness.json').read_text())
rel,sens=robust['reliability'],robust['sensitivity']

fig,axes=plt.subplots(1,2,figsize=(14,6.2))
fig.subplots_adjust(left=.08,right=.97,top=.7,bottom=.17,wspace=.42)
heading(fig,'Curl braking shifts by draft year and only partly transfers',
        f"WR curl braking by draft class (mean ± SD)   /   alternate-drill agreement   /   {rel['retest']['n_wr']} WRs had two valid curls")
ax=axes[0]
years=rel['draft_year']['braking']
for i,(y,v) in enumerate(sorted(years['by_year'].items())):
    ax.errorbar(i,v['mean'],yerr=v['sd'],fmt='o',color='#00766f',ms=11,capsize=8,lw=2.5)
    ax.text(i,v['mean']+v['sd']+.08,f"{v['mean']:.2f}\nn = {v['n']}",ha='center',va='bottom',fontsize=12)
ax.set(xticks=range(len(years['by_year'])),xticklabels=sorted(years['by_year']),xlim=(-.6,2.6),ylabel='Peak braking (yards/s²)',ylim=(5.6,8.4))
ax.set_title(f"Draft year ANOVA p = {years['anova_p']:.4f}",fontsize=14,weight='bold',loc='left')
ax=axes[1]
alt=[(k,v) for k,v in rel['alternate_forms'].items() if k!='CURL_ROUTE_RIGHT']
labels={'COMEBACK_ROUTE_RIGHT':'Comeback route','SPEED_OUT_ROUTE_LEFT':'Speed out route','SHORT_SHUTTLE':'Short shuttle','THREE_CONE_DRILL':'Three cone'}
for i,(k,v) in enumerate(alt):
    ax.barh(i,v['spearman'],color='#325597' if v['spearman_p']<.05 else '#9aa9c4',height=.6)
    ax.text(max(v['spearman'],0)+.02,i,f"ρ = {v['spearman']:+.2f}   n = {v['n']}".replace('-','−'),va='center',fontsize=12)
ax.set(yticks=range(len(alt)),yticklabels=[labels[k] for k,_ in alt],xlim=(-.3,.85),xlabel='Spearman ρ with curl braking')
ax.invert_yaxis(); ax.axvline(0,color=ink,lw=1)
ax.set_title('Peak 0.4 s braking in other drills',fontsize=14,weight='bold',loc='left')
for a in axes: a.spines[['top','right']].set_visible(False)
fig.text(.035,.045,'Dark bars have p < 0.05. Too few repeat curls exist for a test-retest ICC.',color=gray)
save(fig,'braking_reliability')

fig,axes=plt.subplots(1,2,figsize=(14,6.4),sharey=True)
fig.subplots_adjust(left=.25,right=.97,top=.72,bottom=.16,wspace=.08)
heading(fig,'Adjusted and clustered versions shrink the braking contrasts','High minus low braking   /   point estimates with 95% intervals   /   all eligible plays')
reg=sens['regression']
pc=sens['player_cluster']
specs=[('Unadjusted, game bootstrap',sens['unadjusted']['delta'],sens['unadjusted']['delta_ci'],sens['unadjusted']['motion_man_gap'],None),
       ('Receiver cluster bootstrap',sens['unadjusted']['delta'],pc['delta'],sens['unadjusted']['motion_man_gap'],pc['motion_man_gap']),
       ('Mixed model, (1 | WR)',None,None,reg['mixed']['motion_man_gap'],reg['mixed']['motion_man_ci']),
       ('OLS, WR + game clusters',None,None,reg['ols_twoway']['motion_man_gap'],reg['ols_twoway']['motion_man_ci']),
       ('Context adjusted',sens['context_adjusted']['delta'],sens['context_adjusted']['delta_ci'],sens['context_adjusted']['motion_man_gap'],None),
       ('Within draft year tiers',sens['within_year_tiers']['delta'],sens['within_year_tiers']['delta_ci'],sens['within_year_tiers']['motion_man_gap'],None),
       ('Targeted plays only',sens['targeted']['delta'],sens['targeted']['delta_ci'],sens['targeted']['motion_man_gap'],None)]
for ax,title,col in [(axes[0],'Equilibrium value gap',(1,2)),(axes[1],'Motion vs man cell gap',(3,4))]:
    ax.axvline(0,color=ink,lw=1.2,ls='--')
    for y,s in enumerate(specs):
        est,lo_hi=s[col[0]],s[col[1]]
        if est is None: continue
        if lo_hi: ax.plot(lo_hi,[y,y],lw=4,c='#00766f',solid_capstyle='round')
        ax.scatter(est,y,s=110,color='#943e21' if y==0 else '#00766f',edgecolor='white',zorder=3)
    ax.set_title(title,fontsize=14,weight='bold',loc='left')
    ax.spines[['top','right','left']].set_visible(False); ax.tick_params(axis='y',length=0)
    ax.grid(axis='x',alpha=.18); ax.set_xlabel('EPA per play')
axes[0].set(yticks=range(len(specs)),yticklabels=[s[0] for s in specs],ylim=(len(specs)-.5,-.5))
fig.text(.035,.045,'Regression rows estimate only the cell gap. Cell gap intervals come from the model or receiver bootstrap where shown.',color=gray)
save(fig,'robustness_sensitivity')
