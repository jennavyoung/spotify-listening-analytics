# 🎵 Spotify Listening Analytics

An end-to-end data analysis project exploring **1 year of personal Spotify streaming history** — from raw JSON to a SQLite database to behavioral pattern visualizations.

![Weekly Hours](charts/1_weekly_hours.png)

---

## 📊 Project Overview

This project analyzes **29,213 streaming events** spanning March 2025 – March 2026, uncovering patterns in listening behavior across time of day, day of week, season, and artist preference.

| Metric | Value |
|---|---|
| Total streams analyzed | 29,213 |
| Total listening time | 830 hours |
| Date range | Mar 2025 – Mar 2026 |
| Skip rate | ~50% |
| Top artist | Sturgill Simpson (1,519 plays) |

---

## 🛠️ Tech Stack

- **Python** — pandas, matplotlib, seaborn
- **SQLite** — local relational database with indexed schema
- **SQL** — window functions, aggregations, time-based grouping

---

## 📁 Project Structure

```
spotify-listening-analytics/
├── load_to_sqlite.py       # ETL pipeline: JSON → SQLite
├── spotify_analysis.py     # SQL queries + chart generation
├── requirements.txt
├── data/                   # Raw JSON (gitignored)
└── charts/                 # Output visualizations
```

---

## 🔄 ETL Pipeline

`load_to_sqlite.py` ingests Spotify's raw JSON export and loads it into a normalized SQLite database with engineered time features:

- Parses `endTime` into `date`, `year`, `month`, `week`, `weekday`, `hour`
- Derives `minutes_played` and a boolean `skipped` flag (plays < 30s)
- Creates indexes on all analytical columns for fast querying

---

## 📈 Visualizations

### Listening Intensity: Hour × Day of Week
![Hour Weekday Heatmap](charts/2_hour_weekday_heatmap.png)

### Seasonal Patterns: Month × Hour of Day
![Month Hour Heatmap](charts/3_month_hour_heatmap.png)

### Top 12 Artists by Total Listening Time
![Top Artists](charts/4_top_artists.png)

### Skip Rate & Play Volume by Hour
![Skip Rate](charts/5_skip_rate_by_hour.png)

### Cumulative Listening Hours
![Cumulative Hours](charts/6_cumulative_hours.png)

---

## 🚀 How to Run

1. **Clone the repo**
   ```bash
   git clone https://github.com/jennavyoung/spotify-listening-analytics.git
   cd spotify-listening-analytics
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Add your Spotify data**
   - Request your data at: spotify.com/account/privacy
   - Place `StreamingHistory_music_*.json` files in the `data/` folder

4. **Run the ETL pipeline**
   ```bash
   python load_to_sqlite.py
   ```

5. **Generate visualizations**
   ```bash
   python spotify_analysis.py
   ```

---

## 💡 Key Findings

- Listening peaks on **weekday evenings (6–9 PM)** and **weekend afternoons**
- Skip rate is highest in the early morning, suggesting more passive/background listening at night
- **Sturgill Simpson** accounts for nearly double the plays of the #2 artist
- Cumulative listening crossed **500 hours** by late summer

---

## 📬 Contact

**Jenna Young** — [github.com/jennavyoung](https://github.com/jennavyoung)
