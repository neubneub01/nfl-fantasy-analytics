#!/usr/bin/env python3
from props_analyzer import PropsAnalyzer
from tabulate import tabulate
import pandas as pd

def display_projections(df: pd.DataFrame, year: str = "2025"):
    """Display fantasy projections with value scores."""
    if df.empty:
        print("No projections available.")
        return
    
    print(f"\n{'='*100}")
    print(f"VEGAS PROJECTIONS vs {year} PERFORMANCE - VALUE ANALYSIS")
    print(f"{'='*100}")
    print(f"Total players analyzed: {len(df)}\n")
    
    display_data = []
    
    for _, row in df.iterrows():
        player = row.get('player_name', 'Unknown')
        total = row.get('vegas_total', 0)
        value = row.get('overall_value', 0)
        
        rush_pts = row.get('rush_pts', 0)
        rec_pts = row.get('rec_pts', 0)
        recp_pts = row.get('recp_pts', 0)
        td_pts = row.get('td_pts', 0)
        
        rush_val = row.get('rush_value')
        rec_val = row.get('rec_value')
        recp_val = row.get('recp_value')
        
        value_str = f"{value:+.0f}%" if value != 0 else "-"
        
        indicator = "🔥" if value > 10 else "✅" if value > 0 else "⚠️" if value < -10 else ""
        
        display_data.append({
            '': indicator,
            'Player': player[:22],
            'Vegas': f"{total:.1f}",
            'Value': value_str,
            'Rush': f"{rush_pts:.1f}" if rush_pts > 0 else '-',
            'RVal': f"{rush_val:+.0f}%" if rush_val else '-',
            'Rec': f"{rec_pts:.1f}" if rec_pts > 0 else '-',
            'RVal.1': f"{rec_val:+.0f}%" if rec_val else '-'
        })
    
    print(tabulate(display_data, headers='keys', tablefmt='grid'))
    
    print(f"\n📊 Value Score = % Difference (Player's {year} Avg vs Vegas Line)")
    print("   🔥 +10% or more = Strong value (player trending above line)")
    print("   ✅ Positive = Player exceeds Vegas expectation")
    print("   ⚠️ -10% or less = Caution (player underperforms line)")
    
    if year == "2025":
        print("\n💡 Live Data: 2025 Next Gen Stats (Weeks 1-5) vs Week 6 Vegas Lines")
    else:
        print(f"\n💡 Historical Reference: {year} Next Gen Stats for comparison")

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
    
    print("\nWhich analysis would you like?")
    print("1. Live 2025 Analysis (Current season, Weeks 1-5)")
    print("2. Historical 2024 Reference (Last season)")
    print("3. Both (side-by-side comparison)")
    
    analysis_choice = input("\nSelect option (1-3, default=1): ").strip() or "1"
    
    print("\nFetching live player props and projections...")
    print("(This uses your The Odds API free tier)\n")
    
    try:
        if analysis_choice == "1":
            projections = analyzer.find_best_values(min_projection=5.0, year=2025)
            if not projections.empty:
                display_projections(projections, year="2025")
        elif analysis_choice == "2":
            projections = analyzer.find_best_values(min_projection=5.0, year=2024)
            if not projections.empty:
                display_projections(projections, year="2024")
        elif analysis_choice == "3":
            print("\n2025 LIVE ANALYSIS:")
            projections_2025 = analyzer.find_best_values(min_projection=5.0, year=2025)
            if not projections_2025.empty:
                display_projections(projections_2025, year="2025")
            
            print("\n\n2024 HISTORICAL REFERENCE:")
            projections_2024 = analyzer.find_best_values(min_projection=5.0, year=2024)
            if not projections_2024.empty:
                display_projections(projections_2024, year="2024")
            projections = projections_2025
        else:
            projections = analyzer.find_best_values(min_projection=5.0, year=2025)
            if not projections.empty:
                display_projections(projections, year="2025")
        
        if not projections.empty:
            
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
