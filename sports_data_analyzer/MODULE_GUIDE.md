# Sports Data Analyzer - Module Guide

## Package Structure Overview

```
sports_data_analyzer/
├── __init__.py                 # Package initialization and main exports
├── README.md                  # Quick start guide
├── MODULE_GUIDE.md            # This file - detailed module documentation
├── data_collectors/           # Data collection modules
│   ├── __init__.py
│   ├── odds_api.py           # Odds API interface
│   └── sports_data.py        # Sports statistics collection
├── analysis/                  # Analysis tools
│   ├── __init__.py
│   ├── odds_analyzer.py      # Odds analysis and EV calculations
│   └── trend_analysis.py      # Trend identification and analysis
├── models/                    # Betting models
│   ├── __init__.py
│   └── betting_models.py      # Betting strategies and arbitrage
└── utils/                     # Utility functions
    ├── __init__.py
    ├── helpers.py            # Helper functions and odds conversion
    └── data_validation.py    # Data validation utilities
```

## Module Details

### 📊 data_collectors

#### OddsCollector (`odds_api.py`)
Interface for collecting betting odds from legitimate sports APIs.

**Key Methods:**
- `get_sports()`: Get available sports
- `get_odds()`: Get current odds for a sport
- `get_scores()`: Get recent game scores
- `find_arbitrage_opportunities()`: Find arbitrage across bookmakers
- `convert_odds_format()`: Convert between odds formats
- `calculate_implied_probability()`: Calculate probability from odds

**Usage:**
```python
from sports_data_analyzer import OddsCollector

collector = OddsCollector(api_key="your_api_key")
sports = collector.get_sports()
odds_data = collector.get_odds('basketball_nba')
```

#### SportsDataCollector (`sports_data.py`)
Collect sports statistics and historical data from various sources.

**Key Methods:**
- `get_nba_teams()`: Get NBA team information
- `get_nba_games()`: Get NBA games for a season
- `get_nba_players()`: Get NBA player information
- `get_nba_stats()`: Get detailed statistics
- `get_historical_odds_data()`: Generate mock historical data
- `calculate_team_statistics()`: Calculate team performance metrics

**Usage:**
```python
from sports_data_analyzer import SportsDataCollector

collector = SportsDataCollector()
teams = collector.get_nba_teams()
games = collector.get_nba_games(season=2023)
```

### 🔍 analysis

#### OddsAnalyzer (`odds_analyzer.py`)
Analyze betting odds to identify value and market inefficiencies.

**Key Methods:**
- `calculate_expected_value()`: Calculate EV of a bet
- `find_value_bets()`: Find bets with positive EV
- `calculate_kelly_criterion()`: Calculate optimal bet size
- `analyze_odds_movements()`: Analyze how odds change over time
- `compare_bookmaker_odds()`: Compare odds across bookmakers
- `calculate_overround()`: Calculate bookmaker's vig/juice
- `identify_market_efficiency()`: Test market efficiency
- `monte_carlo_simulation()`: Run risk simulation

**Usage:**
```python
from sports_data_analyzer import OddsAnalyzer

analyzer = OddsAnalyzer()
ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)
value_bets = analyzer.find_value_bets(odds_data, probabilities)
```

#### TrendAnalyzer (`trend_analysis.py`)
Identify trends and patterns in sports data and betting markets.

**Key Methods:**
- `identify_team_trends()`: Analyze individual team performance trends
- `analyze_league_trends()`: Analyze league-wide patterns
- `identify_value_trends()`: Identify trends in betting value
- `detect_anomalies()`: Find unusual games or patterns
- `calculate_correlation_matrix()`: Calculate correlations between stats
- `predict_game_outcome_probability()`: Predict game outcomes

**Usage:**
```python
from sports_data_analyzer import TrendAnalyzer

analyzer = TrendAnalyzer()
team_trends = analyzer.identify_team_trends(games_data)
league_trends = analyzer.analyze_league_trends(games_data)
```

### 🎯 models

#### BettingModel (`betting_models.py`)
Base framework for betting strategies and bankroll management.

