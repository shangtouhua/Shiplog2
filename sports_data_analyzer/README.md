# Sports Data Analyzer

A comprehensive Python package for analyzing sports data and betting odds for educational and research purposes.

## ⚠️ Important Disclaimer

**This package is for educational and research purposes only.** It demonstrates how to interface with legitimate sports data APIs and analyze betting patterns through statistical methods.

**This is NOT for:**
- Automated betting systems
- Gambling software
- Real-time betting operations
- Any illegal or unethical use

## Quick Start

```python
from sports_data_analyzer import OddsAnalyzer, BettingModel
from sports_data_analyzer.utils import create_mock_odds_data

# Initialize analyzers
analyzer = OddsAnalyzer()
model = BettingModel(bankroll=1000.0)

# Create mock data for demonstration
mock_data = create_mock_odds_data(5)

# Calculate expected value
ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)
print(f"Expected Value: ${ev:.2f}")

if ev > 0:
    print("This is a value bet!")
else:
    print("This bet has negative expected value.")
```

## Installation

```bash
pip install pandas numpy requests python-dateutil
```

## Core Components

### OddsAnalyzer
```python
from sports_data_analyzer import OddsAnalyzer

analyzer = OddsAnalyzer()

# Calculate expected value
ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)

# Find value bets
value_bets = analyzer.find_value_bets(odds_data, estimated_probs)

# Monte Carlo simulation
simulation = analyzer.monte_carlo_simulation(
    odds=2.0, probability=0.55, bankroll=1000, num_simulations=10000
)
```

### BettingModel
```python
from sports_data_analyzer import BettingModel

model = BettingModel(bankroll=1000.0)

# Calculate optimal bet size
bet_size = model.calculate_bet_size(
    odds=2.0, probability=0.55, method='fractional_kelly'
)

# Evaluate a bet
evaluation = model.evaluate_bet(odds=2.0, probability=0.55)
```

### ArbitrageFinder
```python
from sports_data_analyzer import ArbitrageFinder

finder = ArbitrageFinder(min_profit_threshold=1.0)
opportunities = finder.find_arbitrage_opportunities(odds_data)
```

## Key Features

- **Expected Value Calculation**: Determine if bets have positive expectation
- **Kelly Criterion**: Optimal bet sizing for long-term growth
- **Arbitrage Detection**: Find risk-free betting opportunities
- **Market Efficiency Testing**: Analyze how well odds reflect true probabilities
- **Risk Management**: Monte Carlo simulation and drawdown analysis
- **Trend Analysis**: Identify patterns in team performance and betting markets

## Educational Value

This package demonstrates important concepts in:
- Probability theory and expected value
- Risk management and bankroll optimization
- Market efficiency and value discovery
- Statistical analysis and pattern recognition

## Testing

```bash
python -c "from sports_data_analyzer import *; print('Import successful!')"
```

## License

MIT License - for educational use only.

## Complete Documentation

For comprehensive documentation, usage examples, and tutorials, see:
- `../SPORTS_ANALYZER_README.md` - Full English documentation
- `../中文使用说明.md` - Complete Chinese usage guide
- `../快速参考指南.md` - Quick reference guide
- `../example_usage.py` - Working example script

## Disclaimer

This software is provided for educational purposes only. The authors do not endorse or encourage gambling and are not responsible for how the software is used. Always comply with applicable laws and regulations.