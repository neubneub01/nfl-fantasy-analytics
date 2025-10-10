import pandas as pd
from nfl_data_collector import NFLDataCollector
from odds_collector import OddsCollector
from fantasy_projections import FantasyProjector
from typing import Dict, Optional

class PropsAnalyzer:
    """
    Analyze player props against actual NFL advanced stats.
    """
    
    def __init__(self, scoring_format: str = 'ppr'):
        self.nfl_collector = NFLDataCollector()
        self.odds_collector = OddsCollector()
        self.projector = FantasyProjector(scoring_format)
    
    def get_player_recent_stats(self, player_name: str, weeks: int = 4) -> Dict:
        """Get a player's recent performance stats."""
        try:
            weekly = self.nfl_collector.get_weekly_stats([2025])
            
            if weekly.empty or 'player_display_name' not in weekly.columns:
                return {}
            
            player_stats = weekly[
                weekly['player_display_name'].str.contains(player_name, case=False, na=False)
            ].copy()
            
            if player_stats.empty:
                return {}
            
            player_stats = player_stats.sort_values('week', ascending=False).head(weeks)
            
            stats_summary = {}
            
            if 'rushing_yards' in player_stats.columns:
                stats_summary['avg_rush_yds'] = player_stats['rushing_yards'].mean()
                stats_summary['max_rush_yds'] = player_stats['rushing_yards'].max()
            
            if 'receiving_yards' in player_stats.columns:
                stats_summary['avg_rec_yds'] = player_stats['receiving_yards'].mean()
                stats_summary['max_rec_yds'] = player_stats['receiving_yards'].max()
            
            if 'receptions' in player_stats.columns:
                stats_summary['avg_receptions'] = player_stats['receptions'].mean()
            
            if 'rushing_tds' in player_stats.columns and 'receiving_tds' in player_stats.columns:
                total_tds = (player_stats['rushing_tds'].fillna(0) + 
                            player_stats['receiving_tds'].fillna(0))
                stats_summary['td_rate'] = (total_tds > 0).mean()
                stats_summary['avg_tds'] = total_tds.mean()
            
            stats_summary['games_analyzed'] = len(player_stats)
            
            return stats_summary
        
        except Exception as e:
            print(f"Error fetching player stats: {e}")
            return {}
    
    def calculate_value_score(self, vegas_projection: float, actual_avg: float) -> float:
        """
        Calculate a value score comparing Vegas line to actual performance.
        
        Positive score = player typically exceeds Vegas expectation
        Negative score = player typically falls short
        """
        if not actual_avg or actual_avg == 0:
            return 0.0
        
        return ((actual_avg - vegas_projection) / vegas_projection) * 100
    
    def analyze_player_props(self, player_props: Dict) -> Dict:
        """
        Analyze a player's props against their recent stats.
        """
        player_name = player_props.get('player_name', '')
        
        vegas_projection = self.projector.props_to_projection(player_props)
        
        recent_stats = self.get_player_recent_stats(player_name)
        
        analysis = {
            'player_name': player_name,
            'vegas_projection': vegas_projection.get('total_points', 0),
            'vegas_breakdown': vegas_projection.get('raw_stats', {}),
            'recent_stats': recent_stats,
            'value_scores': {}
        }
        
        if 'rush_yds_line' in player_props and 'avg_rush_yds' in recent_stats:
            analysis['value_scores']['rushing_yards'] = self.calculate_value_score(
                player_props['rush_yds_line'],
                recent_stats['avg_rush_yds']
            )
        
        if 'rec_yds_line' in player_props and 'avg_rec_yds' in recent_stats:
            analysis['value_scores']['receiving_yards'] = self.calculate_value_score(
                player_props['rec_yds_line'],
                recent_stats['avg_rec_yds']
            )
        
        if 'receptions_line' in player_props and 'avg_receptions' in recent_stats:
            analysis['value_scores']['receptions'] = self.calculate_value_score(
                player_props['receptions_line'],
                recent_stats['avg_receptions']
            )
        
        if analysis['value_scores']:
            analysis['overall_value'] = sum(analysis['value_scores'].values()) / len(analysis['value_scores'])
        else:
            analysis['overall_value'] = 0
        
        return analysis
    
    def get_all_props_with_analysis(self, bookmaker: str = 'draftkings') -> pd.DataFrame:
        """Get all player props with value analysis."""
        print("Fetching player props from The Odds API...")
        props_df = self.odds_collector.get_all_game_props()
        
        if props_df.empty:
            print("No props data available")
            return pd.DataFrame()
        
        print(f"\nAggregating props by player for {bookmaker}...")
        projections_df = self.projector.aggregate_props_by_player(props_df, bookmaker)
        
        if projections_df.empty:
            print("No projections generated")
            return pd.DataFrame()
        
        projections_df = projections_df.sort_values('total_points', ascending=False)
        
        return projections_df
    
    def find_best_values(self, min_projection: float = 10.0) -> pd.DataFrame:
        """
        Find players with best value based on props vs recent performance.
        """
        projections = self.get_all_props_with_analysis()
        
        if projections.empty:
            return pd.DataFrame()
        
        high_projections = projections[
            projections['total_points'] >= min_projection
        ].copy()
        
        return high_projections.head(20)
