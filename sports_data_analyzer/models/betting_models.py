"""
Betting Models

This module provides classes for building betting models and analyzing
arbitrage opportunities for educational and research purposes.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime
import logging
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class BettingPosition:
    """Data class for representing a betting position."""
    event: str
    outcome: str
    odds: float
    stake: float
    bookmaker: str
    expected_value: float = 0.0
    probability: float = 0.0

class BettingModel:
    """
    A base class for betting models.

    This class provides the foundation for building various betting models
    for educational and research purposes.
    """

    def __init__(self, bankroll: float = 1000.0):
        """
        Initialize the betting model.

        Args:
            bankroll: Initial bankroll for the model
        """
        self.initial_bankroll = bankroll
        self.current_bankroll = bankroll
        self.betting_history = []
        self.performance_metrics = {}

    def calculate_bet_size(self, odds: float, probability: float,
                          method: str = 'kelly') -> float:
        """
        Calculate optimal bet size using various methods.

        Args:
            odds: Betting odds (decimal)
            probability: Estimated probability of winning
            method: Bet sizing method ('kelly', 'fractional_kelly', 'fixed')

        Returns:
            Recommended bet size
        """
        if method == 'kelly':
            # Full Kelly Criterion
            b = odds - 1
            kelly_fraction = (b * probability - (1 - probability)) / b if b > 0 else 0
            return max(0, self.current_bankroll * kelly_fraction)

        elif method == 'fractional_kelly':
            # Fractional Kelly (1/4 Kelly to reduce volatility)
            b = odds - 1
            kelly_fraction = (b * probability - (1 - probability)) / b if b > 0 else 0
            fractional_kelly = kelly_fraction * 0.25  # 1/4 Kelly
            return max(0, self.current_bankroll * fractional_kelly)

        elif method == 'fixed':
            # Fixed fraction of bankroll
            return self.current_bankroll * 0.01  # 1% of bankroll

        else:
            raise ValueError(f"Unknown bet sizing method: {method}")

    def evaluate_bet(self, odds: float, probability: float,
                    odds_format: str = 'decimal') -> Dict:
        """
        Evaluate a potential bet.

        Args:
            odds: Betting odds
            probability: Estimated probability of winning
            odds_format: Format of the odds

        Returns:
            Bet evaluation metrics
        """
        # Convert to decimal odds if needed
        if odds_format == 'american':
            if odds > 0:
                decimal_odds = (odds / 100) + 1
            else:
                decimal_odds = (100 / abs(odds)) + 1
        else:
            decimal_odds = odds

        # Calculate expected value
        ev = (probability * (decimal_odds - 1)) - ((1 - probability) * 1)

        # Calculate implied probability from odds
        implied_prob = 1 / decimal_odds

        # Calculate edge
        edge = (probability - implied_prob) * 100

        # Calculate optimal bet size
        bet_size = self.calculate_bet_size(decimal_odds, probability)

        return {
            'expected_value': ev,
            'implied_probability': implied_prob,
            'estimated_probability': probability,
            'edge': edge,
            'recommended_bet_size': bet_size,
            'is_value_bet': ev > 0,
            'kelly_fraction': bet_size / self.current_bankroll if self.current_bankroll > 0 else 0
        }

    def simulate_bet(self, position: BettingPosition,
                    actual_outcome: bool) -> float:
        """
        Simulate the outcome of a bet.

        Args:
            position: BettingPosition object
            actual_outcome: True if bet wins, False if loses

        Returns:
            Profit/loss from the bet
        """
        if actual_outcome:
            # Win
            profit = position.stake * (position.odds - 1)
        else:
            # Lose
            profit = -position.stake

        # Update bankroll
        self.current_bankroll += profit

        # Record bet
        self.betting_history.append({
            'position': position,
            'actual_outcome': actual_outcome,
            'profit': profit,
            'bankroll_after': self.current_bankroll,
            'timestamp': datetime.now()
        })

        return profit

    def calculate_performance_metrics(self) -> Dict:
        """
        Calculate performance metrics for the betting model.

        Returns:
            Dictionary of performance metrics
        """
        if not self.betting_history:
            return {}

        profits = [bet['profit'] for bet in self.betting_history]
        returns = [profit / self.initial_bankroll for profit in profits]

        total_profit = sum(profits)
        total_return = total_profit / self.initial_bankroll

        win_rate = sum(1 for bet in self.betting_history if bet['actual_outcome']) / len(self.betting_history)

        # Calculate Sharpe ratio (assuming risk-free rate = 0)
        if len(returns) > 1:
            sharpe_ratio = np.mean(returns) / np.std(returns) * np.sqrt(252)  # Annualized
        else:
            sharpe_ratio = 0

        # Calculate maximum drawdown
        cumulative_returns = np.cumsum(profits)
        running_max = np.maximum.accumulate(cumulative_returns)
        drawdowns = cumulative_returns - running_max
        max_drawdown = np.min(drawdowns) if len(drawdowns) > 0 else 0

        self.performance_metrics = {
            'total_profit': total_profit,
            'total_return': total_return,
            'win_rate': win_rate,
            'sharpe_ratio': sharpe_ratio,
            'max_drawdown': max_drawdown,
            'current_bankroll': self.current_bankroll,
            'total_bets': len(self.betting_history),
            'profit_factor': sum(p for p in profits if p > 0) / abs(sum(p for p in profits if p < 0)) if sum(p for p in profits if p < 0) != 0 else float('inf')
        }

        return self.performance_metrics

    def reset(self):
        """Reset the betting model to initial state."""
        self.current_bankroll = self.initial_bankroll
        self.betting_history = []
        self.performance_metrics = {}

class ArbitrageFinder:
    """
    A class for finding and analyzing arbitrage opportunities.

    This class provides tools to identify arbitrage opportunities across
    different bookmakers for educational purposes.
    """

    def __init__(self, min_profit_threshold: float = 1.0):
        """
        Initialize the ArbitrageFinder.

        Args:
            min_profit_threshold: Minimum profit percentage to consider
        """
        self.min_profit_threshold = min_profit_threshold
        self.arbitrage_opportunities = []

    def find_arbitrage_opportunities(self, odds_data: List[Dict]) -> List[Dict]:
        """
        Find arbitrage opportunities in the odds data.

        Args:
            odds_data: List of odds data from multiple bookmakers

        Returns:
            List of arbitrage opportunities
        """
        opportunities = []

        for event in odds_data:
            event_name = f"{event['home_team']} vs {event['away_team']}"

            for bookmaker in event.get('bookmakers', []):
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':
                        continue

                    # Collect all odds for this market across bookmakers
                    all_outcomes = {}

                    for bm in event.get('bookmakers', []):
                        for m in bm.get('markets', []):
                            if m['key'] == market['key']:
                                for outcome in m['outcomes']:
                                    outcome_name = outcome['name']
                                    if outcome_name not in all_outcomes:
                                        all_outcomes[outcome_name] = []
                                    all_outcomes[outcome_name].append({
                                        'bookmaker': bm['title'],
                                        'odds': outcome['price']
                                    })

                    # Find best odds for each outcome
                    if len(all_outcomes) >= 2:
                        best_odds = {}
                        for outcome_name, odds_list in all_outcomes.items():
                            best_odds[outcome_name] = max(odds_list, key=lambda x: x['odds'])

                        # Check for arbitrage opportunity
                        total_implied_prob = sum(1/odds['odds'] for odds in best_odds.values())

                        if total_implied_prob < 1.0:
                            profit_margin = (1/total_implied_prob - 1) * 100

                            if profit_margin >= self.min_profit_threshold:
                                # Calculate optimal stake distribution
                                stakes = self._calculate_optimal_stakes(best_odds, total_implied_prob)

                                opportunity = {
                                    'event': event_name,
                                    'sport': event['sport_key'],
                                    'profit_margin': profit_margin,
                                    'total_implied_probability': total_implied_prob,
                                    'best_odds': best_odds,
                                    'optimal_stakes': stakes,
                                    'guaranteed_profit': min(stake_info['profit'] for stake_info in stakes.values()),
                                    'timestamp': datetime.now().isoformat()
                                }

                                opportunities.append(opportunity)

        self.arbitrage_opportunities.extend(opportunities)
        return opportunities

    def _calculate_optimal_stakes(self, best_odds: Dict, total_implied_prob: float) -> Dict:
        """
        Calculate optimal stake distribution for arbitrage.

        Args:
            best_odds: Dictionary of best odds for each outcome
            total_implied_prob: Total implied probability

        Returns:
            Optimal stake distribution
        """
        # Assume $100 total stake for calculation
        total_stake = 100.0

        stakes = {}
        for outcome_name, odds_info in best_odds.items():
            odds = odds_info['odds']
            implied_prob = 1 / odds

            # Stake proportional to implied probability
            stake = (implied_prob / total_implied_prob) * total_stake

            # Calculate return for this outcome
            return_amount = stake * odds

            # Calculate profit (should be same for all outcomes)
            profit = return_amount - total_stake

            stakes[outcome_name] = {
                'bookmaker': odds_info['bookmaker'],
                'odds': odds,
                'stake': stake,
                'return': return_amount,
                'profit': profit
            }

        return stakes

    def calculate_arbitrage_risk(self, opportunity: Dict) -> Dict:
        """
        Calculate risk metrics for an arbitrage opportunity.

        Args:
            opportunity: Arbitrage opportunity dictionary

        Returns:
            Risk analysis
        """
        profit_margin = opportunity['profit_margin']

        # Risk factors
        risk_analysis = {
            'execution_risk': 'Low' if profit_margin > 5 else 'Medium' if profit_margin > 2 else 'High',
            'liquidity_risk': 'Low',  # Assuming sufficient liquidity
            'odds_movement_risk': 'Medium',  # Odds can change quickly
            'bookmaker_limit_risk': 'Medium',  # Bookmakers may limit arbitrage bettors
            'overall_risk': 'Low' if profit_margin > 5 else 'Medium'
        }

        return risk_analysis

    def filter_opportunities_by_risk(self, opportunities: List[Dict],
                                   max_risk: str = 'Medium') -> List[Dict]:
        """
        Filter arbitrage opportunities by risk level.

        Args:
            opportunities: List of arbitrage opportunities
            max_risk: Maximum acceptable risk level

        Returns:
            Filtered opportunities
        """
        risk_levels = {'Low': 1, 'Medium': 2, 'High': 3}
        max_risk_value = risk_levels.get(max_risk, 2)

        filtered_opportunities = []

        for opportunity in opportunities:
            risk_analysis = self.calculate_arbitrage_risk(opportunity)
            overall_risk = risk_analysis['overall_risk']
            risk_value = risk_levels.get(overall_risk, 3)

            if risk_value <= max_risk_value:
                filtered_opportunities.append(opportunity)

        return filtered_opportunities

class ValueBettingModel(BettingModel):
    """
    A value betting model that focuses on identifying value opportunities.

    This model uses expected value calculations to identify bets with positive EV.
    """

    def __init__(self, bankroll: float = 1000.0, min_ev_threshold: float = 0.05):
        """
        Initialize the value betting model.

        Args:
            bankroll: Initial bankroll
            min_ev_threshold: Minimum expected value threshold
        """
        super().__init__(bankroll)
        self.min_ev_threshold = min_ev_threshold

    def find_value_bets(self, odds_data: List[Dict],
                       probability_model) -> List[BettingPosition]:
        """
        Find value betting opportunities.

        Args:
            odds_data: List of odds data
            probability_model: Model that provides probability estimates

        Returns:
            List of value betting positions
        """
        value_positions = []

        for event in odds_data:
            event_name = f"{event['home_team']} vs {event['away_team']}"

            for bookmaker in event.get('bookmakers', []):
                for market in bookmaker.get('markets', []):
                    if market['key'] != 'h2h':
                        continue

                    for outcome in market['outcomes']:
                        outcome_name = outcome['name']
                        odds = outcome['price']

                        # Get probability estimate from model
                        probability = probability_model.predict_probability(
                            event['home_team'], event['away_team'], outcome_name
                        )

                        # Evaluate the bet
                        evaluation = self.evaluate_bet(odds, probability)

                        if evaluation['is_value_bet'] and evaluation['expected_value'] >= self.min_ev_threshold:
                            position = BettingPosition(
                                event=event_name,
                                outcome=outcome_name,
                                odds=odds,
                                stake=evaluation['recommended_bet_size'],
                                bookmaker=bookmaker['title'],
                                expected_value=evaluation['expected_value'],
                                probability=probability
                            )

                            value_positions.append(position)

        return value_positions

class SimpleProbabilityModel:
    """
    A simple probability model for demonstration purposes.

    In practice, you would use more sophisticated models based on
    team statistics, historical data, etc.
    """

    def __init__(self):
        """Initialize the simple probability model."""
        self.team_ratings = {}

    def predict_probability(self, home_team: str, away_team: str,
                          outcome: str) -> float:
        """
        Predict probability of an outcome.

        Args:
            home_team: Home team name
            away_team: Away team name
            outcome: Outcome name (team name)

        Returns:
            Estimated probability (0-1)
        """
        # Simple model: assume equal probability with home advantage
        home_advantage = 0.55  # Home team wins 55% of the time on average

        if outcome == home_team:
            return home_advantage
        elif outcome == away_team:
            return 1 - home_advantage
        else:
            # Handle other outcomes (draws, etc.)
            return 0.0

    def update_ratings(self, game_result: Dict):
        """
        Update team ratings based on game result.

        Args:
            game_result: Dictionary containing game result information
        """
        # Simple rating update - in practice, use more sophisticated methods
        pass