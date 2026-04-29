"""
Sports Data Analyzer - Educational Package for Sports Betting Research

A comprehensive Python package for analyzing sports data and betting odds through
llegitimate APIs and statistical methods. This framework demonstrates probability
theory, risk management, and market analysis concepts for educational purposes.

⚠️ IMPORTANT: This package is for educational and research purposes only.
Not intended for automated betting, gambling software, or illegal activities.

Key Features:
- Odds analysis and expected value calculations
- Kelly criterion and optimal bet sizing
- Arbitrage opportunity detection
- Monte Carlo simulation for risk assessment
- Trend analysis and pattern recognition
- Market efficiency testing

Quick Start:
    from sports_data_analyzer import OddsAnalyzer, BettingModel
    analyzer = OddsAnalyzer()
    model = BettingModel(bankroll=1000.0)
    ev = analyzer.calculate_expected_value(odds=2.0, probability=0.55)

Author: Educational Framework
License: MIT
Version: 1.0.0
"""

__version__ = "1.0.0"
__author__ = "Educational Framework"
__description__ = "Sports data analysis tools for research and education"

from .data_collectors import OddsCollector, SportsDataCollector
from .analysis import OddsAnalyzer, TrendAnalyzer
from .models import BettingModel, ArbitrageFinder, SimpleProbabilityModel, ValueBettingModel

__all__ = [
    'OddsCollector',
    'SportsDataCollector',
    'OddsAnalyzer',
    'TrendAnalyzer',
    'BettingModel',
    'ArbitrageFinder',
    'SimpleProbabilityModel',
    'ValueBettingModel'
]