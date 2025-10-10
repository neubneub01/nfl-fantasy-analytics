# Detailed Methodology & Mathematical Framework

## Table of Contents
1. [Fantasy Scoring System](#fantasy-scoring-system)
2. [Probability Mathematics](#probability-mathematics)
3. [Value Score Calculations](#value-score-calculations)
4. [Statistical Methodology](#statistical-methodology)
5. [Data Sources & Quality](#data-sources--quality)
6. [Known Limitations](#known-limitations)

---

## Fantasy Scoring System

### Point Values by Stat Category

| Stat Type | Points | Notes |
|-----------|--------|-------|
| Rushing Yard | 0.1 | Industry standard (10 yards = 1 point) |
| Receiving Yard | 0.1 | Same as rushing |
| Reception | 1.0 / 0.5 / 0.0 | PPR / Half-PPR / Standard |
| Rushing TD | 6.0 | Fixed across all formats |
| Receiving TD | 6.0 | Fixed across all formats |
| Passing Yard | 0.04 | 25 yards = 1 point |
| Passing TD | 4.0 | Standard QB scoring |

### Scoring Format Comparison

**Example Player Line:**
- 80 rushing yards
- 40 receiving yards  
- 5 receptions
- 1 TD

| Format | Calculation | Total |
|--------|-------------|-------|
| **PPR** | (80×0.1) + (40×0.1) + (5×1.0) + (1×6.0) | **23.0 pts** |
| **Half-PPR** | (80×0.1) + (40×0.1) + (5×0.5) + (1×6.0) | **20.5 pts** |
| **Standard** | (80×0.1) + (40×0.1) + (5×0.0) + (1×6.0) | **18.0 pts** |

**Key Insight:** Reception scoring dramatically affects RB/WR valuation. PPR increases the value of pass-catching backs by ~20-30%.

---

## Probability Mathematics

### American Odds Conversion

**The Math Behind Odds:**

American odds represent how much you need to bet (negative) or how much you win (positive) per $100.

**Negative Odds (Favorites):**
```
Formula: Probability = |Odds| / (|Odds| + 100)

Example: -210 odds
Probability = 210 / (210 + 100)
            = 210 / 310
            = 0.6774 (67.74%)

Real meaning: You must bet $210 to win $100
```

**Positive Odds (Underdogs):**
```
Formula: Probability = 100 / (Odds + 100)

Example: +170 odds  
Probability = 100 / (170 + 100)
            = 100 / 270
            = 0.3704 (37.04%)

Real meaning: Bet $100 to win $170
```

### Vig Removal (True Probability)

**Why Remove Vig?**

Bookmakers set odds so both sides add up to >100%, guaranteeing profit regardless of outcome.

**The Problem:**
```
Player Anytime TD market:
Yes: -210 → 67.74% implied probability
No:  +170 → 37.04% implied probability
Total: 104.78%

This is impossible! True probabilities must sum to 100%.
The extra 4.78% is the bookmaker's edge (vig/juice).
```

**The Solution:**
```python
def remove_vig(prob_yes, prob_no):
    """
    Normalize probabilities to sum to 100%
    
    Example:
    prob_yes = 0.6774 (67.74%)
    prob_no = 0.3704 (37.04%)
    total = 1.0478 (104.78%)
    
    true_prob_yes = 0.6774 / 1.0478 = 0.6464 (64.64%)
    true_prob_no = 0.3704 / 1.0478 = 0.3536 (35.36%)
    
    Check: 64.64% + 35.36% = 100% ✓
    """
    total = prob_yes + prob_no
    return prob_yes / total
```

**Impact on Projections:**

| Market | Raw Odds | Raw Prob | True Prob | Difference |
|--------|----------|----------|-----------|------------|
| TD Yes | -210 | 67.74% | 64.64% | -3.10% |
| TD No | +170 | 37.04% | 35.36% | -1.68% |

**Why This Matters:**
- Using raw odds **overestimates** TD probability by ~3%
- For fantasy: 0.6774 TDs → 4.06 pts vs 0.6464 TDs → 3.88 pts
- Difference of 0.18 pts per player adds up across a full lineup!

### Expected Touchdown Calculation

**Converting TD Odds to Expected TDs:**

```python
# Step 1: Get implied probabilities
yes_prob = american_to_probability(-210)  # 0.6774
no_prob = american_to_probability(+170)   # 0.3704

# Step 2: Remove vig
true_prob = remove_vig(yes_prob, no_prob)  # 0.6464

# Step 3: Expected value
expected_TDs = true_prob × 1  # 0.6464 TDs

# Step 4: Convert to fantasy points
TD_points = expected_TDs × 6.0  # 3.88 points
```

**Multiple TD Scenarios:**

The "Anytime TD" market only tells us if a player scores ≥1 TD. For 2+ TDs:

```python
# Simplification used by this tool:
expected_TDs = anytime_TD_probability

# More accurate (but requires additional markets):
prob_0_TDs = 1 - anytime_TD_prob
prob_1_TD = anytime_TD_prob - prob_2plus_TDs
prob_2_TDs = 2TD_market_probability
prob_3_TDs = 3TD_market_probability

expected_TDs = (0 × prob_0) + (1 × prob_1) + (2 × prob_2) + (3 × prob_3)
```

**Current Limitation:** We use anytime TD probability as expected value, which slightly underestimates high-TD games but is the best estimate without additional market data.

---

## Value Score Calculations

### Individual Stat Value Score

**Formula:**
```
Value (%) = ((Actual Average - Vegas Line) / Vegas Line) × 100
```

**Interpretation Guide:**

| Value Score | Meaning | Action |
|-------------|---------|--------|
| +20% or higher | Extreme value, Vegas way off | Strong play, investigate why |
| +10% to +19% | Strong value | Good target |
| +1% to +9% | Slight edge | Usable in tournaments |
| 0% | Perfectly priced | Coin flip |
| -1% to -9% | Slight overpriced | Avoid unless other factors |
| -10% to -19% | Significantly overpriced | Fade |
| -20% or lower | Extreme overpricing | Strong fade |

### Overall Value Score

**Aggregation Method:**

```python
# Example player with 3 markets:
rush_yards_value = +15.0%
rec_yards_value = +8.0%
receptions_value = -3.0%

# Simple average (current method):
overall_value = (15.0 + 8.0 + (-3.0)) / 3 = +6.67%
```

**Alternative Weighting (not currently implemented):**

Could weight by fantasy point contribution:
```python
# Weight by point value
rush_pts = 8.0  (80 yards × 0.1)
rec_pts = 4.0   (40 yards × 0.1)
recp_pts = 5.0  (5 rec × 1.0)
total_pts = 17.0

rush_weight = 8.0 / 17.0 = 0.47
rec_weight = 4.0 / 17.0 = 0.24
recp_weight = 5.0 / 17.0 = 0.29

weighted_value = (15.0 × 0.47) + (8.0 × 0.24) + (-3.0 × 0.29)
               = 7.05 + 1.92 + (-0.87)
               = +8.10%
```

---

## Statistical Methodology

### Sample Window Selection

**Current Method: Last 5 Weeks**

**Why 5 weeks?**
- ✅ Captures recent form and usage trends
- ✅ Large enough sample to smooth outliers
- ✅ Short enough to reflect current scheme/health
- ❌ Still vulnerable to variance (small sample)

**Comparison to Alternatives:**

| Window | Pros | Cons | Use Case |
|--------|------|------|----------|
| Last 3 weeks | Most recent form | High variance | Trend spotting |
| **Last 5 weeks** | **Balance** | **Early season small sample** | **Default** |
| Full season | Stable estimates | Misses trends | Baseline |
| Last season | Large sample | Outdated | Historical comparison |

### Outlier Handling

**Current Method: Simple Average**

```python
# Player's last 5 games: 120, 85, 92, 15, 88 yards
average = (120 + 85 + 92 + 15 + 88) / 5 = 80.0 yards
```

**Issue:** The 15-yard game (injury/blowout) drags down average significantly.

**Alternative (not implemented): Median**
```python
# Same data sorted: [15, 85, 88, 92, 120]
median = 88 yards  # More robust to outliers
```

**Future Enhancement:** Could flag games with <20% snaps and exclude from average.

### Confidence Intervals

**Not Currently Calculated, But Here's How:**

```python
import numpy as np
from scipy import stats

games = [120, 85, 92, 15, 88]
mean = np.mean(games)  # 80.0
std = np.std(games, ddof=1)  # 40.8
n = len(games)  # 5

# 95% confidence interval
margin = stats.t.ppf(0.975, n-1) × (std / np.sqrt(n))
CI_lower = mean - margin  # 29.4 yards
CI_upper = mean + margin  # 130.6 yards

# Interpretation: We're 95% confident the true average is between 29-131 yards
# (Very wide due to small sample + high variance!)
```

---

## Data Sources & Quality

### NFL Data (via nfl-data-py)

**Source:** nflverse project (open-source NFL data aggregator)

**Update Frequency:**
- Play-by-play: Within 2-6 hours post-game
- Next Gen Stats: 24-48 hours post-game  
- Weekly stats: Monday morning (official)

**Data Quality:**
- ✅ Official NFL tracking data
- ✅ Verified against NFL.com
- ✅ Community-maintained, well-tested
- ⚠️ Occasionally 12-24hr delay on NGS metrics

**Columns Used:**
```python
# Rushing
'player_display_name', 'week', 'rush_yards', 'rush_attempts', 
'rush_touchdowns', 'efficiency' (yards over expected)

# Receiving  
'player_display_name', 'week', 'yards', 'receptions',
'rec_touchdowns', 'avg_cushion', 'avg_separation'
```

### Betting Data (via The Odds API)

**Source:** The Odds API (aggregates from 40+ bookmakers)

**Update Frequency:**
- Live odds: Every 5-10 minutes
- Player props: Posted Tuesday-Wednesday for upcoming games
- Lines move based on betting action

**Data Quality:**
- ✅ Real-time market data
- ✅ Multiple bookmakers for validation
- ⚠️ Free tier: 500 requests/month limit
- ⚠️ Props availability varies by game/bookmaker

**Markets Used:**
```python
'player_rush_yds'        # O/U rushing yards
'player_reception_yds'   # O/U receiving yards  
'player_receptions'      # O/U receptions
'player_anytime_td'      # Yes/No TD scorer
'player_pass_yds'        # O/U passing yards (QBs)
'player_pass_tds'        # O/U passing TDs (QBs)
```

---

## Known Limitations

### Statistical Limitations

1. **Small Sample Size (Early Season)**
   - Weeks 1-5: Only 5 games per player
   - High variance, low confidence
   - One outlier game has 20% weight

2. **Survivorship Bias**
   - Only analyzes healthy, active players
   - Injury-prone players may have inflated averages
   - Doesn't account for snap count trends

3. **Regression to Mean**
   - Hot starts often cool off
   - Tool doesn't predict future regression
   - Past performance ≠ future results

4. **Market Efficiency**
   - Vegas lines are sharp (professional oddsmakers)
   - True +EV harder to find than tool suggests
   - Other bettors have this data too

### Contextual Limitations

**Not Considered:**

1. **Matchup Factors**
   - Opponent defense ranking
   - Pass/rush defense DVOA
   - CB coverage ability
   - D-line strength

2. **Game Environment**
   - Weather (wind, rain, cold)
   - Stadium (dome vs outdoor)
   - Altitude (Denver)
   - Surface (turf vs grass)

3. **Game Script**
   - Point spread (blowout risk)
   - Implied team total
   - Pace of play
   - Time of possession

4. **Personnel Changes**
   - Injuries to supporting cast
   - Offensive line changes
   - New QB/OC/scheme
   - Snap share fluctuations

### API Limitations

1. **The Odds API (Free Tier)**
   - 500 requests/month
   - ~25 requests per analysis run
   - Can check ~20 times per month
   - No historical odds data

2. **nfl-data-py**
   - 24-48hr delay on NGS stats
   - No intra-game live data
   - Limited advanced metrics

---

## Recommended Usage

### Best Practices

1. **Use as a Starting Point**
   - Identify players with value scores >+10%
   - Research WHY they're outperforming
   - Verify with beat reporters, injury reports

2. **Cross-Reference Multiple Sources**
   - Check FantasyPros consensus rankings
   - Review Reddit/Twitter film analysis
   - Monitor practice participation

3. **Consider Context**
   - Weather reports for outdoor games
   - Line movement (sharp vs public money)
   - Injury news up to kickoff

4. **Track Your Results**
   - Log predictions vs actuals
   - Calculate your own accuracy
   - Identify blind spots in methodology

### When to Trust the Tool

✅ **Higher Confidence:**
- Week 6+ (more data available)
- Indoor games (stable conditions)
- Players with consistent usage
- Low injury risk

⚠️ **Lower Confidence:**
- Weeks 1-3 (small sample)
- Outdoor games with bad weather
- RBBC/time share situations  
- Players returning from injury

---

## Future Enhancements

**Potential Improvements:**

1. **Matchup Integration**
   - Scrape opponent defensive rankings
   - Add DVOA vs position
   - Factor in CB/LB quality

2. **Weather API**
   - Real-time weather data
   - Wind speed thresholds
   - Precipitation probability

3. **Advanced Stats**
   - Target share trends
   - Red zone usage
   - Snap count percentage
   - Route participation

4. **Machine Learning**
   - Train model on historical data
   - Predict future performance
   - Confidence intervals
   - Feature importance

5. **Backtesting Framework**
   - Test accuracy vs historical lines
   - ROI calculation
   - Kelly Criterion bet sizing
   - Sharpe ratio tracking

---

**Last Updated:** October 9, 2025  
**Version:** 1.0  
**Maintained By:** Your Fantasy Analytics Team
