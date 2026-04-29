# Sports Data Analyzer - Educational Framework

A comprehensive Python package for analyzing sports data and betting odds for educational and research purposes. This framework demonstrates how to collect, analyze, and interpret sports betting data through legitimate APIs and statistical methods.

## ⚠️ Important Disclaimer

**This package is for educational and research purposes only.** It demonstrates:
- How to interface with legitimate sports data APIs
- Statistical analysis techniques for sports data
- Betting theory and probability concepts
- Risk management principles

**This is NOT for:**
- Automated betting systems
- Gambling software
- Real-time betting operations
- Any illegal or unethical use

Always comply with:
- API terms of service
- Local gambling laws
- Bookmaker policies
- Ethical guidelines

## Features

### Data Collection
- **OddsCollector**: Interface with legitimate odds APIs
- **SportsDataCollector**: Collect sports statistics and historical data
- Support for multiple sports (NBA, NFL, MLB, etc.)
- Rate limiting and error handling

### Analysis Tools
- **OddsAnalyzer**: Analyze betting odds, expected value, and market efficiency
- **TrendAnalyzer**: Identify trends in team performance and betting patterns
- Arbitrage opportunity detection
- Monte Carlo simulation for risk assessment

### Betting Models
- **BettingModel**: Base framework for betting strategies
- **ArbitrageFinder**: Find risk-free betting opportunities
- **ValueBettingModel**: Identify value betting opportunities
- Kelly Criterion and optimal bet sizing

### Utilities
- Data validation and sanitization
- Odds format conversion (decimal, American, fractional)
- Currency formatting
- Logging and error handling

## Installation

```bash
# Navigate to the project directory
cd /Users/shangtouhua/ClaudeProject/ShipLog2

# Create virtual environment (recommended)
python -m venv sports_venv
source sports_venv/bin/activate  # On Windows: sports_venv\Scripts\activate

# Install dependencies
pip install requests pandas numpy python-dateutil
```

## Quick Start

```python
from sports_data_analyzer import OddsCollector, OddsAnalyzer, BettingModel
from sports_data_analyzer.utils import create_mock_odds_data

# Initialize components (for demo, using mock data)
odds_analyzer = OddsAnalyzer()
betting_model = BettingModel(bankroll=1000.0)

# Create mock odds data for demonstration
mock_odds_data = create_mock_odds_data(5)

# Analyze odds for value
estimated_probabilities = {
    'Lakers': 0.6,
    'Warriors': 0.4
}

value_bets = odds_analyzer.find_value_bets(
    mock_odds_data, estimated_probabilities, min_ev_threshold=0.05
)

print(f"Found {len(value_bets)} value betting opportunities")
```

## API Integration

