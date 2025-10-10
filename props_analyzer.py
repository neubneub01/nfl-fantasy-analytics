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
        """Get a player's recent performance stats from 2024 season (last 4 weeks)."""
        stats_summary = {}
        stats_summary['data_source'] = '2024 End of Season'
        
        try:
            weekly_2024 = self.nfl_collector.get_weekly_stats([2024])
            
            if weekly_2024.empty or 'player_display_name' not in weekly_2024.columns:
                return stats_summary
            
            player_stats = weekly_2024[
                weekly_2024['player_display_name'].str.contains(player_name, case=False, na=False)
            ].sort_values('week', ascending=False).head(weeks)
            
            if player_stats.empty:
                return stats_summary
            
            if 'rushing_yards' in player_stats.columns:
                stats_summary['avg_rush_yds'] = player_stats['rushing_yards'].fillna(0).mean()
                stats_summary['max_rush_yds'] = player_stats['rushing_yards'].max()
            
            if 'receiving_yards' in player_stats.columns:
                stats_summary['avg_rec_yds'] = player_stats['receiving_yards'].fillna(0).mean()
                stats_summary['max_rec_yds'] = player_stats['receiving_yards'].max()
            
            if 'receptions' in player_stats.columns:
                stats_summary['avg_receptions'] = player_stats['receptions'].fillna(0).mean()
            
            if 'rushing_tds' in player_stats.columns and 'receiving_tds' in player_stats.columns:
                total_tds = (player_stats['rushing_tds'].fillna(0) + 
                            player_stats['receiving_tds'].fillna(0))
                stats_summary['td_rate'] = (total_tds > 0).mean()
                stats_summary['avg_tds'] = total_tds.mean()
            
            stats_summary['games_analyzed'] = len(player_stats)
            stats_summary['weeks_analyzed'] = player_stats['week'].tolist()
            
        except Exception as e:
            print(f"Error fetching player stats for {player_name}: {e}")
        
        return stats_summary
    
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
        props_df = self.odds_collector.get_all_game_props()
        
        if props_df.empty:
            return pd.DataFrame()
        
        projections_df = self.projector.aggregate_props_by_player(props_df, 'draftkings')
        
        if projections_df.empty:
            return pd.DataFrame()
        
        results = []
        
        for _, row in projections_df.iterrows():
            player_name = row.get('player_name', '')
            
            if not player_name:
                continue
            
            recent_stats = self.get_player_recent_stats(player_name)
            
            result = {
                'player_name': player_name,
                'vegas_total': row.get('total_points', 0),
                'rush_pts': row.get('rushing_yards_pts', 0),
                'rec_pts': row.get('receiving_yards_pts', 0),
                'recp_pts': row.get('receptions_pts', 0),
                'td_pts': row.get('touchdown_pts', 0),
                'pass_pts': row.get('passing_yards_pts', 0),
                'pass_td_pts': row.get('passing_tds_pts', 0)
            }
            
            raw_stats = row.get('raw_stats', {})
            
            if 'rushing_yards' in raw_stats and 'avg_rush_yds' in recent_stats:
                vegas_line = raw_stats['rushing_yards']
                actual_avg = recent_stats['avg_rush_yds']
                result['rush_value'] = self.calculate_value_score(vegas_line, actual_avg)
            
            if 'receiving_yards' in raw_stats and 'avg_rec_yds' in recent_stats:
                vegas_line = raw_stats['receiving_yards']
                actual_avg = recent_stats['avg_rec_yds']
                result['rec_value'] = self.calculate_value_score(vegas_line, actual_avg)
            
            if 'receptions' in raw_stats and 'avg_receptions' in recent_stats:
                vegas_line = raw_stats['receptions']
                actual_avg = recent_stats['avg_receptions']
                result['recp_value'] = self.calculate_value_score(vegas_line, actual_avg)
            
            value_scores = [v for k, v in result.items() if k.endswith('_value') and v is not None]
            result['overall_value'] = sum(value_scores) / len(value_scores) if value_scores else 0
            
            results.append(result)
        
        results_df = pd.DataFrame(results)
        
        if results_df.empty:
            return results_df
        
        results_df = results_df[results_df['vegas_total'] >= min_projection]
        results_df = results_df.sort_values('overall_value', ascending=False)
        
        return results_df.head(20)
