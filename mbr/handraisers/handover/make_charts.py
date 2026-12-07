"""18-month handed-over handraiser charts for the Marketing MBR (sales team's basis).

Reads the CSVs in data/ (produced by handover_handraisers_base.sql + q_*.tail.sql) and writes
PNGs to the output directory given as the first argument (default: charts/).
"""

import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
DATA = HERE / "data"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "charts"
OUT.mkdir(parents=True, exist_ok=True)

COLORS = {
    "ENT": "#1f4e79",
    "MM": "#2e86c1",
    "SMB": "#a9cce3",
    "AMER": "#1f4e79",
    "LATAM": "#76448a",
    "EMEA": "#28b463",
    "APAC": "#e67e22",
    "Unknown": "#aab7b8",
}
SUBTITLE = (
    "Handed-over handraisers: marts.dim_crm_person is_handraiser, one person counted once in the month of "
    "last_handed_to_sales_at (basis agreed with Amine, 3 Dec 2026).\nGmail people mismatched to the Google "
    "account counted as SMB. Queried 7 Dec 2026."
)


def load(name):
    df = pd.read_csv(DATA / name, parse_dates=["month"])
    return df.sort_values("month").reset_index(drop=True)


def style(ax, title):
    ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    ax.xaxis.set_minor_locator(mdates.MonthLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %y"))
    ax.grid(axis="y", color="#e5e8e8")
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_ylim(bottom=0)


def label_last_many(ax, df, cols_colors, fmt="{:,.0f}"):
    """End-of-line labels, nudged apart so close values stay readable."""
    x = df["month"].iloc[-1]
    items = sorted((df[c].iloc[-1], color) for c, color in cols_colors)
    gap = ax.get_ylim()[1] * 0.055
    placed = []
    for y, color in items:
        ty = y if not placed else max(y, placed[-1] + gap)
        placed.append(ty)
        ax.annotate(fmt.format(y), (x, y), xytext=(x + pd.Timedelta(days=12), ty),
                    va="center", fontsize=9, color=color, fontweight="bold", annotation_clip=False)


def finish(fig, name, title):
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.005, SUBTITLE, fontsize=7, color="#566573")
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)


def segment_chart():
    df = load("monthly_by_segment.csv")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.6))
    for ax, seg in zip(axes, ["ENT", "MM", "SMB"]):
        col = seg.lower()
        ax.plot(df["month"], df[col], color=COLORS[seg], lw=2.2, marker="o", ms=3.5)
        style(ax, seg)
        label_last_many(ax, df, [(col, COLORS[seg])])
    finish(fig, "handover_handraisers_by_segment_18m.png",
           "Handed-over handraisers by segment, Jun 2025 - Nov 2026")


def total_chart():
    df = load("monthly_by_segment.csv")
    fig, ax = plt.subplots(figsize=(11, 4.6))
    bottom = None
    for seg in ["ENT", "MM", "SMB", "Unknown"]:
        vals = df["unknown_segment" if seg == "Unknown" else seg.lower()]
        ax.bar(df["month"], vals, width=24, bottom=bottom, color=COLORS[seg], label=seg)
        bottom = vals if bottom is None else bottom + vals
    for x, t in zip(df["month"], df["total"]):
        ax.text(x, t, f"{t:,}", ha="center", va="bottom", fontsize=7.5)
    style(ax, "Total handed-over handraisers (stacked by segment)")
    ax.set_ylim(top=df["total"].max() * 1.08)
    ax.legend(fontsize=8, frameon=False, ncol=4, loc="upper right")
    finish(fig, "handover_handraisers_total_18m.png",
           "Handed-over handraisers per month, Jun 2025 - Nov 2026")


def campaign_chart():
    df = load("monthly_by_campaign.csv")
    series = [
        ("talk_to_sales", "Talk to Sales form", "#1f4e79"),
        ("license_inbox", "license@ inbox", "#e67e22"),
        ("sales_inbox", "sales@ inbox", "#28b463"),
        ("other_campaigns", "Other campaigns", "#aab7b8"),
    ]
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.5))
    for row, (suffix, seg_title) in enumerate([("", "all segments"), ("_ent_mm", "ENT + MM only")]):
        for ax, subset, panel in [(axes[row][0], series[:1], "Talk to Sales form"),
                                  (axes[row][1], series[1:], "Inboxes and other campaigns")]:
            for col, label, color in subset:
                ax.plot(df["month"], df[col + suffix], color=color, lw=2, marker="o", ms=3, label=label)
            style(ax, f"{panel}, {seg_title}")
            label_last_many(ax, df, [(col + suffix, color) for col, _, color in subset])
            if len(subset) > 1:
                ax.legend(fontsize=8, frameon=False, loc="upper left")
    finish(fig, "handover_handraisers_by_campaign_18m.png",
           "Handed-over handraisers by handover campaign, Jun 2025 - Nov 2026")


def region_chart():
    df = load("monthly_by_region.csv")
    regions = ["AMER", "LATAM", "EMEA", "APAC", "Unknown"]
    for name in regions:
        key = name.lower()
        df[f"{key}_ent_mm"] = df[f"{key}_ent"] + df[f"{key}_mm"]
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    for ax, suffix, title in [(axes[0], "", "All segments"), (axes[1], "_ent_mm", "ENT + MM only")]:
        for name in regions:
            ax.plot(df["month"], df[name.lower() + suffix], color=COLORS[name], lw=2, marker="o", ms=3,
                    label=name)
        style(ax, title)
        label_last_many(ax, df, [(name.lower() + suffix, COLORS[name]) for name in regions])
        ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=5)
    finish(fig, "handover_handraisers_by_region_18m.png",
           "Handed-over handraisers by customer region, Jun 2025 - Nov 2026")


if __name__ == "__main__":
    segment_chart()
    total_chart()
    campaign_chart()
    region_chart()
    print("wrote", sorted(p.name for p in OUT.glob("handover_*.png")))
