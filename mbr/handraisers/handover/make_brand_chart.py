"""On-brand leadership chart: ENT + MM handraisers by channel, Nov 2025 - Nov 2026.

Follows the n8n brand system (guidelines.n8n.design): main pink #FF91AC as the only accent, black,
white and greys otherwise; never pink text on a light background; n8n Baumer Uniwidth for headlines
and body, n8n Baumer Mono in ALL CAPS for labels.
The fonts are licensed and not in this repo: install them from the brand Drive (or point
N8N_FONT_DIR at them). Without them the chart falls back to Inter and JetBrains Mono.

Writes handraisers_ent_mm_brand_light.png and _dark.png to the output directory given as the first
argument (default: charts/).
"""

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.patches import FancyBboxPatch

HERE = Path(__file__).parent
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "charts"
OUT.mkdir(parents=True, exist_ok=True)
FONT_DIR = Path(os.environ.get("N8N_FONT_DIR", Path.home() / ".fonts" / "n8n"))


def font(file, fallback):
    path = FONT_DIR / file
    if path.exists():
        return font_manager.FontProperties(fname=str(path))
    return font_manager.FontProperties(family=fallback)


MEDIUM = font("n8nBaumerUniwidth-Medium.ttf", "Inter")
REGULAR = font("n8nBaumerUniwidth-Regular.ttf", "Inter")
MONO = font("n8nBaumerMono-Regular.ttf", "JetBrains Mono")

PINK = "#FF91AC"
THEMES = {
    "light": dict(bg="#FAFAFA", text="#191919", muted="#676767", grid="#EAEAEA", fill="#FFE8EC",
                  lines={"sales@ inbox": "#353535", "license@ inbox": "#868686", "linkedin": "#A4A4A4"},
                  hero_text="#191919"),
    "dark": dict(bg="#191919", text="#FAFAFA", muted="#A4A4A4", grid="#353535", fill="#44001B",
                 lines={"sales@ inbox": "#D6D6D6", "license@ inbox": "#868686", "linkedin": "#676767"},
                 hero_text=PINK),
}

MONTHS = pd.date_range("2025-11-01", "2026-11-01", freq="MS")
channels = pd.read_csv(HERE / "data" / "monthly_by_channel_segment_13m.csv", parse_dates=["month"])
channels["ent_mm"] = channels["ent"] + channels["mm"]
ent_mm = (channels.pivot_table(index="month", columns="channel", values="ent_mm", aggfunc="sum")
          .reindex(MONTHS).fillna(0))
linkedin = pd.read_csv(HERE.parent / "data" / "paid_linkedin_by_segment_13m.csv", parse_dates=["month"])
linkedin = linkedin.set_index("month").reindex(MONTHS)
linkedin_ent_mm = linkedin["ent"] + linkedin["mm"]

all_now, all_ly = ent_mm.iloc[-1].sum(), ent_mm.iloc[0].sum()
tts = ent_mm["Talk to Sales form"]


def capsule(fig, x, y, text, size, face, color, pad=0.55):
    t = fig.text(x, y, text, fontproperties=MONO, fontsize=size, color=color, va="center", ha="left")
    t.set_bbox(dict(boxstyle=f"round,pad={pad},rounding_size=0.9", facecolor=face, edgecolor="none"))
    return t


