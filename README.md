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

## 📐 Scoring Mathematics & Methodology

### Fantasy Point Calculations

**Standard Scoring Weights:**
```
Rushing Yards:     0.1 points per yard
Receiving Yards:   0.1 points per yard
Receptions:        1.0 point (PPR) / 0.5 (Half-PPR) / 0.0 (Standard)
Touchdowns:        6.0 points each
Passing Yards:     0.04 points per yard
Passing TDs:       4.0 points each
```

**Example Calculation (PPR):**
```python
Player Props:
- Rushing Yards O/U: 82.5
- Receiving Yards O/U: 38.5
- Receptions O/U: 4.5
- Anytime TD: -210 (Yes) / +170 (No)

Vegas Projection:
= (82.5 × 0.1) + (38.5 × 0.1) + (4.5 × 1.0) + (TD_probability × 6.0)
= 8.25 + 3.85 + 4.5 + (0.677 × 6.0)
= 8.25 + 3.85 + 4.5 + 4.06
= 20.66 fantasy points
```

### Touchdown Probability Calculation

**Converting American Odds to Probability:**

```python
# For negative odds (favorites)
if odds < 0:
    prob = abs(odds) / (abs(odds) + 100)
    # Example: -210 → 210 / (210 + 100) = 0.677 (67.7%)

# For positive odds (underdogs)  
if odds > 0:
    prob = 100 / (odds + 100)
    # Example: +170 → 100 / (170 + 100) = 0.370 (37.0%)
```

**Removing Bookmaker Vig (Juice):**

Bookmakers set odds so probabilities add up to >100% to guarantee profit. We remove this:

```python
prob_yes = american_to_probability(-210)  # 0.677
prob_no = american_to_probability(+170)   # 0.370
total = prob_yes + prob_no                # 1.047 (4.7% vig)

true_probability = prob_yes / total       # 0.677 / 1.047 = 0.646
# Expected TDs = 0.646
```

**Why This Matters:**
- Raw odds overstate likelihood due to bookmaker edge
- Vig removal gives more accurate player projections
- Typically reduces TD probability by 3-5%

### Value Score Calculation

**Formula:**
```python
Value Score (%) = ((Player Average - Vegas Line) / Vegas Line) × 100
```

**Example:**
```python
Vegas Line: 82.5 rushing yards
Player's 2025 Average (Weeks 1-5): 95.2 yards

Value Score = ((95.2 - 82.5) / 82.5) × 100
            = (12.7 / 82.5) × 100
            = +15.4%  🔥 STRONG VALUE
```

**Interpretation:**
- **+15.4%** means player is averaging 15.4% more than Vegas expects
- Suggests Vegas line may be too conservative
- Potential opportunity for DFS or props betting

### Overall Value Score

For players with multiple prop markets, we average the individual value scores:

```python
rush_value = +15.4%
rec_value = +8.2%
recp_value = +12.1%

overall_value = (15.4 + 8.2 + 12.1) / 3 = +11.9%  🔥
```

### Data Source Methodology

**2025 Stats Calculation:**
- Uses **Next Gen Stats** from official NFL tracking data
- Averages player performance over **last 5 weeks** (or fewer if injury/bye)
- Excludes games where player had <5 snaps (injury/inactive)

**Why Last 5 Weeks?**
- Recent performance more predictive than full season
- Captures current form, usage trends, matchup evolution
- Balances sample size vs recency

**Statistical Considerations:**
- Small sample size warning: Early season (Weeks 1-5) has higher variance
- Injury history: Tool doesn't account for health changes
- Usage trends: RB committees, target share shifts affect projections
- Matchup context: Tool doesn't factor in opponent strength

### Limitations & Disclaimers

**What This Tool Does NOT Consider:**
- ❌ Opponent defense strength (DVOA, EPA allowed, etc.)
- ❌ Weather conditions (wind, rain, snow)
- ❌ Home/away splits
- ❌ Injury reports or practice participation
- ❌ Game script (blowout risk, implied team total)
- ❌ Recent usage trends (snap count changes, target share shifts)
- ❌ Coaching changes or offensive scheme adjustments

**Best Practices:**
- ✅ Use as a starting point, not final decision
- ✅ Cross-reference with injury reports
- ✅ Check weather for outdoor games
- ✅ Consider game total & spread (high scoring games = more volume)
- ✅ Monitor beat reporter notes on usage/role changes
- ✅ Track historical accuracy to calibrate trust level

**Data Freshness:**
- NFL stats: Updated within 24-48 hours post-game
- Vegas lines: Live, refreshed on each script run
- Props availability: Only for upcoming games (typically Thu-Mon)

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
