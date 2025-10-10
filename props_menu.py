#!/usr/bin/env python3
from props_analyzer import PropsAnalyzer
from tabulate import tabulate
import pandas as pd

def display_projections(df: pd.DataFrame):
    """Display fantasy projections in a nice format."""
    if df.empty:
        print("No projections available.")
        return
    
    print(f"\n{'='*80}")
    print("VEGAS-IMPLIED FANTASY PROJECTIONS (PPR)")
    print(f"{'='*80}")
    print(f"Total players: {len(df)}\n")
    
    display_data = []
    
    for _, row in df.iterrows():
        player = row.get('player_name', 'Unknown')
        total = row.get('total_points', 0)
        
        rush_pts = row.get('rushing_yards_pts', 0)
        rec_pts = row.get('receiving_yards_pts', 0)
        recp_pts = row.get('receptions_pts', 0)
        td_pts = row.get('touchdown_pts', 0)
        pass_pts = row.get('passing_yards_pts', 0)
        pass_td_pts = row.get('passing_tds_pts', 0)
        
        display_data.append({
            'Player': player,
            'Total': f"{total:.1f}",
            'Rush': f"{rush_pts:.1f}" if rush_pts > 0 else '-',
            'Rec': f"{rec_pts:.1f}" if rec_pts > 0 else '-',
            'Recp': f"{recp_pts:.1f}" if recp_pts > 0 else '-',
            'TD': f"{td_pts:.1f}" if td_pts > 0 else '-',
            'Pass': f"{pass_pts:.1f}" if pass_pts > 0 else '-',
            'PassTD': f"{pass_td_pts:.1f}" if pass_td_pts > 0 else '-'
        })
    
    print(tabulate(display_data, headers='keys', tablefmt='grid'))
    
    print("\n💡 These projections are derived from Vegas betting lines")
    print("   Higher projected players = Vegas expects strong performance")

def main():
    print("\n" + "="*80)
    print("NFL PLAYER PROPS & FANTASY PROJECTIONS ANALYZER")
    print("="*80)
    
    print("\nScoring Format:")
    print("1. PPR (1 point per reception)")
    print("2. Half-PPR (0.5 points per reception)")
    print("3. Standard (no reception points)")
    
    format_choice = input("\nSelect format (1-3, default=1): ").strip() or '1'
    
    scoring_map = {'1': 'ppr', '2': 'half_ppr', '3': 'standard'}
    scoring = scoring_map.get(format_choice, 'ppr')
    
    analyzer = PropsAnalyzer(scoring_format=scoring)
    
    print(f"\n🎯 Using {scoring.upper()} scoring")
    print("\nFetching live player props and projections...")
    print("(This uses your The Odds API free tier)\n")
    
    try:
        projections = analyzer.find_best_values(min_projection=5.0)
        
        if not projections.empty:
            display_projections(projections)
            
            export = input("\nExport to CSV? (y/n): ").strip().lower()
            if export == 'y':
                filename = input("Filename (default: props_projections.csv): ").strip() or "props_projections.csv"
                projections.to_csv(filename, index=False)
                print(f"✅ Exported to {filename}")
        else:
            print("⚠️  No projections available. Check API key and try again.")
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        print("\nTroubleshooting:")
        print("1. Check your ODDS_API_KEY is set correctly")
        print("2. Verify you have remaining API calls at https://the-odds-api.com/account/")
        print("3. Make sure there are upcoming NFL games with props available")

if __name__ == "__main__":
    main()
