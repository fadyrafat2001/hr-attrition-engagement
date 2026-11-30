"""Attrition and engagement for the 300 employees on payroll at 2025-01-01, recomputed from Synthetic_Inputs.xlsx.

Same cleaning rules as Queries.pq: swap hire/leave dates where hire is after leave, treat engagement 99 as missing.
"""
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
matplotlib.rcParams["svg.fonttype"] = "none"
matplotlib.rcParams["svg.hashsalt"] = "fixed"
import matplotlib.pyplot as plt

ROOT = Path(__file__).parent
SRC = ROOT / "Synthetic_Inputs.xlsx"
IMG = ROOT / "images"
IMG.mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#1f4e79", "#e08a1e", "#9aa5b1"


def clean(ax, title, ylabel=""):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.set_ylabel(ylabel)
    ax.spines[["top", "right"]].set_visible(False)


def save(fig, name):
    fig.tight_layout()
    fig.savefig(IMG / name, format="svg")
    plt.close(fig)

f = pd.read_excel(SRC, sheet_name="FactEmployment")
dep = pd.read_excel(SRC, sheet_name="DimDepartment").set_index("DepartmentKey").DepartmentName
swap = f.LeaveDate.notna() & (f.HireDate > f.LeaveDate)
f.loc[swap, ["HireDate", "LeaveDate"]] = f.loc[swap, ["LeaveDate", "HireDate"]].values
f["EngagementScore"] = f.EngagementScore.mask(f.EngagementScore == 99)
f["Department"] = f.DepartmentKey.map(dep)
f["Location"] = f.LocationKey.map(pd.read_excel(SRC, sheet_name="DimLocation").set_index("LocationKey").City)
f["Left"] = f.LeaveDate.notna()
yrs = (pd.Timestamp("2025-01-01") - pd.to_datetime(f.HireDate)).dt.days / 365.25
f["Tenure"] = pd.cut(yrs, [-100, 1, 3, 100], right=False, labels=["<1y", "1-3y", "3y+"])

assert len(f) == 300 and f.EmployeeID.is_unique and swap.sum() == 3
assert f.Left.sum() == 54 and (f.LeaveType == "Voluntary").sum() == 40
assert f.EngagementScore.notna().sum() == 254
assert round(f[f.Left].EngagementScore.mean(), 2) == 2.67 and round(f[~f.Left].EngagementScore.mean(), 2) == 3.94

print(f"Attrition {f.Left.mean():.1%} (54/300) | voluntary share {40/54:.1%}")


def attr(col):
    g = f.groupby(col, observed=True).agg(Employees=("EmployeeID", "count"), Leavers=("Left", "sum"), Avg_Engagement=("EngagementScore", "mean"))
    g["Attrition_Pct"] = g.Leavers / g.Employees * 100
    return g.round(2)


for c in ["Department", "Tenure", "Location", "LeaveType"]:
    if c == "LeaveType":
        g = f[f.Left].groupby(c).size().to_frame("Leavers")
    else:
        g = attr(c)
    print("\n", g.to_string()); g.to_csv(ROOT / f"attrition_by_{c.lower()}.csv")
f["Perf"] = f.PerformanceRating
print("\nLeavers by performance rating\n", f[f.Left].groupby("Perf").size().to_string())
eng = f.groupby("Left").EngagementScore.agg(["count", "mean"]).round(2); print("\nEngagement by outcome\n", eng.to_string())
f["Band"] = pd.cut(f.EngagementScore, [0, 2, 3, 4, 5], labels=["1-2", "2-3", "3-4", "4-5"])
eb = f.groupby("Band", observed=True).agg(n=("Left", "count"), leavers=("Left", "sum")); eb["Attrition_Pct"] = eb.leavers / eb.n * 100
print("\nAttrition by engagement band (scored employees only)\n", eb.round(1).to_string())

d = attr("Department").sort_values("Attrition_Pct"); t = attr("Tenure")
fig, ax = plt.subplots(1, 2, figsize=(11, 4), gridspec_kw={"width_ratios": [1.5, 1]})
ax[0].barh(d.index, d.Attrition_Pct, color=[ORANGE if v > 18 else BLUE for v in d.Attrition_Pct])
for k, (v, n) in enumerate(zip(d.Attrition_Pct, d.Employees)): ax[0].text(v, k, f" {v:.1f}% (n={int(n)})", va="center", fontsize=9)
ax[0].axvline(18, color="black", lw=0.8, ls="--"); ax[0].set_xlim(0, 45); clean(ax[0], "Attrition % by department (dashed = overall 18.0%)")
ax[1].bar(t.index.astype(str), t.Attrition_Pct, color=BLUE)
for k, v in enumerate(t.Attrition_Pct): ax[1].text(k, v, f"{v:.1f}%", ha="center", va="bottom", fontsize=9)
clean(ax[1], "Attrition % by tenure band")
save(fig, "attrition_by_department_tenure.svg")

fig, ax = plt.subplots(figsize=(6, 3.8))
vals = [f[~f.Left].EngagementScore.mean(), f[f.Left].EngagementScore.mean()]
ax.bar(["Stayers", "Leavers"], vals, color=[BLUE, ORANGE])
for k, v in enumerate(vals): ax.text(k, v, f"{v:.2f}", ha="center", va="bottom")
ax.set_ylim(0, 5); clean(ax, "Average engagement score (1-5)")
save(fig, "engagement_leavers_vs_stayers.svg")
print("\nAll checks passed.")
