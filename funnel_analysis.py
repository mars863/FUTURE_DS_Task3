"""
Bank Marketing Lead-to-Customer Funnel Analysis
=================================================
Dataset : UCI Bank Marketing (Portuguese bank telemarketing campaigns)
Files   : bank-additional-full.csv (primary, 41,188 leads, 2008-2010, w/ macro-econ features)
          bank-full.csv            (secondary/legacy campaign, 45,211 leads, no macro-econ features)
          bank-additional.csv      (10% stratified sample of bank-additional-full.csv)

Funnel framing
--------------
Stage 1 - CONTACTED : every lead the bank's call center dialed (all rows)
Stage 2 - ENGAGED    : the lead picked up and had a substantive conversation
                       (call duration >= 60 seconds)
Stage 3 - CONVERTED  : the lead subscribed to the term deposit (y == 'yes')

"Channel"   = contact method (cellular vs. landline telephone)
"Campaign"  = calendar month the contact occurred in
"Lead quality" = outcome of any prior campaign contact (poutcome) and
                 how many times the lead was previously contacted (previous)

Outputs
-------
- /home/claude/charts/*.png   (funnel, channel, campaign, lead-quality, drop-off charts)
- /home/claude/kpis.json      (all headline numbers, consumed by the docx report builder)
"""

import json
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick

plt.rcParams["font.family"] = "DejaVu Sans"
CHARTS = os.path.join(os.path.dirname(__file__), "charts")
os.makedirs(CHARTS, exist_ok=True)
ACCENT = "#2E5395"
ACCENT2 = "#5B9BD5"
GOOD = "#2E9E5B"
BAD = "#C0392B"
NEUTRAL = "#8899AA"

# ---------------------------------------------------------------------------
# 1. LOAD + CLEAN
# ---------------------------------------------------------------------------
def load_clean(path):
    df = pd.read_csv(path, sep=";")
    df.columns = [c.strip().strip('"') for c in df.columns]
    for c in df.select_dtypes(include="object").columns:
        df[c] = df[c].str.strip().str.strip('"')
    df = df.drop_duplicates()
    return df

# Prefer canonical container paths, but fall back to local files in the repo/workdir
script_dir = os.path.dirname(__file__)
primary_path_candidates = [
    "/mnt/user-data/uploads/bank-additional-full.csv",
    os.path.join(script_dir, "bank-additional-full.csv"),
    os.path.join(script_dir, "bank-additional.csv"),
]
legacy_path_candidates = [
    "/mnt/user-data/uploads/bank-full.csv",
    os.path.join(script_dir, "bank-full.csv"),
]

def choose_existing(path_list):
    for p in path_list:
        if os.path.exists(p):
            return p
    return path_list[0]

primary = load_clean(choose_existing(primary_path_candidates))
legacy = load_clean(choose_existing(legacy_path_candidates))

# Funnel flags
primary["engaged"] = primary["duration"] >= 60
primary["converted"] = primary["y"] == "yes"
legacy["engaged"] = legacy["duration"] >= 60
legacy["converted"] = legacy["y"] == "yes"

MONTH_ORDER = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]

# ---------------------------------------------------------------------------
# 2. HEADLINE FUNNEL (primary dataset)
# ---------------------------------------------------------------------------
n_contacted = len(primary)
n_engaged = int(primary["engaged"].sum())
n_converted = int(primary["converted"].sum())

contact_to_engaged = n_engaged / n_contacted * 100
engaged_to_converted = n_converted / n_engaged * 100
overall_conversion = n_converted / n_contacted * 100

kpis = {
    "n_contacted": n_contacted,
    "n_engaged": n_engaged,
    "n_converted": n_converted,
    "contact_to_engaged_pct": round(contact_to_engaged, 1),
    "engaged_to_converted_pct": round(engaged_to_converted, 1),
    "overall_conversion_pct": round(overall_conversion, 2),
    "drop_off_stage1_pct": round(100 - contact_to_engaged, 1),
    "drop_off_stage2_pct": round(100 - engaged_to_converted, 1),
}

