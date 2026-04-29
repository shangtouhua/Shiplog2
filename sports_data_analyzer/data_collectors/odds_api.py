"""
Odds API Collector

This module provides an interface to collect betting odds from legitimate
sports betting APIs for educational and research purposes.

Note: This is for educational use only. Always check API terms of service
and comply with local laws regarding sports data collection.
"""

import requests
import json
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)

class OddsCollector:
    """
    A class to collect sports betting odds from various APIs.

    This class demonstrates how to interface with legitimate sports odds APIs
    for educational and research purposes.
    """

    def __init__(self, api_key: str, base_url: str = "https://api.the-odds-api.com/v4"):
        """
        Initialize the OddsCollector.

        Args:
            api_key: Your API key for the odds service
            base_url: Base URL for the odds API (default: The Odds API)
        """
        self.api_key = api_key
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'Content-Type': 'application/json',
            'User-Agent': 'SportsDataAnalyzer/1.0 (Educational Use)'
        })

    def get_sports(self) -> List[Dict]:
        """
        Get list of available sports from the API.

        Returns:
            List of sports with their keys and details
        """
        try:
            url = f"{self.base_url}/sports"
            params = {'apiKey': self.api_key}

            response = self.session.get(url, params=params)
            response.raise_for_status()

            sports = response.json()
            logger.info(f"Retrieved {len(sports)} sports from API")
            return sports

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching sports: {e}")
            return []

    def get_odds(self,
                 sport_key: str,
                 regions: str = 'us,eu,uk',
                 markets: str = 'h2h,spreads,totals',
                 odds_format: str = 'decimal') -> List[Dict]:
        """
        Get current odds for a specific sport.

        Args:
            sport_key: The sport key (e.g., 'basketball_nba')
            regions: Comma-separated regions (us, eu, uk)
            markets: Comma-separated market types
            odds_format: Odds format (decimal, american)

        Returns:
            List of events with their odds data
        """
        try:
            url = f"{self.base_url}/sports/{sport_key}/odds"
            params = {
                'apiKey': self.api_key,
                'regions': regions,
                'markets': markets,
                'oddsFormat': odds_format
            }

            response = self.session.get(url, params=params)
            response.raise_for_status()

            odds_data = response.json()
            logger.info(f"Retrieved odds for {len(odds_data)} events")
            return odds_data

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching odds for {sport_key}: {e}")
            return []

    def get_scores(self, sport_key: str, days_from: int = 1) -> List[Dict]:
        """
        Get scores for recent games.

        Args:
            sport_key: The sport key
            days_from: Number of days to look back

        Returns:
            List of games with scores
        """
        try:
            url = f"{self.base_url}/sports/{sport_key}/scores"
            params = {
                'apiKey': self.api_key,
                'daysFrom': days_from
            }

            response = self.session.get(url, params=params)
            response.raise_for_status()

            scores_data = response.json()
            logger.info(f"Retrieved scores for {len(scores_data)} games")
            return scores_data

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching scores for {sport_key}: {e}")
            return []

    def filter_odds_by_bookmaker(self, odds_data: List[Dict],
                                bookmakers: List[str]) -> List[Dict]:
        """
        Filter odds data by specific bookmakers.

        Args:
            odds_data: List of odds data from get_odds()
            bookmakers: List of bookmaker keys to filter by

        Returns:
            Filtered odds data
        """
        filtered_data = []

        for event in odds_data:
            filtered_bookmakers = [
                bm for bm in event.get('bookmakers', [])
                if bm.get('key') in bookmakers
            ]

            if filtered_bookmakers:
                event_copy = event.copy()
                event_copy['bookmakers'] = filtered_bookmakers
                filtered_data.append(event_copy)

        return filtered_data

    def convert_odds_format(self, odds: float,
                           from_format: str,
                           to_format: str) -> float:
        """
        Convert odds between different formats.

        Args:
            odds: The odds value to convert
            from_format: Current format ('decimal', 'american', 'fractional')
            to_format: Target format ('decimal', 'american', 'fractional')

        Returns:
            Converted odds value
        """
        if from_format == to_format:
            return odds

        # Convert to decimal first
        if from_format == 'american':
            if odds > 0:
                decimal_odds = (odds / 100) + 1
            else:
                decimal_odds = (100 / abs(odds)) + 1
        elif from_format == 'fractional':
            # Assuming fractional odds as float (e.g., 2.5 for 5/2)
            decimal_odds = odds + 1
        else:
            decimal_odds = odds

        # Convert from decimal to target format
        if to_format == 'american':
            if decimal_odds >= 2.0:
                return (decimal_odds - 1) * 100
            else:
                return -100 / (decimal_odds - 1)
        elif to_format == 'fractional':
            return decimal_odds - 1
        else:
            return decimal_odds

    def calculate_implied_probability(self, odds: float,
                                    odds_format: str = 'decimal') -> float:
        """
        Calculate implied probability from odds.

        Args:
            odds: The odds value
            odds_format: Format of the odds

        Returns:
            Implied probability (0-1)
        """
        decimal_odds = self.convert_odds_format(odds, odds_format, 'decimal')

        if decimal_odds <= 1:
            return 0.0

        return 1 / decimal_odds

    def find_arbitrage_opportunities(self, odds_data: List[Dict]) -> List[Dict]:
        """
        Find potential arbitrage opportunities in the odds data.

        Args:
            odds_data: List of odds data

        Returns:
            List of arbitrage opportunities
        """
        opportunities = []

        for event in odds_data:
            if len(event.get('bookmakers', [])) < 2:
                continue

            # Find the best odds for each outcome
            best_odds = {}

            for bookmaker in event['bookmakers']:
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':  # Focus on head-to-head markets
                        continue

                    for outcome in market['outcomes']:
                        outcome_name = outcome['name']
                        odds = outcome['price']

                        if outcome_name not in best_odds or odds > best_odds[outcome_name]:
                            best_odds[outcome_name] = odds

            # Check for arbitrage opportunity
            if len(best_odds) >= 2:
                total_implied_prob = sum(1/odds for odds in best_odds.values())

                if total_implied_prob < 1.0:
                    profit_margin = (1/total_implied_prob - 1) * 100
                    opportunities.append({
                        'event': event['home_team'] + ' vs ' + event['away_team'],
                        'sport': event['sport_key'],
                        'best_odds': best_odds,
                        'implied_probability': total_implied_prob,
                        'profit_margin': profit_margin,
                        'timestamp': datetime.now().isoformat()
                    })

        return opportunities

    def close(self):
        """Close the HTTP session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()