### The Odds API (Recommended)
This package is designed to work with legitimate sports data APIs like [The Odds API](https://the-odds-api.com/):

1. Sign up for a free account at the-odds-api.com
2. Get your API key
3. Use it in your OddsCollector:

```python
collector = OddsCollector(api_key="your_api_key_here")
```

### Alternative Data Sources
- SportsData.io
- ESPN API
- Balldontlie (NBA data)
- Custom data sources

## Core Components

### 1. OddsCollector
```python
from sports_data_analyzer import OddsCollector

collector = OddsCollector(api_key="your_api_key")

# Get available sports
sports = collector.get_sports()

# Get current odds
odds_data = collector.get_odds(
    sport_key="basketball_nba",
    regions="us,eu",
    markets="h2h,spreads,totals"
)

# Find arbitrage opportunities
arbitrage_opps = collector.find_arbitrage_opportunities(odds_data)
```

### 2. OddsAnalyzer
```python
from sports_data_analyzer import OddsAnalyzer

analyzer = OddsAnalyzer()

# Calculate expected value
ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)

# Find value bets
value_bets = analyzer.find_value_bets(odds_data, estimated_probs)

# Run Monte Carlo simulation
simulation = analyzer.monte_carlo_simulation(
    odds=2.0, probability=0.55, bankroll=1000, num_simulations=10000
)
```

### 3. TrendAnalyzer
```python
from sports_data_analyzer import TrendAnalyzer

analyzer = TrendAnalyzer()

# Analyze team trends
team_trends = analyzer.identify_team_trends(games_data)

# Analyze league trends
league_trends = analyzer.analyze_league_trends(games_data)

# Detect anomalies
anomalies = analyzer.detect_anomalies(games_data, threshold=2.0)
```

### 4. Betting Models
```python
from sports_data_analyzer import BettingModel, ArbitrageFinder

# Value betting model
value_model = BettingModel(bankroll=1000.0, min_ev_threshold=0.05)

# Calculate optimal bet size
bet_size = value_model.calculate_bet_size(
    odds=2.0, probability=0.55, method='fractional_kelly'
)

# Arbitrage finder
arbitrage_finder = ArbitrageFinder(min_profit_threshold=1.0)
opportunities = arbitrage_finder.find_arbitrage_opportunities(odds_data)
```

## Running the Example

To see the package in action, run the example script:

```bash
python example_usage.py
```

This will demonstrate:
- Mock data generation
- Arbitrage detection
- Value betting analysis
- Trend analysis
- Performance simulation
- Monte Carlo simulation

## Educational Examples

### Example 1: Expected Value Calculation
```python
from sports_data_analyzer import OddsAnalyzer

analyzer = OddsAnalyzer()

# Calculate if a bet has positive expected value
odds = 2.0  # Decimal odds
estimated_prob = 0.55  # Your estimated probability
ev = analyzer.calculate_expected_value(odds, estimated_prob)

print(f"Expected Value: ${ev:.2f}")
if ev > 0:
    print("This is a value bet!")
else:
    print("This bet has negative expected value.")
```

### Example 2: Kelly Criterion Bet Sizing
```python
from sports_data_analyzer import BettingModel

model = BettingModel(bankroll=1000.0)

# Calculate optimal bet size using Kelly Criterion
bet_size = model.calculate_bet_size(
    odds=2.0, 
    probability=0.55, 
    method='fractional_kelly'  # More conservative
)

print(f"Recommended bet size: ${bet_size:.2f}")
print(f"Percentage of bankroll: {(bet_size/1000)*100:.1f}%")
```

### Example 3: Arbitrage Detection
```python
from sports_data_analyzer import ArbitrageFinder
from sports_data_analyzer.utils import create_mock_odds_data

finder = ArbitrageFinder(min_profit_threshold=1.0)
mock_data = create_mock_odds_data(10)

opportunities = finder.find_arbitrage_opportunities(mock_data)

for opp in opportunities[:3]:
    print(f"Event: {opp['event']}")
    print(f"Profit margin: {opp['profit_margin']:.2f}%")
    print(f"Guaranteed profit: ${opp['guaranteed_profit']:.2f}")
    print()
```

## Data Validation

```python
from sports_data_analyzer.utils import validate_odds_data, validate_game_data

# Validate odds data structure
validation_result = validate_odds_data(odds_data)
if not validation_result['is_valid']:
    print("Validation errors:", validation_result['errors'])
else:
    print("Data is valid")
```

## Package Structure

```
sports_data_analyzer/
├── __init__.py
├── data_collectors/
│   ├── __init__.py
│   ├── odds_api.py
│   └── sports_data.py
├── analysis/
│   ├── __init__.py
│   ├── odds_analyzer.py
│   └── trend_analysis.py
├── models/
│   ├── __init__.py
│   └── betting_models.py
└── utils/
    ├── __init__.py
    ├── helpers.py
    └── data_validation.py
```

## Key Concepts Covered

### Probability Theory
- Implied probability calculation
- Expected value analysis
- Probability calibration

### Risk Management
- Kelly Criterion
- Fractional Kelly
- Bankroll management
- Drawdown analysis

### Market Analysis
- Arbitrage detection
- Market efficiency testing
- Odds movement analysis
- Value betting identification

### Statistical Analysis
- Trend identification
- Anomaly detection
- Correlation analysis
- Monte Carlo simulation

## Learning Resources

This package demonstrates several important concepts:

1. **Expected Value**: Understanding when bets have positive expectation
2. **Kelly Criterion**: Optimal bet sizing for long-term growth
3. **Arbitrage**: Risk-free profit opportunities across markets
4. **Market Efficiency**: How well odds reflect true probabilities
5. **Risk Management**: Managing bankroll and minimizing drawdowns

## Contributing

This is an educational framework. Contributions that enhance the learning value are welcome:

1. Fork the repository
2. Create a feature branch
3. Add tests and documentation
4. Submit a pull request

## License

MIT License - see LICENSE file for details.

## Disclaimer

This software is provided for educational purposes only. The authors and contributors:

- Do not endorse or encourage gambling
- Are not responsible for how the software is used
- Do not guarantee accuracy of analysis or profitability
- Advise users to comply with all applicable laws and regulations

Always gamble responsibly and within your means. If you have a gambling problem, please seek help from professional services.

## Support

For questions about the educational framework:
- Review the example code in `example_usage.py`
- Check the docstrings in each module
- Examine the test data and validation functions

For API-specific questions:
- Consult the API provider's documentation
- Check their support channels
- Review their terms of service