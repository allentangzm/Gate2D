"""Reproduce signed means and late marker RMSE in degrees."""
import argparse
import csv
from pathlib import Path
from statistics import mean
from math import sqrt, isfinite

HERE = Path(__file__).resolve().parent
COMMANDS = (10, -10, 45, -45, 90, -90)


def load():
    groups = {c: [] for c in COMMANDS}
    with (HERE / 'measurements.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    expected = ['P30_R1' if i == 30 else f'P{i}' for i in range(16, 46)]
    if [r['id'] for r in rows] != expected:
        raise ValueError('Unexpected trial list')
    for i, row in enumerate(rows):
        group = groups[int(row['command_deg'])]
        angles = tuple(float(row[k]) for k in ('hold_deg', 'early_deg', 'late_deg'))
        if len(group) != i // 6 or not all(map(isfinite, angles)):
            raise ValueError(row['id'])
        group.append(angles)
    return groups


def table(groups):
    print('| Command | Hold | Early | Late | Late RMSE |')
    print('|---:|---:|---:|---:|---:|')
    for c, values in groups.items():
        h, e, l = map(mean, zip(*values))
        rmse = sqrt(mean((v[2] - c)**2 for v in values))
        print(f'| {c:+d} | {h:.2f} | {e:.2f} | {l:.2f} | {rmse:.2f} |')


def figures(groups):
    import matplotlib.pyplot as plt
    from matplotlib.lines import Line2D
    blue, orange, ink = '#006F83', '#C04B1B', '#172F46'
    plt.rcParams.update({'text.color': ink, 'axes.labelcolor': ink,
                         'xtick.color': ink, 'ytick.color': ink, 'font.size': 11})
    for key, title, label, series in [
        ('error', 'Late marker deviation from command', 'Degrees beyond target',
         [('Late video', blue, lambda c,h,e,l: (l-c)*(1 if c>0 else -1))]),
        ('hold', 'Marker rotation during the standing hold', 'Late minus early (°)',
         [('Change along turn direction', blue, lambda c,h,e,l: (l-e)*(1 if c>0 else -1))]),
        ('comparison', 'Onboard and video estimates by direction', 'Degrees beyond target',
         [('Onboard hold', orange, lambda c,h,e,l: (h-c)*(1 if c>0 else -1)),
          ('Late video', blue, lambda c,h,e,l: (l-c)*(1 if c>0 else -1))])]:
        fig, ax = plt.subplots(figsize=(9, 4.6))
        fig.subplots_adjust(left=.10, right=.98, bottom=.20, top=.78)
        fig.text(.07,.90,title,fontsize=17,weight='bold')
        fig.text(.07,.825,'D1   /   5 trials per condition   •   Dots show trials, bars show means',fontsize=10)
        ax.spines[:].set_visible(False)
        ax.grid(axis='y',color='#DFE6EA',zorder=0)
        ax.axhline(0,color=ink,lw=1)
        for j,(name,color,fn) in enumerate(series):
            for i,c in enumerate(groups):
                y = [fn(c,*v) for v in groups[c]]
                x = i + .32*(j-(len(series)-1)/2)
                ax.scatter([x+.052*(k-2) for k in range(5)],y,color=color,s=31,zorder=3)
                ax.hlines(mean(y),x-.14,x+.14,color=color,lw=3,zorder=4)
        ax.set_xticks(range(6),[f'{"Left" if c>0 else "Right"} {abs(c)}°' for c in groups])
        ax.set_ylabel(label)
        ax.set_xlim(-.55,5.55)
        ax.margins(y=.14)
        if len(series)>1:
            fig.legend([Line2D([],[],color=s[1],lw=3) for s in series],
                       [s[0] for s in series],loc='lower center',ncol=2,frameon=False)
        else:
            fig.text(.10,.045,'Positive values indicate more rotation in the commanded direction.',fontsize=10)
        fig.savefig(HERE / 'figures' / (key+'.png'),dpi=240)
        plt.close(fig)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--figures', action='store_true')
    args = parser.parse_args()
    data = load()
    table(data)
    if args.figures:
        figures(data)
