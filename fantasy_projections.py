import pandas as pd
from typing import Dict, Tuple
import math

class FantasyProjector:
    """
    Calculate Vegas-implied fantasy projections from player props.
    """
    
    def __init__(self, scoring_format: str = 'ppr'):
        """
        scoring_format: 'ppr' (1 pt per reception), 'half_ppr' (0.5), or 'standard' (0)
        """
        self.scoring_format = scoring_format
        self.points_per_reception = {
            'ppr': 1.0,
            'half_ppr': 0.5,
            'standard': 0.0
        }.get(scoring_format, 1.0)
    
    def american_to_probability(self, odds: int) -> float:
        """Convert American odds to implied probability."""
        if odds > 0:
            return 100 / (odds + 100)
        else:
            return abs(odds) / (abs(odds) + 100)
    
    def remove_vig(self, prob_yes: float, prob_no: float) -> float:
        """Remove bookmaker vig to get true probability."""
        total = prob_yes + prob_no
        if total == 0:
            return prob_yes
        return prob_yes / total
    
    def calculate_expected_tds(self, yes_odds: int, no_odds: int) -> float:
        """
        Calculate expected touchdowns from anytime TD odds.
        
        Returns: Expected number of touchdowns (0-1 range typically)
        """
        prob_yes = self.american_to_probability(yes_odds)
        prob_no = self.american_to_probability(no_odds)
        
        true_prob = self.remove_vig(prob_yes, prob_no)
        
        return true_prob
    
    def calculate_fantasy_points(self, stats: Dict[str, float]) -> Dict[str, float]:
        """
        Calculate fantasy points from projected stats.
        
        stats should contain:
        - rushing_yards
        - receiving_yards
        - receptions
        - touchdowns (expected value)
        - passing_yards (optional)
        - passing_tds (optional)
        """
        breakdown = {}
        total = 0.0
        
        if 'rushing_yards' in stats and stats['rushing_yards']:
            points = stats['rushing_yards'] * 0.1
            breakdown['rushing_yards_pts'] = points
            total += points
        
        if 'receiving_yards' in stats and stats['receiving_yards']:
            points = stats['receiving_yards'] * 0.1
            breakdown['receiving_yards_pts'] = points
            total += points
        
        if 'receptions' in stats and stats['receptions']:
            points = stats['receptions'] * self.points_per_reception
            breakdown['receptions_pts'] = points
            total += points
        
        if 'touchdowns' in stats and stats['touchdowns']:
            points = stats['touchdowns'] * 6.0
            breakdown['touchdown_pts'] = points
            total += points
        
        if 'passing_yards' in stats and stats['passing_yards']:
            points = stats['passing_yards'] * 0.04
            breakdown['passing_yards_pts'] = points
            total += points
        
        if 'passing_tds' in stats and stats['passing_tds']:
            points = stats['passing_tds'] * 4.0
            breakdown['passing_tds_pts'] = points
            total += points
        
        breakdown['total_points'] = total
        return breakdown
    
    def props_to_projection(self, player_props: Dict) -> Dict:
        """
        Convert player props to fantasy projection.
        
        player_props format:
        {
            'player_name': 'Christian McCaffrey',
            'rush_yds_line': 82.5,
            'rec_yds_line': 38.5,
            'receptions_line': 4.5,
            'td_yes_odds': -210,
            'td_no_odds': 170
        }
        """
        stats = {}
        
        if 'rush_yds_line' in player_props:
            stats['rushing_yards'] = player_props['rush_yds_line']
        
        if 'rec_yds_line' in player_props:
            stats['receiving_yards'] = player_props['rec_yds_line']
        
        if 'receptions_line' in player_props:
            stats['receptions'] = player_props['receptions_line']
        
        if 'td_yes_odds' in player_props and 'td_no_odds' in player_props:
            stats['touchdowns'] = self.calculate_expected_tds(
                player_props['td_yes_odds'],
                player_props['td_no_odds']
            )
        
        if 'pass_yds_line' in player_props:
            stats['passing_yards'] = player_props['pass_yds_line']
        
        if 'pass_tds_line' in player_props:
            stats['passing_tds'] = player_props['pass_tds_line']
        
        projection = self.calculate_fantasy_points(stats)
        projection['player_name'] = player_props.get('player_name', 'Unknown')
        projection['raw_stats'] = stats
        
        return projection
    
    def aggregate_props_by_player(self, props_df: pd.DataFrame, bookmaker: str = 'draftkings') -> pd.DataFrame:
        """
        Aggregate props from a specific bookmaker into player projections.
        """
        if props_df.empty:
            return pd.DataFrame()
        
        book_props = props_df[props_df['bookmaker'] == bookmaker].copy()
        
        if book_props.empty:
            available_books = props_df['bookmaker'].unique()
            if len(available_books) > 0:
                bookmaker = available_books[0]
                book_props = props_df[props_df['bookmaker'] == bookmaker].copy()
            else:
                return pd.DataFrame()
        
        player_data = {}
        
        for _, row in book_props.iterrows():
            player = row['player_name']
            market = row['market']
            
            if player not in player_data:
                player_data[player] = {'player_name': player}
            
            if market == 'player_rush_yds' and row['outcome'] == 'Over':
                player_data[player]['rush_yds_line'] = row['line']
            elif market == 'player_reception_yds' and row['outcome'] == 'Over':
                player_data[player]['rec_yds_line'] = row['line']
            elif market == 'player_receptions' and row['outcome'] == 'Over':
                player_data[player]['receptions_line'] = row['line']
            elif market == 'player_pass_yds' and row['outcome'] == 'Over':
                player_data[player]['pass_yds_line'] = row['line']
            elif market == 'player_anytime_td':
                if row['outcome'] == 'Yes':
                    player_data[player]['td_yes_odds'] = row['odds']
                elif row['outcome'] == 'No':
                    player_data[player]['td_no_odds'] = row['odds']
        
        projections = []
        for player, props in player_data.items():
            if len(props) > 1:
                projection = self.props_to_projection(props)
                projections.append(projection)
        
        return pd.DataFrame(projections)
