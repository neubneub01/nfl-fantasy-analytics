# NFL Fantasy Football Advanced Analytics Platform 🏈

A comprehensive fantasy football analytics tool that combines advanced NFL statistics with real-time betting market data to identify value plays and optimize fantasy decisions.

## 🎯 Features

### Advanced NFL Stats Collector
- **15+ Official Data Sources** via `nfl-data-py` (free, no API keys required)
- Historical data from **1999-2025**
- Next Gen Stats (tracking data: separation, time to throw, yards over expected)
- EPA/WPA metrics from play-by-play data
- Snap counts, depth charts, injury reports
- FTN charting data, rosters, schedules, and draft picks

### Vegas Props Analyzer 🎲
- Fetches **live betting lines** from The Odds API
- Calculates Vegas-implied fantasy projections with vig removal
- Compares Vegas lines against **live 2025 Next Gen Stats**
- Generates value scores showing over/underperforming players
- Supports PPR, Half-PPR, and Standard scoring formats
- Year-over-year comparison (2024 vs 2025 trends)

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- The Odds API key (free tier available at [the-odds-api.com](https://the-odds-api.com))

### Installation

```bash
# Clone the repository
git clone <your-repo-url>
cd Python

# Install dependencies (using uv)
pip install -r requirements.txt
# Or if using uv:
uv sync
```

### Configuration

Create a `.env` file in the Python directory:

```bash
ODDS_API_KEY=your_api_key_here
```

### Usage

**Main Menu (Advanced Stats):**
```bash
python main.py
```

**Props Analyzer (Vegas Lines + Value Analysis):**
```bash
python props_menu.py
# Or select option 16 from main menu
```

## 📊 How It Works

### Value Analysis Algorithm
1. Fetches live player prop betting lines (rushing/receiving yards, receptions, TDs)
2. Calculates Vegas-implied fantasy points using proper probability math
3. Pulls player's actual 2025 performance (Weeks 1-5 Next Gen Stats)
4. Compares actual performance vs Vegas expectations
5. Generates value scores showing % difference

**Value Score Indicators:**
- 🔥 **+10% or more**: Strong value (player trending above line)
- ✅ **Positive**: Player exceeds Vegas expectation
- ⚠️ **-10% or less**: Caution (player underperforms line)

### Example Output
```
Player              Vegas    Value    Rush     Rec      TD
Christian McCaffrey  24.5    +15%    🔥 12.3   8.2     4.0
Tyreek Hill         18.2     +8%    ✅  -      18.2    -
```

## 🛠️ Project Structure

```
Python/
├── main.py                  # Main CLI menu
├── nfl_data_collector.py    # NFL data fetcher wrapper
├── props_menu.py            # Props analyzer CLI
├── props_analyzer.py        # Value analysis engine
├── odds_collector.py        # The Odds API integration
├── fantasy_projections.py   # Vegas-implied projection calculator
└── pyproject.toml          # Dependencies
```

## 🔑 Key Dependencies

- `nfl-data-py`: Official NFL data (free)
- `pandas`: Data manipulation
- `requests`: API calls
- `tabulate`: Pretty CLI tables
- `python-dotenv`: Environment management

## 📈 Available Data Sources

1. Next Gen Stats (Passing/Receiving/Rushing)
2. Weekly/Seasonal Player Stats
3. Play-by-Play Data (390+ columns)
4. Snap Counts
5. FTN Charting Data
6. Depth Charts & Rosters
7. Injury Reports
8. Schedules & Results
9. Pro Football Reference Stats
10. Player Props & Vegas Lines

## 💡 Use Cases

- **DFS Lineup Optimization**: Find underpriced players trending above Vegas lines
- **Season-Long Fantasy**: Identify buy-low/sell-high candidates
- **Props Betting**: Spot value in player prop markets
- **Research & Analysis**: Export data for custom modeling

## ⚠️ Important Notes

- **The Odds API** has a free tier limit (500 requests/month)
- Data caching minimizes API calls (analyzes 20+ players in one call)
- Live props only available during NFL game weeks
- Historical comparison uses 2024 season as baseline

## 🤝 Contributing

This is a personal project, but feel free to fork and adapt for your own use!

## 📄 License

MIT License - See LICENSE file for details

## 🙏 Acknowledgments

- [nflverse/nfl-data-py](https://github.com/nflverse/nfl-data-py) for free NFL data
- [The Odds API](https://the-odds-api.com) for betting market data
- NFL Next Gen Stats for advanced tracking metrics

---

**Disclaimer**: This tool is for entertainment and research purposes only. Please gamble responsibly.
