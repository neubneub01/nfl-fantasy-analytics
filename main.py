#!/usr/bin/env python3
import sys
from nfl_data_collector import NFLDataCollector
from tabulate import tabulate
import pandas as pd

def display_menu():
    """Display the main menu."""
    print("\n" + "="*60)
    print("NFL ADVANCED STATS DATA COLLECTOR")
    print("="*60)
    print("\nAvailable Data Sources:")
    print("\n1. Next Gen Stats (Passing)")
    print("2. Next Gen Stats (Receiving)")
    print("3. Next Gen Stats (Rushing)")
    print("4. Weekly Player Stats")
    print("5. Seasonal Player Stats")
    print("6. Play-by-Play Data (EPA, WPA, etc.)")
    print("7. Snap Counts")
    print("8. FTN Charting Data (Advanced)")
    print("9. Depth Charts")
    print("10. Injury Reports")
    print("11. Team Descriptions")
    print("12. Schedules & Results")
    print("13. Team Rosters")
    print("14. NFL Draft Picks")
    print("15. Pro Football Reference Stats")
    print("\n🎲 16. Player Props & Fantasy Projections (Vegas Lines)")
    print("\n0. Exit")
    print("="*60)

def get_years():
    """Prompt user for years to fetch."""
    current_year = 2025
    print(f"\nEnter years (comma-separated, e.g., 2024,2025)")
    print(f"Available years: 1999-{current_year}")
    
    years_input = input("Years: ").strip()
    
    if not years_input:
        return [current_year]
    
    try:
        years = [int(y.strip()) for y in years_input.split(',')]
        valid_years = [y for y in years if 1999 <= y <= current_year]
        
        if not valid_years:
            print(f"No valid years provided. Using {current_year}.")
            return [current_year]
        
        return valid_years
    except ValueError:
        print("Invalid input. Using current year.")
        return [current_year]

def display_dataframe(df: pd.DataFrame, title: str):
    """Display dataframe in a nice format."""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(f"Total rows: {len(df)}")
    print(f"Total columns: {len(df.columns)}")
    
    if len(df) == 0:
        print("No data available.")
        return
    
    print("\nFirst 10 rows:")
    try:
        if len(df.columns) > 10:
            display_cols = df.columns[:10].tolist()
            print(f"Showing first 10 columns out of {len(df.columns)}")
            print(tabulate(df[display_cols].head(10), headers='keys', tablefmt='grid'))
        else:
            print(tabulate(df.head(10), headers='keys', tablefmt='grid'))
    except Exception as e:
        print(f"Error displaying data: {e}")
        print("Sample data (first 5 rows):")
        print(df.head())
    
    print(f"\nAll columns: {', '.join(df.columns.tolist())}")

def export_data(df: pd.DataFrame, collector: NFLDataCollector):
    """Export data to file."""
    print("\nExport Options:")
    print("1. CSV")
    print("2. JSON")
    print("3. Skip export")
    
    choice = input("\nSelect export format (1-3): ").strip()
    
    if choice == '1':
        filename = input("Enter filename (e.g., stats.csv): ").strip()
        if not filename:
            filename = "nfl_stats.csv"
        collector.export_to_csv(df, filename)
    elif choice == '2':
        filename = input("Enter filename (e.g., stats.json): ").strip()
        if not filename:
            filename = "nfl_stats.json"
        collector.export_to_json(df, filename)