# ---------------------------------------------------------------------------
# 3. FUNNEL CHART
# ---------------------------------------------------------------------------
stages = ["Contacted", "Engaged\n(conversation \u2265 60s)", "Converted\n(subscribed)"]
values = [n_contacted, n_engaged, n_converted]
pcts = [100, contact_to_engaged, overall_conversion]

fig, ax = plt.subplots(figsize=(8, 5))
colors = [ACCENT, ACCENT2, GOOD]
max_w = 0.8
bar_widths = [max_w * (v / values[0]) for v in values]
y_pos = np.arange(len(stages))[::-1]
for i, (w, v, p, c) in enumerate(zip(bar_widths, values, pcts, colors)):
    left = (max_w - w) / 2
    ax.barh(y_pos[i], w, left=left, height=0.55, color=c, edgecolor="white")
    ax.text(0.5, y_pos[i], f"{stages[i]}\n{v:,}  ({p:.1f}%)", ha="center", va="center",
            color="white", fontsize=11, fontweight="bold")
for i in range(len(stages) - 1):
    drop = values[i] - values[i + 1]
    drop_pct = drop / values[i] * 100
    ax.annotate(f"\u2193 drop-off: {drop:,} ({drop_pct:.1f}%)",
                xy=(0.5, (y_pos[i] + y_pos[i+1]) / 2), ha="center", va="center",
                fontsize=9, color=BAD, style="italic")
