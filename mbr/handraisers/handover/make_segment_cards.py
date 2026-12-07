"""On-brand line-chart cards: handraisers per channel by segment, Nov 2025 - Nov 2026.

Card layout after the Company Overview dashboard; colours and type from the n8n brand system
(see make_brand_chart.py for the font setup). Writes handraisers_segment_cards_dark.png and
_light.png to the output directory given as the first argument (default: charts/).
"""

import os
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager
from matplotlib.lines import Line2D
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
    "dark": dict(bg="#191919", card="#242424", edge="#242424", text="#FAFAFA", muted="#A4A4A4",
                 grid="#353535", seg={"ENT": PINK, "MM": "#FAFAFA", "SMB": "#868686"}),
    "light": dict(bg="#FAFAFA", card="#FFFFFF", edge="#EAEAEA", text="#191919", muted="#676767",
                  grid="#EAEAEA", seg={"ENT": PINK, "MM": "#191919", "SMB": "#A4A4A4"}),
}
SEGMENTS = ["ENT", "MM", "SMB"]
MONTHS = pd.date_range("2025-11-01", "2026-11-01", freq="MS")

# November as on the Company Overview dashboard (3 Dec 2026 snapshot), so the cards match the MBR table.
DASHBOARD_NOV = {
    "Talk to Sales form": {"ent": 179, "mm": 325, "smb": 880},
    "license@ inbox": {"ent": 12, "mm": 28, "smb": 448},
    "sales@ inbox": {"ent": 25, "mm": 24, "smb": 108},
}

channels = pd.read_csv(HERE / "data" / "monthly_by_channel_segment_13m.csv", parse_dates=["month"])
linkedin = pd.read_csv(HERE.parent / "data" / "paid_linkedin_by_segment_13m.csv", parse_dates=["month"])
CARDS = []
for key, title in [("Talk to Sales form", "Talk to Sales"), ("license@ inbox", "license@ inbox"),
                   ("sales@ inbox", "sales@ inbox")]:
    df = channels[channels["channel"] == key].set_index("month").reindex(MONTHS).fillna(0)
    for col, value in DASHBOARD_NOV[key].items():
        df.loc[MONTHS[-1], col] = value
    CARDS.append((title, df))
CARDS.append(("Paid LinkedIn leads", linkedin.set_index("month").reindex(MONTHS)))


def draw(name, th):
    fig = plt.figure(figsize=(12, 7.2), facecolor=th["bg"])
    x0, y0, w, h, gap = 0.03, 0.03, 0.455, 0.405, 0.03
    legend_y = 0.945
    for i, seg in enumerate(SEGMENTS):
        x = 0.035 + i * 0.075
        fig.add_artist(Line2D([x], [legend_y], marker="o", ms=8, color=th["seg"][seg], lw=0,
                              transform=fig.transFigure))
        fig.text(x + 0.012, legend_y, seg, fontproperties=MONO, fontsize=10, color=th["text"], va="center")

    for idx, (title, df) in enumerate(CARDS):
        col, row = idx % 2, idx // 2
        cx = x0 + col * (w + gap)
        cy = y0 + (1 - row) * (h + gap)
        fig.patches.append(FancyBboxPatch((cx, cy), w, h, boxstyle="round,pad=0,rounding_size=0.012",
                                          transform=fig.transFigure, facecolor=th["card"],
                                          edgecolor=th["edge"], lw=1, figure=fig, zorder=-1))
        fig.text(cx + 0.02, cy + h - 0.035, title, fontproperties=MEDIUM, fontsize=14, color=th["text"],
                 va="center")

        ax = fig.add_axes((cx + 0.045, cy + 0.05, w - 0.11, h - 0.12), facecolor=th["card"])
        top = 0
        for seg in SEGMENTS:
            s = df[seg.lower()]
            top = max(top, s.max())
            ax.plot(MONTHS, s, color=th["seg"][seg], lw=2.2, marker="o", ms=3.6, zorder=3)
        ends = sorted(((df[s.lower()].iloc[-1], s) for s in SEGMENTS))
        placed = []
        for y, seg in ends:
            ty = y if not placed else max(y, placed[-1] + top * 0.11)
            placed.append(ty)
            ax.text(MONTHS[-1] + pd.Timedelta(days=14), ty, f"{y:,.0f}", fontproperties=MONO, fontsize=9,
                    color=th["seg"][seg] if name == "dark" or seg != "ENT" else th["text"], va="center")
        ax.set_ylim(0, top * 1.12 if top else 1)
        ax.set_xlim(MONTHS[0] - pd.Timedelta(days=10), MONTHS[-1] + pd.Timedelta(days=10))
        ax.set_xticks(MONTHS[::2])
        ax.set_xticklabels([m.strftime("%b %y").upper() for m in MONTHS[::2]])
        ax.yaxis.set_major_locator(plt.MaxNLocator(4))
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:,.0f}"))
        for lab in ax.get_xticklabels() + ax.get_yticklabels():
            lab.set_fontproperties(MONO)
            lab.set_fontsize(8)
            lab.set_color(th["muted"])
        ax.grid(axis="y", color=th["grid"], lw=0.8, ls=(0, (2, 3)))
        ax.set_axisbelow(True)
        for side in ax.spines.values():
            side.set_visible(False)
        ax.tick_params(length=0, pad=6)

    path = OUT / f"handraisers_segment_cards_{name}.png"
    fig.savefig(path, dpi=170, facecolor=th["bg"])
    plt.close(fig)
    return path


if __name__ == "__main__":
    for name, theme in THEMES.items():
        print("wrote", draw(name, theme))