def draw(name, th):
    plt.rcParams["axes.unicode_minus"] = False
    fig = plt.figure(figsize=(12, 6.75), facecolor=th["bg"])
    ax = fig.add_axes((0.065, 0.13, 0.67, 0.5), facecolor=th["bg"])

    capsule(fig, 0.065, 0.935, "MARKETING MBR  ·  NOVEMBER 2026  ·  HANDRAISERS", 9, PINK, "#191919")
    fig.text(0.065, 0.86, "Enterprise and mid-market handraisers\nare down a third on last year",
             fontproperties=MEDIUM, fontsize=25, color=th["text"], va="top", linespacing=1.05)
    fig.text(0.065, 0.73, "Talk to Sales brings 85% of them and drove the decline.\n"
             "The inboxes grew, but add little ENT + MM.",
             fontproperties=REGULAR, fontsize=12, color=th["muted"], va="top")

    ax.fill_between(MONTHS, tts, color=th["fill"], zorder=1)
    ax.plot(MONTHS, tts, color=PINK, lw=4.5, solid_capstyle="round", zorder=4)
    ax.scatter([MONTHS[0], MONTHS[-1]], [tts.iloc[0], tts.iloc[-1]], s=70, color=PINK,
               edgecolor=th["bg"], linewidth=2, zorder=5)
    ax.text(MONTHS[0], tts.iloc[0] + 45, f"{tts.iloc[0]:,.0f}", fontproperties=MEDIUM, fontsize=13,
            color=th["text"], ha="left", va="bottom")

    for key in ("sales@ inbox", "license@ inbox"):
        ax.plot(MONTHS, ent_mm[key], color=th["lines"][key], lw=2.2, zorder=3)
    ax.plot(MONTHS, linkedin_ent_mm, color=th["lines"]["linkedin"], lw=1.8, ls=(0, (3, 2.5)), zorder=3)

    x_lab = MONTHS[-1] + pd.Timedelta(days=16)
    ax.text(x_lab, tts.iloc[-1] + 20, f"{tts.iloc[-1]:,.0f}", fontproperties=MEDIUM, fontsize=22,
            color=th["hero_text"], va="bottom")
    ax.text(x_lab, tts.iloc[-1] - 8, f"TALK TO SALES  {tts.iloc[-1] / tts.iloc[0] - 1:+.0%} YOY",
            fontproperties=MONO, fontsize=9, color=th["text"], va="top")

    small = [
        (ent_mm["sales@ inbox"].iloc[-1], "SALES@",
         f"{ent_mm['sales@ inbox'].iloc[-1] / ent_mm['sales@ inbox'].iloc[0] - 1:+.0%} YOY",
         th["lines"]["sales@ inbox"]),
        (ent_mm["license@ inbox"].iloc[-1], "LICENSE@",
         f"{ent_mm['license@ inbox'].iloc[-1] / ent_mm['license@ inbox'].iloc[0] - 1:+.0%} YOY",
         th["lines"]["license@ inbox"]),
        (linkedin_ent_mm.iloc[-1], "LINKEDIN LEADS", "SINCE JUL", th["lines"]["linkedin"]),
    ]
    placed = []
    for y, label, change, color in sorted(small, reverse=True):
        ty = y if not placed else min(y, placed[-1] - 62)
        placed.append(ty)
        ax.plot([MONTHS[-1] + pd.Timedelta(days=4), x_lab - pd.Timedelta(days=3)], [y, ty + 12],
                color=color, lw=0.8)
        ax.text(x_lab, ty + 12, f"{y:,.0f}", fontproperties=MEDIUM, fontsize=12, color=th["text"],
                va="center")
        ax.text(x_lab + pd.Timedelta(days=30), ty + 12, f"{label}  {change}", fontproperties=MONO,
                fontsize=8, color=th["muted"], va="center")

    ax.set_xlim(MONTHS[0] - pd.Timedelta(days=12), MONTHS[-1] + pd.Timedelta(days=12))
    ax.set_ylim(-60, 860)
    ax.set_yticks([0, 200, 400, 600, 800])
    ax.set_xticks(MONTHS[::3])
    ax.set_xticklabels([m.strftime("%b %y").upper() for m in MONTHS[::3]])
    for lab in ax.get_xticklabels() + ax.get_yticklabels():
        lab.set_fontproperties(MONO)
        lab.set_fontsize(8.5)
        lab.set_color(th["muted"])
    ax.grid(axis="y", color=th["grid"], lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=0, pad=8)
    ax.axhline(0, color=th["muted"], lw=0.8, zorder=2)

    card = FancyBboxPatch((0.765, 0.69), 0.19, 0.25, boxstyle="round,pad=0,rounding_size=0.02",
                          transform=fig.transFigure, facecolor=PINK, edgecolor="none")
    fig.patches.append(card)
    fig.text(0.785, 0.91, "ENT + MM, NOV 26", fontproperties=MONO, fontsize=8.5, color="#191919", va="top")
    fig.text(0.785, 0.87, f"{all_now:,.0f}", fontproperties=MEDIUM, fontsize=40, color="#191919", va="top")
    fig.text(0.785, 0.755, f"{all_now / all_ly - 1:+.0%} VS NOV 25", fontproperties=MONO, fontsize=10,
             color="#191919", va="top")
    fig.text(0.785, 0.72, f"{all_ly:,.0f} A YEAR AGO", fontproperties=MONO, fontsize=8.5, color="#191919",
             va="top")

    fig.text(0.065, 0.04,
             "HANDRAISERS = PEOPLE HANDED TO SALES, COUNTED ONCE IN THE MONTH OF THEIR LAST HANDOVER, AS ON "
             "THE COMPANY OVERVIEW DASHBOARD.\nPAID LINKEDIN = LEAD-FORM PEOPLE, NOT HANDED TO SALES. "
             "ENT + MM = ENTERPRISE + MID-MARKET. QUERIED 7 DEC 2026.",
             fontproperties=MONO, fontsize=7, color=th["muted"], va="bottom", linespacing=1.6)

    path = OUT / f"handraisers_ent_mm_brand_{name}.png"
    fig.savefig(path, dpi=160, facecolor=th["bg"])
    plt.close(fig)
    return path


if __name__ == "__main__":
    for name, theme in THEMES.items():
        print("wrote", draw(name, theme))
