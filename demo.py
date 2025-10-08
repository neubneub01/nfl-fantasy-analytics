#!/usr/bin/env python3
"""
Demo script showing NFL advanced stats collection capabilities.
"""

from nfl_data_collector import NFLDataCollector
from tabulate import tabulate

def demo():
    print("="*70)
    print("NFL ADVANCED STATS COLLECTOR - DEMO")
    print("="*70)
    
    collector = NFLDataCollector()
    
    print("\n1. Fetching Next Gen Stats (Receiving) for 2024...")
    print("-" * 70)
    
    ngs_receiving = collector.get_next_gen_stats('receiving', [2024])
    
    print(f"\nTotal players: {len(ngs_receiving)}")
    print(f"Columns available: {len(ngs_receiving.columns)}")
    
    if len(ngs_receiving) > 0:
        required_cols = ['player_display_name', 'team_abbr', 'avg_separation', 'avg_cushion', 'avg_yac']
        available_cols = [c for c in required_cols if c in ngs_receiving.columns]
        
        if 'avg_separation' in ngs_receiving.columns and available_cols:
            top_separation = ngs_receiving.nlargest(5, 'avg_separation')[available_cols]
            print("\nTop 5 WRs by Average Separation (yards):")
            print(tabulate(top_separation, headers='keys', tablefmt='grid', showindex=False))
        else:
            print(f"\nAvailable columns: {', '.join(ngs_receiving.columns.tolist())}")
    
    print("\n" + "="*70)
    print("\n2. Fetching Weekly Stats for 2024...")
    print("-" * 70)
    
    weekly = collector.get_weekly_stats([2024])
    
    print(f"\nTotal records: {len(weekly)}")
    print(f"Columns: {', '.join(weekly.columns[:10].tolist())}...")
    
    if 'position' in weekly.columns and 'passing_yards' in weekly.columns:
        required_cols = ['player_display_name', 'recent_team', 'week', 'passing_yards', 'passing_tds', 'completions', 'attempts']
        available_cols = [c for c in required_cols if c in weekly.columns]
        
        qb_stats = weekly[weekly['position'] == 'QB'].nlargest(5, 'passing_yards')[available_cols]
        
        if len(qb_stats) > 0:
            print("\nTop 5 QB Performances by Passing Yards:")
            print(tabulate(qb_stats, headers='keys', tablefmt='grid', showindex=False))
    else:
        print(f"\nWeekly stats columns: {', '.join(weekly.columns[:15].tolist())}...")
    
    print("\n" + "="*70)
    print("\n3. Fetching Team Descriptions...")
    print("-" * 70)
    
    teams = collector.get_team_descriptions()
    print(f"\nTotal teams: {len(teams)}")
    
    if len(teams) > 0:
        required_cols = ['team_abbr', 'team_name', 'team_conf', 'team_division']
        available_cols = [c for c in required_cols if c in teams.columns]
        
        if available_cols:
            sample_teams = teams[available_cols].head(8)
            print("\nSample Teams:")
            print(tabulate(sample_teams, headers='keys', tablefmt='grid', showindex=False))
        else:
            print(f"\nTeam columns: {', '.join(teams.columns.tolist())}")
    
    print("\n" + "="*70)
    print("\n4. Fetching Seasonal Stats for 2024...")
    print("-" * 70)
    
    seasonal = collector.get_seasonal_stats([2024])
    
    if len(seasonal) > 0:
        cols = seasonal.columns.tolist()
        print(f"\nTotal player seasons: {len(seasonal)}")
        
        if 'rushing_yards' in cols:
            display_cols = [c for c in ['player_name', 'position', 'team', 'rushing_yards', 'rushing_tds'] if c in cols]
            top_rushers = seasonal.nlargest(5, 'rushing_yards')[display_cols]
            print("\nTop 5 Rushers by Yards:")
            print(tabulate(top_rushers, headers='keys', tablefmt='grid', showindex=False))
    
    print("\n" + "="*70)
    print("\nDEMO COMPLETE!")
    print("\nAvailable Advanced Stats Include:")
    print("- Next Gen Stats (separation, cushion, YAC over expected)")
    print("- EPA (Expected Points Added)")
    print("- WPA (Win Probability Added)")
    print("- FTN Charting (play action, blitz, pressure types)")
    print("- Play-by-Play (390+ columns of data)")
    print("- Injury reports, depth charts, rosters, schedules")
    print("\nRun 'python main.py' for the full interactive menu!")
    print("="*70)

if __name__ == "__main__":
    demo()