ax.set_xlim(0, 1)
ax.set_ylim(-0.5, len(stages) - 0.5)
ax.axis("off")
ax.set_title("Lead-to-Customer Funnel — All Campaigns", fontsize=14, fontweight="bold", pad=15)
plt.tight_layout()
plt.savefig(f"{CHARTS}/01_funnel.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 4. CHANNEL PERFORMANCE (contact method)
# ---------------------------------------------------------------------------
ch = primary.groupby("contact").agg(
    contacted=("converted", "size"),
    engaged=("engaged", "sum"),
    converted=("converted", "sum"),
).reset_index()
ch["engage_rate"] = ch["engaged"] / ch["contacted"] * 100
ch["conv_rate"] = ch["converted"] / ch["contacted"] * 100
ch = ch.sort_values("conv_rate", ascending=False)

fig, ax = plt.subplots(figsize=(7, 4.5))
x = np.arange(len(ch))
bars = ax.bar(x, ch["conv_rate"], color=[ACCENT if v == ch["conv_rate"].max() else NEUTRAL for v in ch["conv_rate"]], width=0.5)
for i, v in enumerate(ch["conv_rate"]):
    ax.text(i, v + 0.3, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels([c.capitalize() for c in ch["contact"]], fontsize=11)
ax.set_ylabel("Conversion Rate (%)")
ax.set_title("Conversion Rate by Contact Channel", fontsize=13, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, ch["conv_rate"].max() * 1.3)
plt.tight_layout()
plt.savefig(f"{CHARTS}/02_channel.png", dpi=150)
plt.close()

channel_table = ch[["contact", "contacted", "engaged", "converted", "engage_rate", "conv_rate"]].round(1).to_dict("records")

# ---------------------------------------------------------------------------
# 5. CAMPAIGN / TIME (month) PERFORMANCE
# ---------------------------------------------------------------------------
mo = primary.groupby("month").agg(
    contacted=("converted", "size"),
    converted=("converted", "sum"),
).reset_index()
mo["conv_rate"] = mo["converted"] / mo["contacted"] * 100
mo["month_order"] = mo["month"].apply(lambda m: MONTH_ORDER.index(m))
mo = mo.sort_values("month_order")

fig, ax1 = plt.subplots(figsize=(9, 5))
ax2 = ax1.twinx()
ax1.bar(mo["month"].str.capitalize(), mo["contacted"], color=ACCENT2, alpha=0.55, label="Leads Contacted")
ax2.plot(mo["month"].str.capitalize(), mo["conv_rate"], color=BAD, marker="o", linewidth=2.5, label="Conversion Rate")
for i, v in enumerate(mo["conv_rate"]):
    ax2.annotate(f"{v:.0f}%", (i, v), textcoords="offset points", xytext=(0, 8), ha="center", fontsize=9, color=BAD, fontweight="bold")
ax1.set_ylabel("Leads Contacted", color=ACCENT2)
ax2.set_ylabel("Conversion Rate (%)", color=BAD)
ax1.set_title("Monthly Contact Volume vs. Conversion Rate", fontsize=13, fontweight="bold")
ax1.spines[["top"]].set_visible(False)
fig.legend(loc="upper right", bbox_to_anchor=(0.88, 0.88), fontsize=9)
plt.tight_layout()
plt.savefig(f"{CHARTS}/03_monthly.png", dpi=150)
plt.close()

best_month = mo.loc[mo["conv_rate"].idxmax()]
worst_month = mo.loc[mo["conv_rate"].idxmin()]
busiest_month = mo.loc[mo["contacted"].idxmax()]

# ---------------------------------------------------------------------------
# 6. LEAD QUALITY (prior campaign outcome)
# ---------------------------------------------------------------------------
pq = primary.groupby("poutcome").agg(
    contacted=("converted", "size"),
    converted=("converted", "sum"),
).reset_index()
pq["conv_rate"] = pq["converted"] / pq["contacted"] * 100
pq = pq.sort_values("conv_rate", ascending=False)

fig, ax = plt.subplots(figsize=(7, 4.5))
labels = {"success": "Prior success", "failure": "Prior failure", "nonexistent": "No prior contact"}
x = np.arange(len(pq))
colors_pq = [GOOD if p == "success" else (BAD if p == "failure" else NEUTRAL) for p in pq["poutcome"]]
ax.bar(x, pq["conv_rate"], color=colors_pq, width=0.5)
for i, v in enumerate(pq["conv_rate"]):
    ax.text(i, v + 0.5, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=11)
ax.set_xticks(x)
ax.set_xticklabels([labels.get(p, p) for p in pq["poutcome"]], fontsize=10)
ax.set_ylabel("Conversion Rate (%)")
ax.set_title("Conversion Rate by Prior-Campaign Outcome (Lead Quality)", fontsize=12.5, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{CHARTS}/04_lead_quality.png", dpi=150)
plt.close()

poutcome_table = pq[["poutcome", "contacted", "converted", "conv_rate"]].round(1).to_dict("records")

# ---------------------------------------------------------------------------
# 7. CONTACT FREQUENCY vs CONVERSION (diminishing returns)
# ---------------------------------------------------------------------------
primary["campaign_capped"] = primary["campaign"].clip(upper=8)
cf = primary.groupby("campaign_capped").agg(
    contacted=("converted", "size"),
    converted=("converted", "sum"),
).reset_index()
cf["conv_rate"] = cf["converted"] / cf["contacted"] * 100
cf["label"] = cf["campaign_capped"].apply(lambda v: f"{int(v)}" if v < 8 else "8+")

fig, ax = plt.subplots(figsize=(8, 4.5))
ax.bar(cf["label"], cf["conv_rate"], color=ACCENT)
ax.set_xlabel("Number of Contacts This Campaign")
ax.set_ylabel("Conversion Rate (%)")
ax.set_title("Conversion Rate vs. Number of Contact Attempts", fontsize=13, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{CHARTS}/05_contact_frequency.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 8. SEGMENT PERFORMANCE (job) — top lead segments
# ---------------------------------------------------------------------------
job = primary.groupby("job").agg(
    contacted=("converted", "size"),
    converted=("converted", "sum"),
).reset_index()
job["conv_rate"] = job["converted"] / job["contacted"] * 100
job = job[job["contacted"] >= 200].sort_values("conv_rate", ascending=False)

fig, ax = plt.subplots(figsize=(8, 5.5))
y = np.arange(len(job))
colors_job = [GOOD if v >= job["conv_rate"].median() else NEUTRAL for v in job["conv_rate"]]
ax.barh(y, job["conv_rate"], color=colors_job)
ax.set_yticks(y)
ax.set_yticklabels([j.replace("-", " ").capitalize() for j in job["job"]], fontsize=9.5)
ax.invert_yaxis()
for i, v in enumerate(job["conv_rate"]):
    ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
ax.set_xlabel("Conversion Rate (%)")
ax.set_title("Conversion Rate by Occupation Segment", fontsize=13, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{CHARTS}/06_segment_job.png", dpi=150)
plt.close()

job_table = job[["job", "contacted", "converted", "conv_rate"]].round(1).to_dict("records")

# ---------------------------------------------------------------------------
# 9. LEGACY vs PRIMARY CAMPAIGN COMPARISON
# ---------------------------------------------------------------------------
legacy_conv = legacy["converted"].mean() * 100
primary_conv = primary["converted"].mean() * 100

fig, ax = plt.subplots(figsize=(6.5, 4.5))
names = ["Legacy Campaign\n(bank-full, 45,211 leads)", "Recent Campaign\n(bank-additional-full, 41,188 leads)"]
vals = [legacy_conv, primary_conv]
bars = ax.bar(names, vals, color=[NEUTRAL, ACCENT], width=0.5)
for i, v in enumerate(vals):
    ax.text(i, v + 0.3, f"{v:.1f}%", ha="center", fontweight="bold", fontsize=11)
ax.set_ylabel("Overall Conversion Rate (%)")
ax.set_title("Campaign-over-Campaign Conversion Comparison", fontsize=12.5, fontweight="bold")
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
plt.savefig(f"{CHARTS}/07_campaign_comparison.png", dpi=150)
plt.close()

# ---------------------------------------------------------------------------
# 10. SAVE KPI BUNDLE
# ---------------------------------------------------------------------------
kpis.update({
    "channel_table": channel_table,
    "monthly_table": mo[["month", "contacted", "converted", "conv_rate"]].round(1).to_dict("records"),
    "best_month": {"month": best_month["month"], "conv_rate": round(best_month["conv_rate"], 1), "contacted": int(best_month["contacted"])},
    "worst_month": {"month": worst_month["month"], "conv_rate": round(worst_month["conv_rate"], 1), "contacted": int(worst_month["contacted"])},
    "busiest_month": {"month": busiest_month["month"], "contacted": int(busiest_month["contacted"]), "conv_rate": round(busiest_month["conv_rate"], 1)},
    "poutcome_table": poutcome_table,
    "job_table": job_table,
    "legacy_conv_rate": round(legacy_conv, 2),
    "primary_conv_rate": round(primary_conv, 2),
    "cellular_conv": float(ch[ch["contact"]=="cellular"]["conv_rate"].values[0]),
    "telephone_conv": float(ch[ch["contact"]=="telephone"]["conv_rate"].values[0]),
    "success_prior_conv": float(pq[pq["poutcome"]=="success"]["conv_rate"].values[0]),
    "no_prior_conv": float(pq[pq["poutcome"]=="nonexistent"]["conv_rate"].values[0]),
    "single_contact_conv": float(cf.iloc[0]["conv_rate"]),
    "many_contact_conv": float(cf.iloc[-1]["conv_rate"]),
})

kpis_path = os.path.join(script_dir, "kpis.json")
with open(kpis_path, "w") as f:
    json.dump(kpis, f, indent=2)

print(json.dumps(kpis, indent=2))
print("\nCharts saved to", CHARTS)
