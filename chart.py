"""Render the four transfer-date groups from the October 2026 aggregate."""
from pathlib import Path
import json
import matplotlib.pyplot as plt

root = Path(__file__).resolve().parent
data = json.loads((root / 'october-2026.json').read_text())
months = data['additions_by_transfer_month']
groups = [
    ('Before 2026', sum(v for k, v in months.items() if k < '2026-01')),
    ('January–August 2026', sum(v for k, v in months.items() if '2026-01' <= k < '2026-09')),
    ('September 2026', months['2026-09']),
    ('October 2026', months['2026-10']),
]
assert sum(value for _, value in groups) == data['added']
fig, ax = plt.subplots(figsize=(9, 4.1))
fig.subplots_adjust(top=.74, bottom=.22, left=.23, right=.93)
fig.text(.04,.92,'When did the sales added in October take place?',fontsize=20,weight='bold')
fig.text(.04,.84,'England and Wales  •  90,316 additions to the October 2026 release',fontsize=12)
bars = ax.barh([k for k, _ in groups], [v for _, v in groups],height=.63,
               color=['#a5b1bd', '#a5b1bd', '#a5b1bd', '#17677c'])
ax.invert_yaxis()
for bar, (_, value) in zip(bars,groups):
    ax.text(value+350, bar.get_y()+bar.get_height()/2, f'{value:,}', va='center', fontsize=11)
ax.set_xlim(0,34000)
ax.set_xticks([0,10000,20000,30000],['0','10,000','20,000','30,000'])
ax.set_axisbelow(True)
ax.grid(axis='x',color='#e2e6e8')
ax.spines[:].set_visible(False)
ax.tick_params(axis='both',length=0,pad=5)
fig.text(.04,.055,'Source: HM Land Registry, Price Paid Data. Changes and deletions excluded.',fontsize=10,color='#454e55')
fig.savefig(root/'transfer-months.png',dpi=150)
