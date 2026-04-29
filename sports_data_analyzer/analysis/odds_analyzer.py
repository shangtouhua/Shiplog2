"""
Odds Analyzer

This module provides tools for analyzing betting odds to identify patterns,
value opportunities, and market inefficiencies for educational purposes.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)

class OddsAnalyzer:
    """
    A class for analyzing betting odds data.

    This class provides methods to analyze odds patterns, identify value bets,
    and study market behavior for educational and research purposes.
    """

    def __init__(self):
        """Initialize the OddsAnalyzer."""
        self.odds_history = []

    def calculate_expected_value(self, odds: float, probability: float,
                               odds_format: str = 'decimal') -> float:
        """
        Calculate the expected value of a bet.

        Args:
            odds: The betting odds
            probability: Your estimated probability of the outcome (0-1)
            odds_format: Format of the odds ('decimal', 'american')

        Returns:
            Expected value of the bet
        """
        if odds_format == 'american':
            if odds > 0:
                decimal_odds = (odds / 100) + 1
            else:
                decimal_odds = (100 / abs(odds)) + 1
        else:
            decimal_odds = odds

        # EV = (Probability of Winning * Amount Won) - (Probability of Losing * Amount Lost)
        # Assuming $1 bet
        amount_won = decimal_odds - 1
        ev = (probability * amount_won) - ((1 - probability) * 1)

        return ev

    def find_value_bets(self, odds_data: List[Dict],
                       estimated_probabilities: Dict[str, float],
                       min_ev_threshold: float = 0.05) -> List[Dict]:
        """
        Find value betting opportunities.

        Args:
            odds_data: List of odds data from API
            estimated_probabilities: Dictionary mapping outcome names to probabilities
            min_ev_threshold: Minimum expected value threshold

        Returns:
            List of value betting opportunities
        """
        value_bets = []

        for event in odds_data:
            event_name = f"{event['home_team']} vs {event['away_team']}"

            for bookmaker in event.get('bookmakers', []):
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':
                        continue

                    for outcome in market['outcomes']:
                        outcome_name = outcome['name']
                        odds = outcome['price']

                        if outcome_name in estimated_probabilities:
                            estimated_prob = estimated_probabilities[outcome_name]
                            ev = self.calculate_expected_value(odds, estimated_prob)

                            if ev > min_ev_threshold:
                                value_bets.append({
                                    'event': event_name,
                                    'outcome': outcome_name,
                                    'bookmaker': bookmaker['title'],
                                    'odds': odds,
                                    'estimated_probability': estimated_prob,
                                    'expected_value': ev,
                                    'implied_probability': 1 / odds,
                                    'edge': ev * 100,  # Edge as percentage
                                    'timestamp': datetime.now().isoformat()
                                })

        # Sort by expected value (highest first)
        value_bets.sort(key=lambda x: x['expected_value'], reverse=True)

        return value_bets

    def calculate_kelly_criterion(self, odds: float, probability: float,
                                odds_format: str = 'decimal') -> float:
        """
        Calculate the Kelly Criterion for optimal bet sizing.

        Args:
            odds: The betting odds
            probability: Estimated probability of winning (0-1)
            odds_format: Format of the odds

        Returns:
            Fraction of bankroll to bet (0-1)
        """
        if odds_format == 'american':
            if odds > 0:
                decimal_odds = (odds / 100) + 1
            else:
                decimal_odds = (100 / abs(odds)) + 1
        else:
            decimal_odds = odds

        # Kelly Criterion: f* = (bp - q) / b
        # where f* is the fraction to bet, b is the odds received on the bet,
        # p is the probability of winning, q is the probability of losing
        b = decimal_odds - 1
        p = probability
        q = 1 - p

        kelly_fraction = (b * p - q) / b if b > 0 else 0

        # Ensure non-negative result
        return max(0, kelly_fraction)

    def analyze_odds_movements(self, historical_odds: List[Dict]) -> Dict:
        """
        Analyze how odds move over time.

        Args:
            historical_odds: List of historical odds data with timestamps

        Returns:
            Analysis of odds movements
        """
        if not historical_odds:
            return {}

        # Convert to DataFrame for easier analysis
        df = pd.DataFrame(historical_odds)

        analysis = {
            'total_events': len(df['event'].unique()),
            'odds_movement_stats': {},
            'volatility_analysis': {},
            'market_efficiency': {}
        }

        # Group by event and analyze odds movements
        for event_name, group in df.groupby('event'):
            group = group.sort_values('timestamp')

            if len(group) < 2:
                continue

            # Calculate odds movement statistics
            odds_changes = group['odds'].pct_change().dropna()

            analysis['odds_movement_stats'][event_name] = {
                'max_odds': group['odds'].max(),
                'min_odds': group['odds'].min(),
                'avg_odds': group['odds'].mean(),
                'odds_volatility': odds_changes.std(),
                'total_movements': len(odds_changes),
                'upward_moves': (odds_changes > 0).sum(),
                'downward_moves': (odds_changes < 0).sum()
            }

        return analysis

    def compare_bookmaker_odds(self, odds_data: List[Dict]) -> Dict:
        """
        Compare odds across different bookmakers.

        Args:
            odds_data: List of odds data from multiple bookmakers

        Returns:
            Comparison analysis
        """
        comparison = {
            'arbitrage_opportunities': [],
            'odds_disparities': [],
            'bookmaker_rankings': {}
        }

        for event in odds_data:
            event_name = f"{event['home_team']} vs {event['away_team']}"

            for bookmaker in event.get('bookmakers', []):
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':
                        continue

                    # Collect all odds for this market
                    all_outcomes = {}
                    for outcome in market['outcomes']:
                        outcome_name = outcome['name']
                        if outcome_name not in all_outcomes:
                            all_outcomes[outcome_name] = []
                        all_outcomes[outcome_name].append({
                            'bookmaker': bookmaker['title'],
                            'odds': outcome['price']
                        })

                    # Find best odds for each outcome
                    best_odds = {}
                    for outcome_name, odds_list in all_outcomes.items():
                        best_odds[outcome_name] = max(odds_list, key=lambda x: x['odds'])

                    # Check for arbitrage opportunity
                    if len(best_odds) >= 2:
                        total_implied_prob = sum(1/odds['odds'] for odds in best_odds.values())

                        if total_implied_prob < 1.0:
                            profit_margin = (1/total_implied_prob - 1) * 100
                            comparison['arbitrage_opportunities'].append({
                                'event': event_name,
                                'profit_margin': profit_margin,
                                'best_odds': best_odds,
                                'total_implied_probability': total_implied_prob
                            })

                    # Find odds disparities
                    for outcome_name, odds_list in all_outcomes.items():
                        if len(odds_list) > 1:
                            max_odds = max(odds_list, key=lambda x: x['odds'])
                            min_odds = min(odds_list, key=lambda x: x['odds'])
                            disparity = (max_odds['odds'] - min_odds['odds']) / min_odds['odds'] * 100

                            if disparity > 5:  # Significant disparity threshold
                                comparison['odds_disparities'].append({
                                    'event': event_name,
                                    'outcome': outcome_name,
                                    'disparity_percent': disparity,
                                    'highest_odds': max_odds,
                                    'lowest_odds': min_odds
                                })

        return comparison

    def calculate_overround(self, odds_data: Dict) -> float:
        """
        Calculate the bookmaker's overround (vig/juice) for a set of odds.

        Args:
            odds_data: Dictionary with outcome names as keys and odds as values

        Returns:
            Overround as a percentage
        """
        implied_probabilities = [1/odds for odds in odds_data.values()]
        total_implied_prob = sum(implied_probabilities)
        overround = (total_implied_prob - 1) * 100

        return overround

    def identify_market_efficiency(self, odds_data: List[Dict],
                                 actual_outcomes: Dict[str, str]) -> Dict:
        """
        Analyze market efficiency by comparing odds to actual outcomes.

        Args:
            odds_data: List of odds data
            actual_outcomes: Dictionary mapping event names to actual winners

        Returns:
            Market efficiency analysis
        """
        efficiency_analysis = {
            'prediction_accuracy': {},
            'favorite_wins': 0,
            'underdog_wins': 0,
            'total_games': 0,
            'calibration_analysis': []
        }

        for event in odds_data:
            event_name = f"{event['home_team']} vs {event['away_team']}"

            if event_name not in actual_outcomes:
                continue

            efficiency_analysis['total_games'] += 1
            actual_winner = actual_outcomes[event_name]

            # Find favorite (lowest odds in decimal)
            favorite_odds = float('inf')
            favorite_outcome = None

            for bookmaker in event.get('bookmakers', []):
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':
                        continue

                    for outcome in market['outcomes']:
                        if outcome['price'] < favorite_odds:
                            favorite_odds = outcome['price']
                            favorite_outcome = outcome['name']

            # Check if favorite won
            if favorite_outcome == actual_winner:
                efficiency_analysis['favorite_wins'] += 1
            else:
                efficiency_analysis['underdog_wins'] += 1

            # Calibration analysis
            implied_prob = 1 / favorite_odds
            outcome = 1 if favorite_outcome == actual_winner else 0

            efficiency_analysis['calibration_analysis'].append({
                'event': event_name,
                'implied_probability': implied_prob,
                'actual_outcome': outcome,
                'favorite': favorite_outcome,
                'actual_winner': actual_winner
            })

        if efficiency_analysis['total_games'] > 0:
            favorite_win_rate = efficiency_analysis['favorite_wins'] / efficiency_analysis['total_games']
            efficiency_analysis['favorite_win_rate'] = favorite_win_rate

        return efficiency_analysis

    def monte_carlo_simulation(self, odds: float, probability: float,
                             bankroll: float, num_simulations: int = 10000) -> Dict:
        """
        Run Monte Carlo simulation for a betting strategy.

        Args:
            odds: Betting odds (decimal)
            probability: Estimated probability of winning
            bankroll: Initial bankroll
            num_simulations: Number of simulations to run

        Returns:
            Simulation results
        """
        kelly_fraction = self.calculate_kelly_criterion(odds, probability)
        bet_size = bankroll * kelly_fraction

        results = []

        for _ in range(num_simulations):
            current_bankroll = bankroll

            # Simulate 100 bets
            for _ in range(100):
                if np.random.random() < probability:
                    # Win
                    current_bankroll += bet_size * (odds - 1)
                else:
                    # Lose
                    current_bankroll -= bet_size

                # Adjust bet size based on new bankroll
                bet_size = current_bankroll * kelly_fraction

                # Stop if bankrupt
                if current_bankroll <= 0:
                    break

            results.append(current_bankroll)

        results = np.array(results)

        return {
            'initial_bankroll': bankroll,
            'kelly_fraction': kelly_fraction,
            'final_bankroll_mean': np.mean(results),
            'final_bankroll_std': np.std(results),
            'profit_probability': np.mean(results > bankroll),
            'ruin_probability': np.mean(results <= 0),
            'median_final_bankroll': np.median(results),
            'best_case': np.max(results),
            'worst_case': np.min(results)
        }