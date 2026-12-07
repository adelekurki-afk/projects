"""Leadership version of the 13-month handraisers-by-channel chart for the Marketing MBR.

One message, ENT + MM first: the segments the MBR plans for. Same data as make_channel_chart.py.
Writes one PNG to the output directory given as the first argument (default: charts/).
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "charts"
OUT.mkdir(parents=True, exist_ok=True)

MONTHS = pd.date_range("2025-11-01", "2026-11-01", freq="MS")
CHANNELS = [
    ("Talk to Sales form", "Talk to Sales", "#1f4e79"),
    ("license@ inbox", "license@", "#e67e22"),
    ("sales@ inbox", "sales@", "#28b463"),
]
LINKEDIN = ("Paid LinkedIn", "#0a66c2")
GREY = "#566573"

channels = pd.read_csv(HERE / "data" / "monthly_by_channel_segment_13m.csv", parse_dates=["month"])
channels["ent_mm"] = channels["ent"] + channels["mm"]
total = channels.pivot_table(index="month", columns="channel", values="total", aggfunc="sum").reindex(MONTHS).fillna(0)
ent_mm = channels.pivot_table(index="month", columns="channel", values="ent_mm", aggfunc="sum").reindex(MONTHS).fillna(0)
linkedin = pd.read_csv(HERE.parent / "data" / "paid_linkedin_by_segment_13m.csv", parse_dates=["month"])
linkedin = linkedin.set_index("month").reindex(MONTHS)
linkedin["ent_mm"] = linkedin["ent"] + linkedin["mm"]


def yoy(series):
    return series.iloc[-1] / series.iloc[0] - 1


def style(ax):
    ax.set_xticks(MONTHS[::3])
    ax.xaxis.set_minor_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax.set_xlim(MONTHS[0] - pd.Timedelta(days=20), MONTHS[-1] + pd.Timedelta(days=75))
    ax.grid(axis="y", color="#eaeded")
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(axis="y", length=0, labelcolor=GREY)
    ax.tick_params(axis="x", labelcolor=GREY)


fig, (left, right) = plt.subplots(1, 2, figsize=(14, 5.6), gridspec_kw={"width_ratios": [1.15, 1]})

labels = []
for key, label, color in CHANNELS:
    s = ent_mm[key]
    left.plot(MONTHS, s, color=color, lw=2.8 if key == "Talk to Sales form" else 2.2)
    labels.append((s.iloc[-1], f"{label}  {s.iloc[-1]:,.0f}  ({yoy(s):+.0%} YoY)", color, "bold"))
s = linkedin["ent_mm"]
left.plot(MONTHS, s, color=LINKEDIN[1], lw=1.8, ls="--")
labels.append((s.iloc[-1], f"{LINKEDIN[0]} leads  {s.iloc[-1]:,.0f}  (from Jul 26)", LINKEDIN[1], "normal"))
placed = []
for y, text, color, weight in sorted(labels):
    ty = y if not placed else max(y, placed[-1] + 58)
    placed.append(ty)
    left.annotate(text, (MONTHS[-1], y), xytext=(MONTHS[-1] + pd.Timedelta(days=14), ty), va="center",
                  fontsize=9.5, color=color, fontweight=weight, annotation_clip=False,
                  arrowprops=dict(arrowstyle="-", color=color, lw=0.6) if abs(ty - y) > 15 else None)
left.set_ylim(0, 850)
left.set_title("Enterprise + mid-market handraisers by channel", loc="left", fontsize=11.5,
               fontweight="bold", pad=10)
style(left)
left.set_xlim(MONTHS[0] - pd.Timedelta(days=20), MONTHS[-1] + pd.Timedelta(days=150))

bottom = pd.Series(0.0, index=MONTHS)
for key, label, color in CHANNELS:
    right.bar(MONTHS, total[key], width=24, bottom=bottom, color=color, label=label)
    bottom = bottom + total[key]
other = total.drop(columns=[k for k, _, _ in CHANNELS]).sum(axis=1)
right.bar(MONTHS, other, width=24, bottom=bottom, color="#d5d8dc", label="Other forms")
bottom = bottom + other
for i in (0, len(MONTHS) - 1):
    right.text(MONTHS[i], bottom.iloc[i] + 25, f"{bottom.iloc[i]:,.0f}", ha="center", va="bottom",
               fontsize=9.5, fontweight="bold")
right.set_ylim(0, 2500)
right.set_title("All handraisers by channel (incl. SMB)", loc="left", fontsize=11.5, fontweight="bold", pad=10)
right.legend(frameon=False, fontsize=9, ncol=4, loc="upper right")
style(right)
right.set_xlim(MONTHS[0] - pd.Timedelta(days=20), MONTHS[-1] + pd.Timedelta(days=20))

fig.suptitle("Enterprise and mid-market handraisers are down a third year on year; "
             "the inbox growth is mostly SMB",
             x=0.01, ha="left", fontsize=14, fontweight="bold")
fig.text(0.01, 0.905,
         "ENT + MM: 595 in Nov 2026 against 904 in Nov 2025 (-34%). Talk to Sales brings 85% of them and is the channel that declined; "
         "license@ and sales@ grew, but add little ENT + MM.",
         fontsize=10.5, color=GREY)
fig.text(0.01, 0.012,
         "Handraisers: people handed to sales, counted once in the month of their last handover (sales team's "
         "definition, as on the Company Overview dashboard). Nov 2025 - Nov 2026, queried 7 Dec 2026.\n"
         "Paid LinkedIn: lead-form people, not handed to sales, so not in the handraiser count; live from Jul 2026.",
         fontsize=8, color=GREY)
fig.tight_layout(rect=(0, 0.06, 1, 0.88))
fig.savefig(OUT / "handraisers_by_channel_leadership.png", dpi=180)
print("wrote", OUT / "handraisers_by_channel_leadership.png")
