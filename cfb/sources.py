"""College football data sources (all free, no keys).

    play-by-play  sportsdataverse `espn_cfb_pbp` release: ESPN plays with EPA, updated weekly
    schedules     cfbfastR-data: FBS flags (home_division/away_division), neutral sites, dates, results
Both are fetched to data/cfb/cache/ (git-ignored) and refreshed when older than a few hours.
"""
from __future__ import annotations

import os
import time

import pandas as pd

from nba.http import get

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data", "cfb")
CACHE = os.path.join(DATA, "cache")
PBP_URL = "https://github.com/sportsdataverse/sportsdataverse-data/releases/download/espn_cfb_pbp/play_by_play_{y}.parquet"
SCHED_URL = "https://raw.githubusercontent.com/sportsdataverse/cfbfastR-data/main/schedules/csv/cfb_schedules_{y}.csv"
PBP_COLS = ["game_id", "week", "seasonType", "pos_team_id", "def_pos_team_id", "EPA", "rush", "pass", "scrimmage_play",
            "passer_player_name", "rusher_player_name", "receiver_player_name", "sack"]
MAX_AGE = 3 * 3600


def _fetch(url: str, path: str, refresh: bool) -> str:
    fresh = os.path.exists(path) and time.time() - os.path.getmtime(path) < MAX_AGE
    if refresh and not fresh or not os.path.exists(path):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        body = get(url, want="bytes", timeout=120, retries=2)
        if not body:
            raise RuntimeError(f"empty download: {url}")
        with open(path + ".tmp", "wb") as f:
            f.write(body)
        os.replace(path + ".tmp", path)
    return path


# Postseason (bowls + CFP; owner Nov 29 2026): both sources number it "week 1" (ESPN seasontype 3). It becomes board
# week POST_OFFSET + n so it sorts after every regular week (stats "as of a week" and the last 3 stay in order).
POST_OFFSET = 20


def is_post_week(week) -> bool:
    return week is not None and int(week) > POST_OFFSET


def week_label(week) -> str:
    return "–" if week is None else ("Bowls & CFP" if is_post_week(week) else f"Week {int(week)}")


def pbp(season: int, refresh: bool = True) -> pd.DataFrame:
    p = _fetch(PBP_URL.format(y=season), os.path.join(CACHE, f"pbp_{season}.parquet"), refresh)
    df = pd.read_parquet(p, columns=PBP_COLS)
    post = df["seasonType"].astype(str).isin(["3", "3.0", "postseason"])
    if post.any():
        df.loc[post, "week"] = df.loc[post, "week"] + POST_OFFSET
    return df


def schedule(season: int, refresh: bool = True) -> pd.DataFrame:
    p = _fetch(SCHED_URL.format(y=season), os.path.join(CACHE, f"sched_{season}.csv"), refresh)
    s = pd.read_csv(p)
    s = s[s["season_type"].isin(["regular", "postseason"])].copy()
    post = s["season_type"] == "postseason"
    s.loc[post, "week"] = s.loc[post, "week"] + POST_OFFSET
    return s


def fbs_ids(sched: pd.DataFrame) -> set:
    return set(sched.loc[sched["home_division"] == "fbs", "home_id"].astype(int)) | \
        set(sched.loc[sched["away_division"] == "fbs", "away_id"].astype(int))
