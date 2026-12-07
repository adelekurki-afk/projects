"""18-month unique-handraiser charts for the Marketing MBR.

Reads the CSVs in data/ (produced by the q_*.sql queries) and writes PNGs to the
output directory given as the first argument (default: charts/).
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
LINKEDIN_START = pd.Timestamp("2026-07-01")
OCT_PLAN = {"ENT": 270, "MM": 566}
SUBTITLE = (
    "Unique emails in the six handraiser campaigns, by campaign-member created month. "
    "Incl. Paid LinkedIn (from Jul 2026). Queried 7 Dec 2026."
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


def label_last(ax, df, col, color, fmt="{:,.0f}"):
    x, y = df["month"].iloc[-1], df[col].iloc[-1]
    ax.annotate(fmt.format(y), (x, y), xytext=(4, 0), textcoords="offset points",
                va="center", fontsize=9, color=color, fontweight="bold")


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


def mark_linkedin(ax, top=False):
    ax.axvline(LINKEDIN_START, color="#7f8c8d", lw=0.8, ls=":")
    y = ax.get_ylim()[1] * (0.98 if top else 0.02)
    ax.text(LINKEDIN_START, y, " Paid LinkedIn added", fontsize=7.5, color="#7f8c8d",
            va="top" if top else "bottom")


def finish(fig, name, title):
    fig.suptitle(title, x=0.01, ha="left", fontsize=13, fontweight="bold")
    fig.text(0.01, 0.005, SUBTITLE, fontsize=7.5, color="#566573")
    fig.tight_layout(rect=(0, 0.03, 1, 0.95))
    fig.savefig(OUT / name, dpi=160)
    plt.close(fig)


def segment_chart():
    df = load("monthly_by_segment.csv")
    fig, axes = plt.subplots(1, 3, figsize=(15, 4.8))
    for ax, seg in zip(axes, ["ENT", "MM", "SMB"]):
        col = seg.lower()
        ax.plot(df["month"], df[col], color=COLORS[seg], lw=2.2, marker="o", ms=3.5,
                label="Actual incl. Paid LinkedIn")
        ax.plot(df["month"], df[f"organic_{col}"], color=COLORS[seg], lw=1.2, ls="--",
                label="Organic only")
        if seg in OCT_PLAN:
            ax.scatter([pd.Timestamp("2026-10-01")], [OCT_PLAN[seg]], marker="_", s=260,
                       color="#c0392b", lw=2.5, zorder=5, label="Oct 2026 plan")
        label_last(ax, df, col, COLORS[seg])
        style(ax, seg)
        mark_linkedin(ax)
        ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=3)
    finish(fig, "handraisers_by_segment_18m.png",
           "Unique handraisers by segment, Jun 2025 - Nov 2026")


def total_chart():
    df = load("monthly_by_segment.csv")
    fig, ax = plt.subplots(figsize=(11, 4.6))
    bottom = None
    for seg in ["ENT", "MM", "SMB"]:
        vals = df[seg.lower()]
        ax.bar(df["month"], vals, width=24, bottom=bottom, color=COLORS[seg], label=seg)
        bottom = vals if bottom is None else bottom + vals
    for x, t in zip(df["month"], df["total"]):
        ax.text(x, t, f"{t:,}", ha="center", va="bottom", fontsize=7.5)
    style(ax, "Total unique handraisers (ENT / MM / SMB stacked)")
    mark_linkedin(ax, top=True)
    ax.legend(fontsize=8, frameon=False, ncol=3, loc="upper center")
    finish(fig, "handraisers_total_18m.png", "Unique handraisers per month, Jun 2025 - Nov 2026")


def campaign_chart():
    df = load("monthly_by_campaign.csv")
    series = [
        ("talk_to_sales", "Talk to Sales form", "#1f4e79"),
        ("license_inbox", "license@ inbox", "#e67e22"),
        ("sales_inbox", "sales@ inbox", "#28b463"),
        ("paid_linkedin", "Paid LinkedIn", "#0a66c2"),
        ("other_forms", "Business Plan + Embed forms", "#aab7b8"),
    ]
    df["other_forms"] = df["business_plan"] + df["embed_form"]
    df["other_forms_ent_mm"] = df["business_plan_ent_mm"] + df["embed_form_ent_mm"]
    fig, axes = plt.subplots(2, 2, figsize=(15, 8.5))
    for row, (suffix, seg_title) in enumerate([("", "all segments"), ("_ent_mm", "ENT + MM only")]):
        for ax, subset, panel in [(axes[row][0], series[:1], "Talk to Sales form"),
                                  (axes[row][1], series[1:], "Other campaigns")]:
            for col, label, color in subset:
                ax.plot(df["month"], df[col + suffix], color=color, lw=2, marker="o", ms=3, label=label)
            style(ax, f"{panel}, {seg_title}")
            label_last_many(ax, df, [(col + suffix, color) for col, _, color in subset])
            mark_linkedin(ax)
            if len(subset) > 1:
                ax.legend(fontsize=8, frameon=False, loc="upper left")
    finish(fig, "handraisers_by_campaign_18m.png",
           "Unique handraisers by campaign, Jun 2025 - Nov 2026")


def region_chart():
    df = load("monthly_by_region.csv")
    regions = [("amer", "AMER"), ("latam", "LATAM"), ("emea", "EMEA"), ("apac", "APAC"),
               ("unknown_region", "Unknown")]
    for _, name in regions:
        key = "unknown" if name == "Unknown" else name.lower()
        df[f"{key}_ent_mm"] = df[f"{key}_ent"] + df[f"{key}_mm"]
    fig, axes = plt.subplots(1, 2, figsize=(15, 5))
    all_cols, ent_mm_cols = [], []
    for col, name in regions:
        key = "unknown" if name == "Unknown" else name.lower()
        axes[0].plot(df["month"], df[col], color=COLORS[name], lw=2, marker="o", ms=3, label=name)
        axes[1].plot(df["month"], df[f"{key}_ent_mm"], color=COLORS[name], lw=2, marker="o", ms=3,
                     label=name)
        all_cols.append((col, COLORS[name]))
        ent_mm_cols.append((f"{key}_ent_mm", COLORS[name]))
    style(axes[0], "All segments")
    style(axes[1], "ENT + MM only")
    label_last_many(axes[0], df, all_cols)
    label_last_many(axes[1], df, ent_mm_cols)
    for ax in axes:
        mark_linkedin(ax)
        ax.legend(fontsize=8, frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=5)
    finish(fig, "handraisers_by_region_18m.png",
           "Unique handraisers by customer region, Jun 2025 - Nov 2026")


if __name__ == "__main__":
    segment_chart()
    total_chart()
    campaign_chart()
    region_chart()
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))
