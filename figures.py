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