**Key Methods:**
- `calculate_bet_size()`: Calculate optimal bet size using various methods
- `evaluate_bet()`: Evaluate a potential bet
- `simulate_bet()`: Simulate bet outcomes
- `calculate_performance_metrics()`: Calculate betting performance
- `reset()`: Reset the model to initial state

**Usage:**
```python
from sports_data_analyzer import BettingModel

model = BettingModel(bankroll=1000.0)
bet_size = model.calculate_bet_size(odds=2.0, probability=0.55, method='kelly')
```

#### ArbitrageFinder (`betting_models.py`)
Find and analyze arbitrage opportunities across bookmakers.

**Key Methods:**
- `find_arbitrage_opportunities()`: Find arbitrage opportunities
- `calculate_arbitrage_risk()`: Assess risk of arbitrage opportunities
- `filter_opportunities_by_risk()`: Filter by risk level

**Usage:**
```python
from sports_data_analyzer import ArbitrageFinder

finder = ArbitrageFinder(min_profit_threshold=1.0)
opportunities = finder.find_arbitrage_opportunities(odds_data)
```

#### ValueBettingModel (`betting_models.py`)
Specialized model for identifying and managing value betting opportunities.

**Key Methods:**
- `find_value_bets()`: Find value betting opportunities
- Inherits all BettingModel methods

**Usage:**
```python
from sports_data_analyzer import ValueBettingModel, SimpleProbabilityModel

model = ValueBettingModel(bankroll=1000.0, min_ev_threshold=0.05)
prob_model = SimpleProbabilityModel()
value_positions = model.find_value_bets(odds_data, prob_model)
```

#### SimpleProbabilityModel (`betting_models.py`)
Basic probability model for demonstration purposes.

**Key Methods:**
- `predict_probability()`: Predict outcome probabilities
- `update_ratings()`: Update team ratings based on results

**Usage:**
```python
from sports_data_analyzer import SimpleProbabilityModel

model = SimpleProbabilityModel()
prob = model.predict_probability('Lakers', 'Warriors', 'Lakers')
```

### 🛠 utils

#### helpers.py
Utility functions for odds conversion, formatting, and data manipulation.

**Key Functions:**
- `setup_logging()`: Setup logging configuration
- `validate_odds_format()`: Validate and determine odds format
- `convert_odds()`: Convert odds between formats
- `calculate_implied_probability()`: Calculate probability from odds
- `calculate_payout()`: Calculate potential payout
- `calculate_profit()`: Calculate potential profit
- `create_mock_odds_data()`: Generate mock data for testing
- `generate_report_summary()`: Generate summary reports

**Usage:**
```python
from sports_data_analyzer.utils import convert_odds, create_mock_odds_data

decimal_odds = convert_odds(150, 'american', 'decimal')
mock_data = create_mock_odds_data(10)
```

#### data_validation.py
Functions for validating data structure and content.

**Key Functions:**
- `validate_odds_data()`: Validate odds data structure
- `validate_game_data()`: Validate game data structure
- `validate_probability_estimates()`: Validate probability estimates
- `validate_betting_position()`: Validate betting positions
- `sanitize_data()`: Clean and sanitize data
- `check_data_completeness()`: Check data completeness

**Usage:**
```python
from sports_data_analyzer.utils import validate_odds_data

validation_result = validate_odds_data(odds_data)
if validation_result['is_valid']:
    print("Data is valid")
else:
    print("Errors:", validation_result['errors'])
```

## Import Patterns

### Basic Import
```python
from sports_data_analyzer import OddsAnalyzer, BettingModel
```

### Import with Aliases
```python
from sports_data_analyzer import OddsAnalyzer as OA, BettingModel as BM
```

### Import Specific Functions
```python
from sports_data_analyzer.utils import convert_odds, create_mock_odds_data
```

### Import Everything (Not Recommended)
```python
from sports_data_analyzer import *
```

## Common Workflows

### Value Betting Workflow
1. Collect odds data using `OddsCollector`
2. Estimate probabilities using your model
3. Find value bets using `OddsAnalyzer.find_value_bets()`
4. Calculate optimal bet size using `BettingModel.calculate_bet_size()`
5. Track performance using `BettingModel.calculate_performance_metrics()`

