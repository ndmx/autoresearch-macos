"""Plot measured training/held-out loss curves from the completed scale run."""
import json
from pathlib import Path
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
report=json.loads((ROOT/'docs/records/story-scale-result.json').read_text())
run=ROOT/'runs'/report['run']
fig,axes=plt.subplots(1,2,figsize=(11,4.5),sharey=True)
colors={42:'#1859a9',43:'#ab4b11'}
for ax,arm,title in zip(axes,('small','large'),('1,071 training stories','50,000 training stories')):
    for seed in (42,43):
        logs=[json.loads(line) for line in (run/f'{arm}-{seed}/metrics.jsonl').open()]
        values=np.array([r['loss'] for r in logs]);window=32
        avg=np.convolve(values,np.ones(window)/window,mode='valid')
        ax.plot(np.array([r['tokens'] for r in logs])[window-1:]/1e6,avg,color=colors[seed],alpha=.75,label=f'Training, seed {seed}')
        result=report['results'][f'{arm}-{seed}']['checkpoints']
        ax.plot([result[k]['tokens']/1e6 for k in ('256','1024')],[result[k]['losses']['new_stories'] for k in ('256','1024')],color=colors[seed],linestyle='--',marker='o',linewidth=2,label=f'Held-out, seed {seed}')
    ax.set_title(title,fontweight='bold');ax.set_xlabel('Training tokens (millions)');ax.grid(alpha=.18);ax.set_xlim(0,8.65);ax.set_ylim(bottom=0)
    ax.legend(fontsize=8,frameon=False)
axes[0].set_ylabel('Token loss (lower is better)')
fig.suptitle('Same 19.66M model and training budget; different story corpora',fontsize=13)
fig.text(.5,.015,'Training: 32-step rolling mean, context 2048. Held-out: fixed 65,536-token stream, context 512.\nCorpus size, source coverage and filtering vary together. Lines between checkpoints are visual guides.',ha='center',fontsize=8,color='#444444')
fig.tight_layout(rect=(0,.09,1,.93))
path=ROOT/'docs/records/story-scale-loss.png';fig.savefig(path,dpi=180);print(path)
