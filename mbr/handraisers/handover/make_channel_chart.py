"""13-month handraisers per channel and segment (Nov 2025 - Nov 2026) for the Marketing MBR.

Talk to Sales, license@ and sales@ are handed-over handraisers (handover_handraisers_base.sql +
q_channel_segment_13m.tail.sql). Paid LinkedIn is lead-form people (../q_linkedin_13m.tail.sql): those
leads are not handed to sales, so they sit outside the handraiser total.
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

SEGMENTS = [("ent", "ENT", "#1f4e79"), ("mm", "MM", "#2e86c1"), ("smb", "SMB", "#a9cce3"),
            ("unknown", "No segment", "#d5d8dc")]
MONTHS = pd.date_range("2025-11-01", "2026-11-01", freq="MS")

channels = pd.read_csv(HERE / "data" / "monthly_by_channel_segment_13m.csv", parse_dates=["month"])
linkedin = pd.read_csv(HERE.parent / "data" / "paid_linkedin_by_segment_13m.csv", parse_dates=["month"])
linkedin["channel"] = "Paid LinkedIn leads"
data = pd.concat([channels, linkedin], ignore_index=True)
data["unknown"] = data["total"] - data["ent"] - data["mm"] - data["smb"]

PANELS = [
    ("Talk to Sales form", "Handed-over handraisers"),
    ("license@ inbox", "Handed-over handraisers"),
    ("sales@ inbox", "Handed-over handraisers"),
    ("Paid LinkedIn leads", "Lead-form people, not handed to sales; live from Jul 2026"),
]

fig, axes = plt.subplots(2, 2, figsize=(15, 9))
for ax, (channel, note) in zip(axes.flat, PANELS):
    df = (data[data["channel"] == channel].set_index("month")
          .reindex(MONTHS).rename_axis("month").reset_index())
    if channel != "Paid LinkedIn leads":
        df = df.fillna(0)
    bottom = pd.Series(0.0, index=df.index)
    for col, label, color in SEGMENTS:
        ax.bar(df["month"], df[col], width=24, bottom=bottom, color=color, label=label)
        bottom = bottom + df[col].fillna(0)
    ent_mm = df["ent"] + df["mm"]
    ax.plot(df["month"], ent_mm, color="#c0392b", lw=1.6, marker="o", ms=3, label="ENT + MM")
    top = df["total"].max()
    for x, t, em in zip(df["month"], df["total"], ent_mm):
        if t > 0:
            ax.text(x, t + top * 0.015, f"{t:,.0f}", ha="center", va="bottom", fontsize=7.5)
    last = df.iloc[-1]
    ax.annotate(f"ENT+MM {last['ent'] + last['mm']:,.0f}", (last["month"], last["ent"] + last["mm"]),
                xytext=(8, 0), textcoords="offset points", va="center", fontsize=8.5,
                color="#c0392b", fontweight="bold", annotation_clip=False)
    ax.set_title(channel, loc="left", fontsize=11.5, fontweight="bold", pad=16)
    ax.text(0, 1.01, note, transform=ax.transAxes, fontsize=8, color="#566573", va="bottom")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[11, 2, 5, 8]))
    ax.xaxis.set_minor_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax.set_xlim(MONTHS[0] - pd.Timedelta(days=20), MONTHS[-1] + pd.Timedelta(days=20))
    ax.set_ylim(0, top * 1.12)
    ax.grid(axis="y", color="#e5e8e8")
    ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)

handles, labels = axes[0][0].get_legend_handles_labels()
fig.legend(handles, labels, loc="upper right", ncol=5, frameon=False, fontsize=9, bbox_to_anchor=(0.99, 0.985))
fig.suptitle("Handraisers per channel and segment, Nov 2025 - Nov 2026", x=0.01, ha="left",
             fontsize=13, fontweight="bold")
fig.text(0.01, 0.008,
         "Handover basis as Amine's Company Overview: marts.dim_crm_person is_handraiser, month of last_handed_to_sales_at, "
         "campaign behind the last handover; gmail people matched to the Google account counted as SMB.\n"
         "Other campaigns (Business Plan, Embed; under 120 a month, none since Jun 2026) not shown. "
         "Paid LinkedIn: unique people joining the Paid SoMe 'Contact n8n' campaign. Queried 7 Dec 2026.",
         fontsize=7.5, color="#566573")
fig.tight_layout(rect=(0, 0.04, 1, 0.95))
fig.savefig(OUT / "handraisers_by_channel_segment_13m.png", dpi=160)
print("wrote", OUT / "handraisers_by_channel_segment_13m.png")