### Arbitrage Workflow
1. Collect odds from multiple bookmakers
2. Find arbitrage opportunities using `ArbitrageFinder`
3. Assess risk using `ArbitrageFinder.calculate_arbitrage_risk()`
4. Calculate optimal stake distribution
5. Execute trades quickly (manual process)

### Trend Analysis Workflow
1. Collect historical data using `SportsDataCollector`
2. Analyze trends using `TrendAnalyzer.identify_team_trends()`
3. Detect anomalies using `TrendAnalyzer.detect_anomalies()`
4. Generate insights and predictions

## Configuration and Setup

### Logging Setup
```python
from sports_data_analyzer.utils import setup_logging

setup_logging('INFO')  # DEBUG, INFO, WARNING, ERROR
```

### API Configuration
```python
from sports_data_analyzer import OddsCollector

# Configure with your API key
collector = OddsCollector(api_key="your_api_key_here")
```

### Model Configuration
```python
from sports_data_analyzer import BettingModel, ValueBettingModel

# Configure betting model
model = BettingModel(bankroll=1000.0)

# Configure value betting model
value_model = ValueBettingModel(
    bankroll=1000.0,
    min_ev_threshold=0.05
)
```

## Error Handling

### Common Exceptions
- `ValueError`: Invalid input parameters
- `ImportError`: Missing dependencies
- `requests.exceptions.RequestException`: API connection issues
- `KeyError`: Missing data fields

### Best Practices
```python
try:
    ev = analyzer.calculate_expected_value(odds, probability)
except ValueError as e:
    print(f"Invalid input: {e}")
except Exception as e:
    print(f"Unexpected error: {e}")
```

## Performance Considerations

### Memory Usage
- Use generators for large datasets
- Process data in batches
- Clear unused variables

### Speed Optimization
- Use appropriate data structures (pandas for large datasets)
- Cache API responses when possible
- Use multiprocessing for intensive calculations

## Testing

### Run Tests
```bash
python -c "
from sports_data_analyzer import *
print('All imports successful!')
"
```

### Validate Data
```python
from sports_data_analyzer.utils import validate_odds_data

# Validate your data before processing
validation = validate_odds_data(your_data)
assert validation['is_valid'], f"Data validation failed: {validation['errors']}"
```

## Integration Examples

### With Pandas
```python
import pandas as pd
from sports_data_analyzer import OddsAnalyzer

# Convert to DataFrame for analysis
df = pd.DataFrame(odds_data)
analyzer = OddsAnalyzer()

# Analyze each row
for _, row in df.iterrows():
    ev = analyzer.calculate_expected_value(row['odds'], row['probability'])
```

### With Machine Learning
```python
from sklearn.ensemble import RandomForestClassifier
from sports_data_analyzer import SportsDataCollector

# Collect training data
collector = SportsDataCollector()
data = collector.get_historical_odds_data()

# Train your model
# (This is just an example - implement your own ML pipeline)
```

## Best Practices

1. **Always validate data** before processing
2. **Use appropriate bet sizing** methods for your risk tolerance
3. **Test with mock data** before using real data
4. **Monitor performance** regularly
5. **Keep learning** about probability and statistics
6. **Comply with API terms** and local regulations

## Troubleshooting

### Import Issues
- Check Python path and package installation
- Verify all dependencies are installed
- Check for naming conflicts

### Data Issues
- Validate data structure using provided functions
- Check for missing or invalid fields
- Ensure data types are correct

### Performance Issues
- Process data in smaller batches
- Use appropriate data structures
- Consider memory usage

## Contributing

When contributing to this educational framework:
1. Maintain the educational focus
2. Add comprehensive documentation
3. Include test cases
4. Follow the existing code style
5. Update documentation as needed

## License and Usage

This package is provided under MIT License for educational purposes. Always:
- Comply with applicable laws and regulations
- Respect API terms of service
- Use responsibly and ethically
- Focus on learning and research