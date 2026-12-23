"""Show the spread of the decision bar for the distinct B inputs."""
from pathlib import Path
import csv
import math
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import data_graphs as g

OUT = Path(__file__).resolve().parents[1]/"results/t1241/replay"


def draw(rows):
    svg = g.Svg(1100)
    palette = [g.SERIES[0],g.SERIES[1],g.SERIES[2],g.SERIES[-1]]
    shapes = ("circle","diamond","square","cross")
    svg.text(30,33,"How often does B clear the threshold?",22,g.INK,weight="bold")
    svg.text(30,57,"Each batch uses 20 shuffles. The long run uses 1,000. Identical IT2a inputs are grouped.",13)
    for i,(x,description) in enumerate(zip([39,344,650,836],[
            "Batch median and 5th–95th percentiles","Long-run bar and 90% bootstrap interval",
            "Observed count X","Original 20-draw bar"])):
        g.marker(svg,shapes[i],x,88,palette[i],description)
        svg.text(x+13,92,description,12,g.INK)
    left,top,width,height = 90,129,932,360
    fields = ("batch50","long95","X","original_bar")
    all_y = [float(r[k]) for r in rows for k in (*fields,"boot05","boot95","batch05","batch95")]
    lo,hi = 5*math.floor((min(all_y)-3)/5),5*math.ceil((max(all_y)+5)/5)
    # Leave room for the seven distinct layouts.
    x,y = g.axes(svg,left,top,width,height,(-.5,6.5),(lo,hi),
                 "Reading and layout","Repeated three-word windows (count)",lambda t:"",lambda t:f"{t:g}")
    g.better_hint(svg,left,top,width,height,"right",label="higher")
    svg.line(left,top+height+52,left+width,top+height+52,g.GRID)
    series = {i:{} for i in range(4)}
    for j,r in enumerate(rows):
        for i,k in enumerate(fields):
            series[i][j,i] = (x(j)+(-31,-10,11,32)[i], y(float(r[k])))
    plotted = g.dodge_markers(series)
    for j,r in enumerate(rows):
        for i,(a,b) in enumerate([("batch05","batch95"),("boot05","boot95")]):
            px = plotted[i][j,i][0]
            start,end = y(float(r[a])),y(float(r[b]))
            svg.line(px,start,px,end,palette[i],3)
            for py in (start,end):
                svg.line(px-6,py,px+6,py,palette[i],2)
        for i,k in enumerate(fields):
            px,py = plotted[i][j,i]
            g.marker(svg,shapes[i],px,py,palette[i],f"{r['reading']} {r['variant']} {k} = {r[k]}")
        name = ["ZL V0","ZL V1","ZL V2","ZL V3","ZL V4","IT V0, V1","IT V2–V4"][j]
        svg.text(x(j),top+height+17,name,12,g.INK,anchor="middle",weight="bold")
        svg.text(x(j),top+height+74,f"{r['wins']}/25",16,g.INK,anchor="middle",weight="bold",tabular=True)
        svg.text(x(j),top+height+92,r["label"],11,anchor="middle")
    svg.text(left-6,top+height+74,"X above",11,g.INK,anchor="end")
    svg.text(left-6,top+height+90,"batch bar",11,g.INK,anchor="end")
    for j in (1,4):
        px,py = plotted[3][j,3]
        g.callout(svg,px,py,rows[j]["original_bar"],dx=20,dy=-22)
    svg.text(30,620,"V0 original    ·    V1 second choices    ·    V2 question barriers    ·    V3 all barriers    ·    V4 second choices and question barriers",12)
    h = g.footnote(svg,["T790 null at 6fe42275","T813 layouts at 46f9d4c6"],
                   (OUT/"machine.txt").read_text().strip(),
                   ["Each batch changes the estimated tail. Shared seeds and identical layouts give dependent comparisons."],
                   640,"https://github.com/nmoinvaz/voynich-log/issues/419")
    return svg.finish(h)


if __name__=="__main__":
    with (OUT/"cells.csv").open() as handle:
        all_rows = list(csv.DictReader(handle))
    data = [r for r in all_rows if r["cell"]=="B"]
    chosen = [r for rd in ("ZL3b","IT2a") for r in data
              if r["reading"]==rd and (rd=="ZL3b" or r["variant"] in ("V0","V2"))]
    if len(chosen)!=7:
        raise ValueError("distinct layouts")
    writer = csv.DictWriter(sys.stdout,list(data[0]),lineterminator="\n")
    writer.writeheader()
    writer.writerows(data)
    (OUT/"spread.svg").write_text(draw(chosen))
    table = ["# Thresholds in every cell", "",
             "X is the observed number of repeated windows. Original uses the T813 seed.",
             "Long is the 95th percentile over 1,000 shuffles. Its interval comes from 2,000 bootstrap samples.",
             "The batch columns are percentiles of the 25 short-run bars. Wins count strict exceedances.", ""]
    for cell in ("B","A","pooled"):
        table += ["## "+cell, "",
                  "| Input | Reading | X | Original | Long | 90% interval | Batch p5 | Median | Batch p95 | Wins | Share | Label |",
                  "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|"]
        for r in all_rows:
            if r["cell"]!=cell:
                continue
            values = [r[k] for k in ("variant","reading","X","original_bar","long95")]
            values.append(r["boot05"]+"–"+r["boot95"])
            values.extend(r[k] for k in ("batch05","batch50","batch95","wins"))
            values.extend([f"{float(r['share']):.0%}",r["label"] or "—"])
            table.append("| "+" | ".join(values)+" |")
        table.append("")
    (OUT/"tables.md").write_text("\n".join(table))
