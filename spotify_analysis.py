"""
spotify_analysis.py
-------------------
Queries the SQLite database and produces 6 publication-quality charts:

  1. Weekly listening hours over the year (trend line)
  2. Hour-of-day × Day-of-week heatmap (GitHub-style)
  3. Month × Hour heatmap (seasonal patterns)
  4. Top 12 artists by total minutes
  5. Skip rate by hour of day
  6. Cumulative listening hours over the year
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
import seaborn as sns
import numpy as np
from pathlib import Path

# ── Paths ─────────────────────────────────────────────────────────────────────
DB_PATH  = Path(__file__).parent / "spotify.db"
OUT_DIR  = Path(__file__).parent / "charts"
OUT_DIR.mkdir(exist_ok=True)

# ── Style ─────────────────────────────────────────────────────────────────────
SPOTIFY_GREEN  = "#1DB954"
SPOTIFY_BLACK  = "#121212"
SPOTIFY_DARK   = "#212121"
SPOTIFY_GRAY   = "#535353"
ACCENT         = "#1DB954"

plt.rcParams.update({
    "figure.facecolor":  SPOTIFY_BLACK,
    "axes.facecolor":    SPOTIFY_DARK,
    "axes.edgecolor":    SPOTIFY_GRAY,
    "axes.labelcolor":   "white",
    "axes.titlecolor":   "white",
    "xtick.color":       "white",
    "ytick.color":       "white",
    "text.color":        "white",
    "grid.color":        SPOTIFY_GRAY,
    "grid.alpha":        0.3,
    "font.family":       "DejaVu Sans",
    "axes.titlesize":    13,
    "axes.labelsize":    11,
})


def get_conn():
    return sqlite3.connect(DB_PATH)


# ── 1. Weekly Listening Hours ─────────────────────────────────────────────────
def plot_weekly_hours():
    df = pd.read_sql("""
        SELECT date, SUM(minutes_played)/60.0 AS hours
        FROM streams
        GROUP BY date
    """, get_conn())
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").resample("W").sum().reset_index()

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(df["date"], df["hours"], alpha=0.25, color=ACCENT)
    ax.plot(df["date"], df["hours"], color=ACCENT, linewidth=2)

    # Rolling 4-week avg
    df["rolling"] = df["hours"].rolling(4, center=True).mean()
    ax.plot(df["date"], df["rolling"], color="white", linewidth=1.5,
            linestyle="--", label="4-week avg")

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.yaxis.set_major_formatter(mticker.FormatStrFormatter("%.0fh"))
    ax.set_title("Weekly Listening Hours", fontweight="bold", pad=12)
    ax.set_xlabel("Week")
    ax.set_ylabel("Hours")
    ax.legend(framealpha=0.2)
    ax.grid(axis="y")
    fig.tight_layout()
    path = OUT_DIR / "1_weekly_hours.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── 2. Heatmap: Hour × Weekday ────────────────────────────────────────────────
def plot_hour_weekday_heatmap():
    df = pd.read_sql("""
        SELECT weekday, hour, SUM(minutes_played)/60.0 AS hours
        FROM streams
        GROUP BY weekday, hour
    """, get_conn())

    pivot = df.pivot(index="weekday", columns="hour", values="hours").fillna(0)
    pivot.index = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]

    fig, ax = plt.subplots(figsize=(14, 4))
    sns.heatmap(
        pivot, ax=ax,
        cmap=sns.light_palette(ACCENT, as_cmap=True),
        linewidths=0.4, linecolor=SPOTIFY_BLACK,
        cbar_kws={"label": "Hours", "shrink": 0.8},
    )
    ax.set_title("Listening Intensity: Hour of Day × Day of Week", fontweight="bold", pad=12)
    ax.set_xlabel("Hour of Day (0 = midnight)")
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)
    fig.tight_layout()
    path = OUT_DIR / "2_hour_weekday_heatmap.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── 3. Heatmap: Month × Hour ──────────────────────────────────────────────────
def plot_month_hour_heatmap():
    df = pd.read_sql("""
        SELECT month, hour, SUM(minutes_played)/60.0 AS hours
        FROM streams
        GROUP BY month, hour
    """, get_conn())

    pivot = df.pivot(index="month", columns="hour", values="hours").fillna(0)
    month_labels = {1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
                    7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"}
    pivot.index = [month_labels[m] for m in pivot.index]

    fig, ax = plt.subplots(figsize=(14, 5))
    sns.heatmap(
        pivot, ax=ax,
        cmap=sns.light_palette(ACCENT, as_cmap=True),
        linewidths=0.4, linecolor=SPOTIFY_BLACK,
        cbar_kws={"label": "Hours", "shrink": 0.8},
    )
    ax.set_title("Seasonal Listening Patterns: Month × Hour of Day", fontweight="bold", pad=12)
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("")
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)
    fig.tight_layout()
    path = OUT_DIR / "3_month_hour_heatmap.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── 4. Top 12 Artists ─────────────────────────────────────────────────────────
def plot_top_artists():
    df = pd.read_sql("""
        SELECT artist, SUM(minutes_played)/60.0 AS hours
        FROM streams
        GROUP BY artist
        ORDER BY hours DESC
        LIMIT 12
    """, get_conn())

    fig, ax = plt.subplots(figsize=(10, 6))
    bars = ax.barh(df["artist"][::-1], df["hours"][::-1],
                   color=ACCENT, edgecolor="none")

    # Value labels
    for bar, val in zip(bars, df["hours"][::-1]):
        ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height()/2,
                f"{val:.0f}h", va="center", fontsize=9, color="white")

    ax.set_title("Top 12 Artists by Total Listening Time", fontweight="bold", pad=12)
    ax.set_xlabel("Hours")
    ax.set_xlim(0, df["hours"].max() * 1.15)
    ax.grid(axis="x")
    fig.tight_layout()
    path = OUT_DIR / "4_top_artists.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── 5. Skip Rate by Hour ──────────────────────────────────────────────────────
def plot_skip_rate_by_hour():
    df = pd.read_sql("""
        SELECT hour,
               AVG(skipped)*100 AS skip_pct,
               COUNT(*)         AS total_plays
        FROM streams
        GROUP BY hour
        ORDER BY hour
    """, get_conn())

    fig, ax1 = plt.subplots(figsize=(12, 4))
    ax2 = ax1.twinx()

    ax1.bar(df["hour"], df["skip_pct"], color=ACCENT, alpha=0.7, zorder=2)
    ax2.plot(df["hour"], df["total_plays"], color="white", linewidth=1.5,
             linestyle="--", zorder=3, label="Play count")
    ax2.set_ylabel("Play Count", color="white")
    ax2.tick_params(colors="white")

    ax1.set_title("Skip Rate & Play Volume by Hour of Day", fontweight="bold", pad=12)
    ax1.set_xlabel("Hour of Day")
    ax1.set_ylabel("Skip Rate (%)")
    ax1.set_xticks(range(24))
    ax1.yaxis.set_major_formatter(mticker.PercentFormatter())
    ax1.grid(axis="y", alpha=0.3)
    ax2.legend(loc="upper left", framealpha=0.2)
    fig.tight_layout()
    path = OUT_DIR / "5_skip_rate_by_hour.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── 6. Cumulative Hours ───────────────────────────────────────────────────────
def plot_cumulative_hours():
    df = pd.read_sql("""
        SELECT date, SUM(minutes_played)/60.0 AS hours
        FROM streams
        GROUP BY date
        ORDER BY date
    """, get_conn())
    df["date"] = pd.to_datetime(df["date"])
    df["cumulative"] = df["hours"].cumsum()

    fig, ax = plt.subplots(figsize=(12, 4))
    ax.fill_between(df["date"], df["cumulative"], alpha=0.2, color=ACCENT)
    ax.plot(df["date"], df["cumulative"], color=ACCENT, linewidth=2.5)

    # Milestone annotations
    for milestone in [100, 250, 500, 750]:
        idx = (df["cumulative"] - milestone).abs().idxmin()
        row = df.loc[idx]
        ax.axhline(milestone, color=SPOTIFY_GRAY, linewidth=0.8, linestyle=":")
        ax.annotate(f"{milestone}h", xy=(df["date"].iloc[0], milestone),
                    xytext=(4, 4), textcoords="offset points",
                    fontsize=8, color=SPOTIFY_GRAY)

    total = df["cumulative"].iloc[-1]
    ax.annotate(f"  {total:.0f}h total",
                xy=(df["date"].iloc[-1], total),
                fontsize=10, color="white", fontweight="bold")

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b '%y"))
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.set_title("Cumulative Listening Hours Over the Year", fontweight="bold", pad=12)
    ax.set_xlabel("Date")
    ax.set_ylabel("Total Hours")
    ax.grid(axis="y")
    fig.tight_layout()
    path = OUT_DIR / "6_cumulative_hours.png"
    fig.savefig(path, dpi=150, bbox_inches="tight", facecolor=SPOTIFY_BLACK)
    plt.close()
    print(f"  Saved: {path.name}")


# ── Main ──────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating charts...\n")
    plot_weekly_hours()
    plot_hour_weekday_heatmap()
    plot_month_hour_heatmap()
    plot_top_artists()
    plot_skip_rate_by_hour()
    plot_cumulative_hours()
    print(f"\n✓ All charts saved to: {OUT_DIR}")
