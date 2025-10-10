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
        self._ngs_rushing_cache = None
        self._ngs_receiving_cache = None
        self._ngs_rushing_2024_cache = None
        self._ngs_receiving_2024_cache = None
    
    def _load_ngs_data(self, year: int = 2025):
        """Load and cache NGS data once to avoid repeated API calls."""
        if year == 2025:
            if self._ngs_rushing_cache is None:
                self._ngs_rushing_cache = self.nfl_collector.get_next_gen_stats('rushing', [2025])
            if self._ngs_receiving_cache is None:
                self._ngs_receiving_cache = self.nfl_collector.get_next_gen_stats('receiving', [2025])
        elif year == 2024:
            if self._ngs_rushing_2024_cache is None:
                self._ngs_rushing_2024_cache = self.nfl_collector.get_next_gen_stats('rushing', [2024])
            if self._ngs_receiving_2024_cache is None:
                self._ngs_receiving_2024_cache = self.nfl_collector.get_next_gen_stats('receiving', [2024])
    
    def get_player_recent_stats(self, player_name: str, weeks: int = 5, year: int = 2025) -> Dict:
        """Get a player's recent performance stats from Next Gen Stats."""
        stats_summary = {}
        stats_summary['data_source'] = f'{year} (Weeks 1-{weeks})'
        
        self._load_ngs_data(year)
        
        try:
            ngs_rushing = self._ngs_rushing_cache if year == 2025 else self._ngs_rushing_2024_cache
            
            if not ngs_rushing.empty and 'player_display_name' in ngs_rushing.columns:
                player_rushing = ngs_rushing[
                    ngs_rushing['player_display_name'].str.contains(player_name, case=False, na=False)
                ].sort_values('week', ascending=False).head(weeks)
                
                if not player_rushing.empty:
                    if 'rush_yards' in player_rushing.columns:
                        stats_summary['avg_rush_yds'] = player_rushing['rush_yards'].fillna(0).mean()
                        stats_summary['total_rush_yds'] = player_rushing['rush_yards'].fillna(0).sum()
                    
                    if 'rush_attempts' in player_rushing.columns:
                        stats_summary['avg_rush_att'] = player_rushing['rush_attempts'].fillna(0).mean()
                    
                    if 'rush_touchdowns' in player_rushing.columns:
                        stats_summary['rush_tds'] = player_rushing['rush_touchdowns'].fillna(0).sum()
                        stats_summary['rush_td_rate'] = (player_rushing['rush_touchdowns'] > 0).mean()
        except:
            pass
        
        try:
            ngs_receiving = self._ngs_receiving_cache if year == 2025 else self._ngs_receiving_2024_cache
            
            if not ngs_receiving.empty and 'player_display_name' in ngs_receiving.columns:
                player_receiving = ngs_receiving[
                    ngs_receiving['player_display_name'].str.contains(player_name, case=False, na=False)
                ].sort_values('week', ascending=False).head(weeks)
                
                if not player_receiving.empty:
                    if 'yards' in player_receiving.columns:
                        stats_summary['avg_rec_yds'] = player_receiving['yards'].fillna(0).mean()
                        stats_summary['total_rec_yds'] = player_receiving['yards'].fillna(0).sum()
                    
                    if 'receptions' in player_receiving.columns:
                        stats_summary['avg_receptions'] = player_receiving['receptions'].fillna(0).mean()
                        stats_summary['total_receptions'] = player_receiving['receptions'].fillna(0).sum()
                    
                    if 'rec_touchdowns' in player_receiving.columns:
                        stats_summary['rec_tds'] = player_receiving['rec_touchdowns'].fillna(0).sum()
                        stats_summary['rec_td_rate'] = (player_receiving['rec_touchdowns'] > 0).mean()
        except:
            pass
        
        if 'rush_tds' in stats_summary and 'rec_tds' in stats_summary:
            total_tds = stats_summary['rush_tds'] + stats_summary['rec_tds']
            stats_summary['total_tds'] = total_tds
            stats_summary['avg_tds_per_game'] = total_tds / weeks
        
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
    
    def find_best_values(self, min_projection: float = 10.0, year: int = 2025) -> pd.DataFrame:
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
            
            recent_stats = self.get_player_recent_stats(player_name, year=year)
            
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