def main():
    collector = NFLDataCollector()
    
    while True:
        display_menu()
        choice = input("\nSelect an option (0-15): ").strip()
        
        if choice == '0':
            print("\nExiting...")
            sys.exit(0)
        
        df = None
        title = ""
        
        try:
            if choice == '1':
                years = get_years()
                df = collector.get_next_gen_stats('passing', years)
                title = f"Next Gen Stats - Passing ({', '.join(map(str, years))})"
            
            elif choice == '2':
                years = get_years()
                df = collector.get_next_gen_stats('receiving', years)
                title = f"Next Gen Stats - Receiving ({', '.join(map(str, years))})"
            
            elif choice == '3':
                years = get_years()
                df = collector.get_next_gen_stats('rushing', years)
                title = f"Next Gen Stats - Rushing ({', '.join(map(str, years))})"
            
            elif choice == '4':
                years = get_years()
                stat_type = input("Stat type (pass/rush/rec or leave empty for all): ").strip() or None
                df = collector.get_weekly_stats(years, stat_type)
                title = f"Weekly Stats ({', '.join(map(str, years))})"
            
            elif choice == '5':
                years = get_years()
                stat_type = input("Stat type (pass/rush/rec or leave empty for all): ").strip() or None
                df = collector.get_seasonal_stats(years, stat_type)
                title = f"Seasonal Stats ({', '.join(map(str, years))})"
            
            elif choice == '6':
                years = get_years()
                print("\nWARNING: Play-by-play data is VERY large (390+ columns)")
                confirm = input("Continue? (y/n): ").strip().lower()
                if confirm == 'y':
                    df = collector.get_play_by_play(years)
                    title = f"Play-by-Play Data ({', '.join(map(str, years))})"
            
            elif choice == '7':
                years = get_years()
                df = collector.get_snap_counts(years)
                title = f"Snap Counts ({', '.join(map(str, years))})"
            
            elif choice == '8':
                years = get_years()
                df = collector.get_ftn_data(years)
                title = f"FTN Charting Data ({', '.join(map(str, years))})"
            
            elif choice == '9':
                years = get_years()
                df = collector.get_depth_charts(years)
                title = f"Depth Charts ({', '.join(map(str, years))})"
            
            elif choice == '10':
                years = get_years()
                df = collector.get_injuries(years)
                title = f"Injury Reports ({', '.join(map(str, years))})"
            
            elif choice == '11':
                df = collector.get_team_descriptions()
                title = "Team Descriptions"
            
            elif choice == '12':
                years = get_years()
                df = collector.get_schedules(years)
                title = f"Schedules & Results ({', '.join(map(str, years))})"
            
            elif choice == '13':
                years = get_years()
                df = collector.get_rosters(years)
                title = f"Team Rosters ({', '.join(map(str, years))})"
            
            elif choice == '14':
                years = get_years()
                df = collector.get_draft_picks(years)
                title = f"NFL Draft Picks ({', '.join(map(str, years))})"
            
            elif choice == '15':
                years = get_years()
                s_type = input("PFR stat type (pass/rush/rec): ").strip().lower()
                if s_type in ['pass', 'rush', 'rec']:
                    df = collector.get_seasonal_pfr(s_type, years)
                    title = f"PFR Seasonal {s_type.title()} Stats ({', '.join(map(str, years))})"
                else:
                    print("Invalid stat type.")
            
            elif choice == '16':
                print("\n🎲 Launching Player Props Analyzer...")
                print("This will fetch live Vegas odds and calculate fantasy projections.\n")
                import subprocess
                subprocess.run(['python', 'props_menu.py'])
                continue
            
            else:
                print("Invalid option. Please try again.")
                continue
            
            if df is not None and not df.empty:
                display_dataframe(df, title)
                
                search = input("\nSearch for a player? (y/n): ").strip().lower()
                if search == 'y':
                    player_name = input("Enter player name: ").strip()
                    filtered_df = collector.search_player(player_name, df)
                    if not filtered_df.empty:
                        display_dataframe(filtered_df, f"Search Results: {player_name}")
                        export_data(filtered_df, collector)
                    else:
                        print(f"No results found for '{player_name}'")
                else:
                    export_data(df, collector)
            elif df is not None:
                print("No data returned for this query.")
        
        except KeyError as e:
            print(f"\nData structure error: {e}")
            print("The data returned may have a different format than expected.")
            print("Try exporting the raw data to examine its structure.")
        except Exception as e:
            print(f"\nError occurred: {e}")
            print("Please try again with different options or years.")
        
        input("\nPress Enter to continue...")

if __name__ == "__main__":
    main()
