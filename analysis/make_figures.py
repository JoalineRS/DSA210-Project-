"""Generate static plots for the GitHub README from derived data."""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#b9c5c1','axes.labelcolor':'#294a4e','xtick.color':'#536c6b','ytick.color':'#536c6b','text.color':'#142c32','figure.facecolor':'white','axes.facecolor':'white'})
prices=pd.read_csv(R/'prices.csv')
colors={'TUR':'#b55e37','AGO':'#167a77'}
fig,axs=plt.subplots(1,2,figsize=(11,4.2),sharey=True)
for ax,metric in zip(axs,['Headline','Food']):
 for country in ['TUR','AGO']:
  x=prices[(prices.country==country)&(prices.metric==metric)]
  y=[100]+x.price_index_june22.tolist()
  ax.plot(range(13),y,color=colors[country],linewidth=2.5,marker='o',markersize=3,label='Türkiye' if country=='TUR' else 'Angola')
  ax.annotate(f'{y[-1]:.1f}',(12,y[-1]),xytext=(5,-1),textcoords='offset points',color=colors[country],weight='bold')
 ax.set_xlim(-.25,13.1);ax.set_ylim(98,160);ax.set_title(metric+' CPI',loc='left',fontweight='bold');ax.set_xticks([0,3,6,9,12],['Jun 22','Sep 22','Dec 22','Mar 23','Jun 23']);ax.grid(axis='y',alpha=.22);ax.set_axisbelow(True)
axs[0].set_ylabel('Price index (June 2022 = 100)');axs[0].legend(frameon=False,loc='upper left')
fig.suptitle('Prices rose faster in Türkiye over the study year',x=.08,ha='left',fontweight='bold',fontsize=16)
fig.tight_layout(rect=(0,0,1,.92));fig.savefig(R/'price_comparison.png',dpi=160,bbox_inches='tight');plt.close(fig)
m=pd.read_csv(R/'monthly_attention.csv');m=m[m.region=='Türkiye'];tur=prices[(prices.country=='TUR')&(prices.metric=='Headline')]
fig,axs=plt.subplots(2,1,figsize=(10,6),sharex=True)
for ax,y,c,label in [(axs[0],tur.mom_pct,'#167a77','Headline CPI (month-on-month %)'),(axs[1],m.economic_pct,'#b55e37','Broad economic trend share (%)')]:
 ax.plot(range(12),y,color=c,marker='o',linewidth=2.4,markersize=4);ax.set_ylabel(label);ax.set_ylim(bottom=0);ax.grid(axis='y',alpha=.25);ax.axvspan(9.5,10.5,color='#e6c97e',alpha=.22)
axs[1].set_xticks(range(12),['Jul 22','Aug','Sep','Oct','Nov','Dec','Jan 23','Feb','Mar','Apr','May','Jun'])
fig.suptitle('Online attention and monthly inflation did not move together reliably',fontsize=15,weight='bold',x=.08,ha='left')
fig.text(.08,.91,'National monthly data · Separate scales · May shaded (election month)',fontsize=10,color='#536c6b')
fig.tight_layout(rect=(0,0,1,.88));fig.savefig(R/'attention_alignment.png',dpi=160,bbox_inches='tight');plt.close(fig)
# The category display makes clear that broad attention and strict price labels are different.
import numpy as np
w=pd.read_csv(R/'election_windows.csv')
w=w[w.region=='Türkiye']
fig,axs=plt.subplots(1,2,figsize=(11.6,4.6))
names=['Pre-round 1','Election period','Post-round 2']
x=np.arange(3); width=.25
for i,(key,label,col) in enumerate([
 ('economic_pct','Broad economic','#b55e37'),('distinct_pct','Distinct broad names','#167a77'),('strict_pct','Strict price','#234961')]):
 vals=w[key]
 bars=axs[0].bar(x+(i-1)*width,vals,width,label=label,color=col)
 axs[0].bar_label(bars,fmt='%.2f',fontsize=8,padding=3)
for i,(key,label,col) in enumerate([
 ('currency_pct','Currency','#167a77'),('prices_pct','Prices / pay hikes','#b55e37'),('income_pct','Income / employment','#234961')]):
 vals=w[key]
 bars=axs[1].bar(x+(i-1)*width,vals,width,label=label,color=col)
 axs[1].bar_label(bars,fmt='%.2f',fontsize=8,padding=3)
for ax,title in zip(axs,['Broad visibility vs strict prices','Main economic categories']):
 ax.set_xticks(x,names);ax.set_ylim(0,2.5);ax.set_ylabel('Average daily share (%)')
 ax.set_title(title,loc='left',fontweight='bold');ax.legend(frameon=False,fontsize=9,loc='upper left')
 ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
fig.suptitle('Currency and general price terms showed the largest increases',x=.06,ha='left',fontsize=15,fontweight='bold')
fig.text(.06,.90,'Türkiye · May 1–June 10, 2023 · Categories can overlap',fontsize=10,color='#536c6b')
fig.tight_layout(rect=(0,0,1,.86));fig.savefig(R/'election_attention.png',dpi=160,bbox_inches='tight');plt.close(fig)
