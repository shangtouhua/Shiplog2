"""
Data Collectors Module

This module contains classes for collecting sports data and betting odds
from legitimate APIs and data sources.
"""

from .odds_api import OddsCollector
from .sports_data import SportsDataCollector

__all__ = ['OddsCollector', 'SportsDataCollector']