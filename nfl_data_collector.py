import nfl_data_py as nfl
import pandas as pd
from typing import List, Optional
import json

class NFLDataCollector:
    """
    Collect advanced NFL statistics using nfl-data-py.
    Supports Next Gen Stats, EPA, WPA, FTN charting, and more.
    """
    
    def __init__(self):
        self.available_years = list(range(1999, 2026))
    
    def get_next_gen_stats(self, stat_type: str, years: List[int]):
        """
        Fetch Next Gen Stats (official NFL tracking data).
        
        stat_type options:
        - 'passing': QB metrics (time to throw, completion %, etc.)
        - 'receiving': WR metrics (avg separation, cushion, YAC, etc.)
        - 'rushing': RB metrics (rush yards over expected, efficiency, etc.)
        """
        print(f"Fetching Next Gen Stats ({stat_type}) for years: {years}")
        return nfl.import_ngs_data(stat_type, years)
    
    def get_weekly_stats(self, years: List[int], stat_type: Optional[str] = None):
        """
        Fetch weekly player stats.
        
        stat_type options: 'pass', 'rush', 'rec' or None for all
        """
        print(f"Fetching weekly stats for years: {years}")
        return nfl.import_weekly_data(years, stat_type)
    
    def get_seasonal_stats(self, years: List[int], stat_type: Optional[str] = None):
        """
        Fetch seasonal player stats.
        
        stat_type options: 'pass', 'rush', 'rec' or None for all
        """
        print(f"Fetching seasonal stats for years: {years}")
        if stat_type:
            return nfl.import_seasonal_data(years, stat_type)
        return nfl.import_seasonal_data(years)
    
    def get_play_by_play(self, years: List[int]):
        """
        Fetch play-by-play data with advanced metrics.
        
        Includes: EPA, WPA, completion probability, win probability, and 390+ columns
        """
        print(f"Fetching play-by-play data for years: {years}")
        return nfl.import_pbp_data(years)
    
    def get_snap_counts(self, years: List[int]):
        """
        Fetch player snap counts by game.
        """
        print(f"Fetching snap counts for years: {years}")
        return nfl.import_snap_counts(years)
    
    def get_ftn_data(self, years: List[int]):
        """
        Fetch FTN charting data (manually charted advanced play data).
        
        Includes: QB location, play action, blitz detection, pressure types, etc.
        """
        print(f"Fetching FTN charting data for years: {years}")
        return nfl.import_ftn_data(years)
    
    def get_depth_charts(self, years: List[int]):
        """
        Fetch team depth charts.
        """
        print(f"Fetching depth charts for years: {years}")
        return nfl.import_depth_charts(years)
    
    def get_injuries(self, years: List[int]):
        """
        Fetch injury reports.
        """
        print(f"Fetching injury data for years: {years}")
        return nfl.import_injuries(years)
    
    def get_team_descriptions(self):
        """
        Fetch team info (abbreviations, locations, colors, etc.)
        """
        print("Fetching team descriptions...")
        return nfl.import_team_desc()
    
    def get_schedules(self, years: List[int]):
        """
        Fetch game schedules with results.
        """
        print(f"Fetching schedules for years: {years}")
        return nfl.import_schedules(years)
    
    def get_rosters(self, years: List[int]):
        """
        Fetch team rosters.
        """
        print(f"Fetching rosters for years: {years}")
        return nfl.import_rosters(years)
    
    def get_draft_picks(self, years: List[int]):
        """
        Fetch NFL draft picks.
        """
        print(f"Fetching draft picks for years: {years}")
        return nfl.import_draft_picks(years)
    
    def get_draft_values(self):
        """
        Fetch draft pick value chart.
        """
        print("Fetching draft pick values...")
        return nfl.import_draft_values()
    
    def get_seasonal_pfr(self, s_type: str, years: List[int]):
        """
        Fetch Pro Football Reference seasonal stats.
        
        s_type options: 'pass', 'rec', 'rush'
        """
        print(f"Fetching PFR seasonal {s_type} stats for years: {years}")
        return nfl.import_seasonal_pfr(s_type, years)
    
    def search_player(self, player_name: str, df: pd.DataFrame) -> pd.DataFrame:
        """
        Search for a player in a dataframe.
        """
        name_columns = [col for col in df.columns if 'name' in col.lower()]
        
        if not name_columns:
            print("No name column found in dataframe")
            return pd.DataFrame()
        
        mask = False
        for col in name_columns:
            mask = mask | df[col].str.contains(player_name, case=False, na=False)
        
        return df[mask]
    
    def export_to_csv(self, df: pd.DataFrame, filename: str):
        """
        Export dataframe to CSV.
        """
        df.to_csv(filename, index=False)
        print(f"Exported to {filename}")
    
    def export_to_json(self, df: pd.DataFrame, filename: str):
        """
        Export dataframe to JSON.
        """
        df.to_json(filename, orient='records', indent=2)
        print(f"Exported to {filename}")
