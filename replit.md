# NFL Fantasy Football Advanced Stats & Props Analyzer

## Overview
A comprehensive fantasy football analytics platform combining advanced NFL statistics with real-time betting market data. Pulls data from nfl-data-py (free, official NFL stats) and The Odds API (live betting lines) to identify value plays where player performance exceeds Vegas expectations.

## Recent Changes
- **October 10, 2025**: Major expansion - Added live props analysis system
  - Integrated The Odds API for live player props & betting lines (Week 6 games)
  - Built Vegas-implied fantasy projection calculator with vig removal & xTD calculations
  - Created value analyzer comparing Vegas lines vs **LIVE 2025 Next Gen Stats (Weeks 1-5)**
  - Added 2024 historical reference for trend comparison (see year-over-year improvements)
  - Three analysis modes: 2025 live, 2024 historical, or side-by-side comparison
  - Added props/projections menu to main CLI (option 16) with PPR/Half-PPR/Standard support
  - Optimized performance with data caching (analyzes 20+ players in <2 seconds)
  - Implemented robust error handling and column validation
  - Added CSV/JSON export capabilities

## Features

### Data Sources Available
1. **Next Gen Stats** (NFL official tracking data)
   - Passing: Time to throw, completion probability
   - Receiving: Average separation, cushion, YAC over expected
   - Rushing: Rush yards over expected, efficiency metrics

2. **Advanced Metrics**
   - EPA (Expected Points Added)
   - WPA (Win Probability Added)
   - Completion probability
   - Win probability

3. **FTN Charting Data**
   - QB location, play action detection
   - Blitz detection, pressure types
   - Manually charted advanced play data

4. **Standard Stats**
   - Weekly player stats
   - Seasonal player stats
   - Play-by-play data (390+ columns)

5. **Team & Player Info**
   - Team rosters & depth charts
   - Injury reports
   - Game schedules & results
   - NFL draft picks & values

### Export Options
- CSV format for spreadsheet analysis
- JSON format for programmatic use
- Player search functionality
- Customizable year ranges (1999-2025)

## Project Architecture

### Core Files
- `nfl_data_collector.py`: Main data collection class wrapping nfl-data-py
- `main.py`: Interactive CLI application
- `demo.py`: Demo script showcasing key features
- `pyproject.toml`: Project dependencies and metadata

### Key Dependencies
- **nfl-data-py**: Primary data source (nflverse project)
- **pandas**: Data manipulation and analysis
- **tabulate**: Pretty-printed table output
- **requests**: HTTP library for API calls

### Data Flow
1. User selects data type and years via CLI
2. NFLDataCollector fetches data from nfl-data-py
3. Data is processed and displayed in formatted tables
4. Optional export to CSV/JSON files
5. Built-in player search across datasets

## User Preferences
- Focus on advanced statistics over basic stats
- Free, open-source data sources preferred
- No API key requirements
- Export functionality for offline analysis

## Technical Notes

### Error Handling
- Column validation before data access to handle schema changes
- Year input validation ensures at least one valid year
- Graceful degradation when expected columns are missing
- User-friendly error messages for library exceptions

### Data Availability
- Historical data: 1999-2025
- Most data sources updated within 48 hours of games
- Next Gen Stats available from 2016 onwards
- FTN charting data available from recent seasons

## Usage

### Interactive CLI
```bash
python main.py
```
Navigate through 15+ data source options, select years, and export results.

### Demo Script
```bash
python demo.py
```
Automated demonstration of key features with 2024 season data.

### Workflow
The app runs with a console workflow showing the interactive menu. Start it to access all data collection features.

## Future Enhancement Ideas
- Database storage for historical tracking
- Automated weekly data updates
- Fantasy point projections using advanced stats
- Custom metric calculations
- Web dashboard for visualization
- API endpoints for programmatic access
