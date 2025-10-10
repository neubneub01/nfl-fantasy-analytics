import os
import requests
from typing import List, Dict, Optional
import pandas as pd
from datetime import datetime

class OddsCollector:
    """
    Collect NFL betting odds and player props from The Odds API.
    """
    
    def __init__(self):
        self.api_key = os.environ.get('ODDS_API_KEY', '')
        self.base_url = 'https://api.the-odds-api.com/v4'
        self.sport = 'americanfootball_nfl'
        
    def _make_request(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """Make API request with error handling."""
        if not self.api_key:
            raise ValueError("ODDS_API_KEY not found in environment variables")
        
        url = f"{self.base_url}/{endpoint}"
        
        if params is None:
            params = {}
        params['apiKey'] = self.api_key
        
        response = requests.get(url, params=params)
        response.raise_for_status()
        
        remaining = response.headers.get('x-requests-remaining', 'Unknown')
        print(f"API requests remaining: {remaining}")
        
        return response.json()
    
    def get_upcoming_games(self) -> List[Dict]:
        """Get list of upcoming NFL games."""
        endpoint = f'sports/{self.sport}/events'
        games = self._make_request(endpoint)
        return games
    
    def get_game_odds(self, event_id: str, markets: Optional[List[str]] = None) -> Dict:
        """
        Get odds for a specific game.
        
        Markets can include:
        - h2h (moneyline)
        - spreads
        - totals
        - player_pass_tds
        - player_pass_yds
        - player_rush_yds
        - player_receptions
        - player_reception_yds
        - player_anytime_td
        """
        if markets is None:
            markets = ['h2h', 'spreads', 'totals']
        
        endpoint = f'sports/{self.sport}/events/{event_id}/odds'
        params = {
            'regions': 'us',
            'markets': ','.join(markets),
            'oddsFormat': 'american'
        }
        
        return self._make_request(endpoint, params)
    
    def get_player_props(self, event_id: str) -> Dict:
        """Get all player props for a specific game."""
        markets = [
            'player_pass_tds',
            'player_pass_yds',
            'player_rush_yds',
            'player_receptions',
            'player_reception_yds',
            'player_anytime_td'
        ]
        
        return self.get_game_odds(event_id, markets)
    
    def parse_player_props(self, odds_data: Dict) -> pd.DataFrame:
        """Parse player props into a structured DataFrame."""
        props = []
        
        for bookmaker in odds_data.get('bookmakers', []):
            bookmaker_name = bookmaker['key']
            
            for market in bookmaker.get('markets', []):
                market_key = market['key']
                
                for outcome in market.get('outcomes', []):
                    prop = {
                        'bookmaker': bookmaker_name,
                        'market': market_key,
                        'player_name': outcome.get('description', ''),
                        'line': outcome.get('point'),
                        'odds': outcome.get('price'),
                        'outcome': outcome.get('name', '')
                    }
                    props.append(prop)
        
        return pd.DataFrame(props) if props else pd.DataFrame()
    
    def get_all_game_props(self) -> pd.DataFrame:
        """Get player props for all upcoming games."""
        games = self.get_upcoming_games()
        all_props = []
        
        for game in games[:5]:
            event_id = game['id']
            home_team = game['home_team']
            away_team = game['away_team']
            
            print(f"Fetching props: {away_team} @ {home_team}")
            
            try:
                odds_data = self.get_player_props(event_id)
                props_df = self.parse_player_props(odds_data)
                
                if not props_df.empty:
                    props_df['game'] = f"{away_team} @ {home_team}"
                    props_df['event_id'] = event_id
                    all_props.append(props_df)
            except Exception as e:
                print(f"  Error: {e}")
        
        return pd.concat(all_props, ignore_index=True) if all_props else pd.DataFrame()
