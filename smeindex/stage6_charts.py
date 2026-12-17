"""Stage 6: static charts for the memo (PNG, light mode)."""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from . import config as C

GREY, BLUE, ORANGE = "#9a9a9a", "#257de0", "#f47230"
TEXT, TEXT2, GRID = "#191919", "#666666", "#e6e6e6"
LABELS = {"national": "National", "small": "Small", "established": "Established",
          "corporate": "Corporate", "nsw": "NSW", "vic": "VIC", "qld": "QLD", "wa": "WA",
          "sa": "SA", "construction": "Construction", "retail": "Retail",
          "accommodation_food": "Accommodation & food", "rental_real_estate": "Rental & real estate",
          "transport": "Transport & warehousing", "manufacturing": "Manufacturing",
          "professional": "Professional services"}


def _style(ax, title, subtitle=None):
    ax.set_title(title, loc="left", fontsize=12, color=TEXT, fontweight="bold", pad=22 if subtitle else 8)
    if subtitle:
        ax.text(0, 1.02, subtitle, transform=ax.transAxes, fontsize=9, color=TEXT2)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(colors=TEXT2, labelsize=8)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def chart_signal():
    raw = pd.read_csv(C.PROCESSED / "index_panel.csv", index_col=0, parse_dates=True)["national"]
    t = pd.read_csv(C.PROCESSED / "trend_national.csv", index_col=0, parse_dates=True)
    fig, ax = plt.subplots(figsize=(9, 4.2), dpi=150)
    ax.fill_between(t.index, t.trend_lo95, t.trend_hi95, color=ORANGE, alpha=0.15, linewidth=0)
    ax.plot(raw.index, raw, color=GREY, lw=1.2, label="Published Index")
    ax.plot(t.index, t.input, color=BLUE, lw=2, label="Calendar-adjusted")
    ax.plot(t.index, t.trend, color=ORANGE, lw=2, label="Trend, provisional (95% band)")
    ax.axhline(50, color=TEXT2, lw=0.8, ls="--")
    ax.text(t.index[0], 50.15, "50 = neutral", fontsize=8, color=TEXT2)
    _style(ax, "Removing the calendar effect halves the monthly swings",
           "Shift SME Economy Index, national, Jun 2021 to Nov 2026")
    ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=3)
    fig.tight_layout()
    fig.savefig(C.OUT / "fig1_national_signal.png")
    plt.close(fig)


def chart_decomposition(summary):
    d = summary["4_trend"]["noise_decomposition"]
    parts = [("Calendar (weekday mix)", d["share_calendar"]),
             ("Everything else (incl. real change)", d["share_other"]),
             ("Sampling error (assumed n)", d["share_sampling"])]
    fig, ax = plt.subplots(figsize=(7, 2.6), dpi=150)
    names, vals = zip(*parts)
    ax.barh(names[::-1], [v * 100 for v in vals[::-1]], color=BLUE, height=0.5)
    for i, v in enumerate(vals[::-1]):
        ax.text(v * 100 + 1, i, f"{v:.0%}", va="center", fontsize=9, color=TEXT)
    ax.set_xlim(0, 100)
    _style(ax, "What drives the month-to-month moves", "Share of the variance of published monthly changes")
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.grid(axis="y", visible=False)
    fig.tight_layout()
    fig.savefig(C.OUT / "fig2_noise_decomposition.png")
    plt.close(fig)


def chart_segments():
    lt = pd.read_csv(C.OUT / "trend_latest_by_series.csv").iloc[::-1]
    fig, ax = plt.subplots(figsize=(7, 6), dpi=150)
    y = range(len(lt))
    ax.errorbar(lt.trend, y, xerr=1.96 * lt.trend_se, fmt="o", color=BLUE, ms=6,
                ecolor=BLUE, elinewidth=1.5, capsize=0)
    ax.scatter(lt.published, y, marker="|", s=120, color=GREY, zorder=3, label="Published Nov reading")
    ax.axvline(50, color=TEXT2, lw=0.8, ls="--")
    ax.set_yticks(list(y))
    ax.set_yticklabels([LABELS[s] for s in lt.series], fontsize=8)
    _style(ax, "Segment trends, Nov 2026 (provisional model)",
           "Trend with 95% band (dot) vs published reading (tick). Trend model still over-smooths.")
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.grid(axis="y", visible=False)
    ax.legend(frameon=False, fontsize=8, loc="upper left", bbox_to_anchor=(0, -0.06))
    fig.tight_layout()
    fig.savefig(C.OUT / "fig3_segments_latest.png")
    plt.close(fig)


def chart_abs(summary):
    s = summary["5_abs"]
    versions = [("published", "Published", GREY), ("calendar_adjusted", "Calendar-adjusted", BLUE),
                ("trend", "Trend", ORANGE)]
    periods = [("full", "Jun 2021 to Sep 2026"), ("post_covid", "2023 onwards")]
    fig, ax = plt.subplots(figsize=(7, 3.4), dpi=150)
    w = 0.25
    for i, (key, label, col) in enumerate(versions):
        vals = [s[f"hsi_discretionary|{p}|{key}"]["corr_lag0"] for p, _ in periods]
        xs = [j + (i - 1) * w for j in range(len(periods))]
        ax.bar(xs, vals, width=w - 0.03, color=col, label=label)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=8, color=TEXT)
    ax.set_xticks(range(len(periods)))
    ax.set_xticklabels([p[1] for p in periods], fontsize=9)
    ax.set_ylim(0, 1)
    _style(ax, "Adjusting the Index tightens its link to ABS spending",
           "Correlation with ABS discretionary household spending (Shift's own comparison), same month")
    ax.legend(frameon=False, fontsize=8, loc="upper right", ncol=3)
    fig.tight_layout()
    fig.savefig(C.OUT / "fig4_abs_correlation.png")
    plt.close(fig)


def run(summary=None) -> dict:
    if summary is None:
        summary = json.loads((C.OUT / "summary.json").read_text())
    chart_signal()
    chart_decomposition(summary)
    chart_segments()
    chart_abs(summary)
    return {"charts": sorted(p.name for p in C.OUT.glob("fig*.png"))}
