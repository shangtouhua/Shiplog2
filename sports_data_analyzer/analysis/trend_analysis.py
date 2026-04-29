"""
Trend Analysis

This module provides tools for analyzing trends in sports data and betting patterns
for educational and research purposes.
"""

import numpy as np
import pandas as pd
from typing import Dict, List, Optional, Tuple
from datetime import datetime, timedelta
import logging
from collections import defaultdict

logger = logging.getLogger(__name__)

class TrendAnalyzer:
    """
    A class for analyzing trends in sports data and betting patterns.

    This class provides methods to identify trends, patterns, and anomalies
    in sports data for educational and research purposes.
    """

    def __init__(self):
        """Initialize the TrendAnalyzer."""
        self.trend_data = []

    def identify_team_trends(self, games_data: List[Dict]) -> Dict[str, Dict]:
        """
        Identify trends for individual teams based on historical performance.

        Args:
            games_data: List of historical game data

        Returns:
            Dictionary of team trend analysis
        """
        team_trends = defaultdict(lambda: {
            'recent_games': [],
            'performance_trend': {},
            'home_away_split': {},
            'scoring_trends': {},
            'win_streak': 0,
            'current_streak_type': None
        })

        # Sort games by date
        sorted_games = sorted(games_data, key=lambda x: x.get('date', ''))

        for game in sorted_games:
            home_team = game.get('home_team')
            away_team = game.get('away_team')
            home_score = game.get('home_score', 0)
            away_score = game.get('away_score', 0)

            # Update home team trends
            self._update_team_trend(team_trends[home_team], game, home_score, away_score, True)

            # Update away team trends
            self._update_team_trend(team_trends[away_team], game, away_score, home_score, False)

        # Calculate final trend metrics
        for team, trends in team_trends.items():
            self._calculate_trend_metrics(trends)

        return dict(team_trends)

    def _update_team_trend(self, team_trend: Dict, game: Dict,
                          team_score: int, opponent_score: int, is_home: bool):
        """Update trend data for a single team."""
        game_result = {
            'date': game.get('date'),
            'score': team_score,
            'opponent_score': opponent_score,
            'is_home': is_home,
            'won': team_score > opponent_score,
            'point_differential': team_score - opponent_score,
            'total_points': team_score + opponent_score
        }

        team_trend['recent_games'].append(game_result)

        # Keep only last 10 games for trend analysis
        if len(team_trend['recent_games']) > 10:
            team_trend['recent_games'].pop(0)

    def _calculate_trend_metrics(self, team_trend: Dict):
        """Calculate trend metrics from recent games."""
        recent_games = team_trend['recent_games']

        if not recent_games:
            return

        # Calculate win streak
        current_streak = 0
        streak_type = None

        for game in reversed(recent_games):
            if streak_type is None:
                streak_type = 'win' if game['won'] else 'loss'
                current_streak = 1
            elif (streak_type == 'win' and game['won']) or (streak_type == 'loss' and not game['won']):
                current_streak += 1
            else:
                break

        team_trend['win_streak'] = current_streak if streak_type == 'win' else -current_streak
        team_trend['current_streak_type'] = streak_type

        # Performance trends (last 5 games vs previous 5)
        if len(recent_games) >= 10:
            recent_5 = recent_games[-5:]
            previous_5 = recent_games[-10:-5]

            recent_win_rate = sum(1 for g in recent_5 if g['won']) / 5
            previous_win_rate = sum(1 for g in previous_5 if g['won']) / 5

            team_trend['performance_trend'] = {
                'recent_win_rate': recent_win_rate,
                'previous_win_rate': previous_win_rate,
                'trend_direction': 'improving' if recent_win_rate > previous_win_rate else 'declining',
                'improvement_rate': recent_win_rate - previous_win_rate
            }

        # Home/Away split
        home_games = [g for g in recent_games if g['is_home']]
        away_games = [g for g in recent_games if not g['is_home']]

        if home_games:
            team_trend['home_away_split']['home_win_rate'] = sum(1 for g in home_games if g['won']) / len(home_games)
            team_trend['home_away_split']['home_avg_score'] = sum(g['score'] for g in home_games) / len(home_games)

        if away_games:
            team_trend['home_away_split']['away_win_rate'] = sum(1 for g in away_games if g['won']) / len(away_games)
            team_trend['home_away_split']['away_avg_score'] = sum(g['score'] for g in away_games) / len(away_games)

        # Scoring trends
        scores = [g['score'] for g in recent_games]
        team_trend['scoring_trends'] = {
            'avg_score': np.mean(scores),
            'score_std': np.std(scores),
            'recent_avg_score': np.mean(scores[-5:]) if len(scores) >= 5 else np.mean(scores),
            'high_scoring_games': sum(1 for s in scores if s > np.mean(scores) + np.std(scores))
        }

    def analyze_league_trends(self, games_data: List[Dict]) -> Dict:
        """
        Analyze league-wide trends from historical game data.

        Args:
            games_data: List of historical game data

        Returns:
            League-wide trend analysis
        """
        if not games_data:
            return {}

        # Convert to DataFrame for analysis
        df = pd.DataFrame(games_data)
        df['date'] = pd.to_datetime(df['date'])
        df = df.sort_values('date')

        # Overall scoring trends
        df['total_points'] = df['home_score'] + df['away_score']
        df['point_differential'] = abs(df['home_score'] - df['away_score'])

        league_trends = {
            'scoring_trends': {},
            'game_characteristics': {},
            'seasonal_patterns': {},
            'competitive_balance': {}
        }

        # Scoring trends over time
        df['month'] = df['date'].dt.month
        monthly_scoring = df.groupby('month')['total_points'].agg(['mean', 'std', 'count'])

        league_trends['scoring_trends'] = {
            'overall_avg_score': df['total_points'].mean(),
            'score_std': df['total_points'].std(),
            'monthly_averages': monthly_scoring['mean'].to_dict(),
            'highest_scoring_month': monthly_scoring['mean'].idxmax(),
            'lowest_scoring_month': monthly_scoring['mean'].idxmin()
        }

        # Game characteristics
        close_games = len(df[df['point_differential'] <= 3])
        blowout_games = len(df[df['point_differential'] >= 20])

        league_trends['game_characteristics'] = {
            'avg_point_differential': df['point_differential'].mean(),
            'close_game_percentage': close_games / len(df) * 100,
            'blowout_percentage': blowout_games / len(df) * 100,
            'total_games_analyzed': len(df)
        }

        # Home team advantage
        home_wins = len(df[df['home_score'] > df['away_score']])
        league_trends['competitive_balance'] = {
            'home_win_percentage': home_wins / len(df) * 100,
            'away_win_percentage': (len(df) - home_wins) / len(df) * 100
        }

        return league_trends

    def identify_value_trends(self, historical_odds: List[Dict],
                            actual_outcomes: Dict[str, str]) -> Dict:
        """
        Identify trends in betting value over time.

        Args:
            historical_odds: List of historical odds data
            actual_outcomes: Dictionary of actual game outcomes

        Returns:
            Value trend analysis
        """
        value_trends = {
            'favorite_performance': {},
            'underdog_opportunities': {},
            'line_movement_analysis': {},
            'seasonal_value_patterns': {}
        }

        # Analyze favorite vs underdog performance
        favorite_results = []
        underdog_results = []

        for odds_data in historical_odds:
            event_name = f"{odds_data['home_team']} vs {odds_data['away_team']}"

            if event_name not in actual_outcomes:
                continue

            actual_winner = actual_outcomes[event_name]

            # Determine favorite (lower odds)
            if odds_data['home_odds'] < odds_data['away_odds']:
                favorite = odds_data['home_team']
                favorite_odds = odds_data['home_odds']
            else:
                favorite = odds_data['away_team']
                favorite_odds = odds_data['away_odds']

            if actual_winner == favorite:
                favorite_results.append({'won': True, 'odds': favorite_odds})
            else:
                underdog_results.append({
                    'won': True,
                    'odds': odds_data['away_odds'] if favorite == odds_data['home_team'] else odds_data['home_odds']
                })

        # Calculate trends
        if favorite_results:
            value_trends['favorite_performance'] = {
                'win_rate': len([r for r in favorite_results if r['won']]) / len(favorite_results),
                'avg_odds': np.mean([r['odds'] for r in favorite_results]),
                'total_favorites': len(favorite_results)
            }

        if underdog_results:
            value_trends['underdog_opportunities'] = {
                'win_rate': len([r for r in underdog_results if r['won']]) / len(underdog_results),
                'avg_odds': np.mean([r['odds'] for r in underdog_results]),
                'total_underdogs': len(underdog_results)
            }

        return value_trends

    def detect_anomalies(self, games_data: List[Dict],
                        threshold: float = 2.0) -> List[Dict]:
        """
        Detect anomalous games that deviate significantly from trends.

        Args:
            games_data: List of game data
            threshold: Standard deviation threshold for anomalies

        Returns:
            List of detected anomalies
        """
        if not games_data:
            return []

        df = pd.DataFrame(games_data)
        df['total_points'] = df['home_score'] + df['away_score']
        df['point_differential'] = abs(df['home_score'] - df['away_score'])

        anomalies = []

        # High scoring anomalies
        avg_total_points = df['total_points'].mean()
        std_total_points = df['total_points'].std()

        high_scoring_games = df[df['total_points'] > avg_total_points + threshold * std_total_points]
        for _, game in high_scoring_games.iterrows():
            anomalies.append({
                'type': 'high_scoring',
                'game': f"{game['home_team']} vs {game['away_team']}",
                'total_points': game['total_points'],
                'deviation': (game['total_points'] - avg_total_points) / std_total_points,
                'date': game.get('date')
            })

        # Blowout anomalies
        avg_differential = df['point_differential'].mean()
        std_differential = df['point_differential'].std()

        blowout_games = df[df['point_differential'] > avg_differential + threshold * std_differential]
        for _, game in blowout_games.iterrows():
            anomalies.append({
                'type': 'blowout',
                'game': f"{game['home_team']} vs {game['away_team']}",
                'point_differential': game['point_differential'],
                'deviation': (game['point_differential'] - avg_differential) / std_differential,
                'date': game.get('date')
            })

        return anomalies

    def calculate_correlation_matrix(self, games_data: List[Dict]) -> Dict:
        """
        Calculate correlations between different game statistics.

        Args:
            games_data: List of game data

        Returns:
            Correlation matrix as dictionary
        """
        if not games_data:
            return {}

        # Extract relevant statistics
        stats_data = []
        for game in games_data:
            stats_data.append({
                'home_score': game.get('home_score', 0),
                'away_score': game.get('away_score', 0),
                'total_points': game.get('home_score', 0) + game.get('away_score', 0),
                'point_differential': abs(game.get('home_score', 0) - game.get('away_score', 0)),
                'home_win': 1 if game.get('home_score', 0) > game.get('away_score', 0) else 0
            })

        df = pd.DataFrame(stats_data)
        correlation_matrix = df.corr().to_dict()

        return correlation_matrix

    def predict_game_outcome_probability(self, team1_stats: Dict,
                                       team2_stats: Dict) -> Dict:
        """
        Predict game outcome probabilities based on team statistics.

        Args:
            team1_stats: Statistics for first team
            team2_stats: Statistics for second team

        Returns:
            Predicted outcome probabilities
        """
        # Simple prediction model based on team statistics
        team1_power_rating = (
            team1_stats.get('win_percentage', 0.5) * 0.4 +
            (team1_stats.get('points_per_game', 100) / 120) * 0.3 +
            (team1_stats.get('point_differential', 0) / 20 + 0.5) * 0.3
        )

        team2_power_rating = (
            team2_stats.get('win_percentage', 0.5) * 0.4 +
            (team2_stats.get('points_per_game', 100) / 120) * 0.3 +
            (team2_stats.get('point_differential', 0) / 20 + 0.5) * 0.3
        )

        # Normalize to probabilities
        total_rating = team1_power_rating + team2_power_rating
        team1_win_prob = team1_power_rating / total_rating
        team2_win_prob = team2_power_rating / total_rating

        return {
            'team1_win_probability': team1_win_prob,
            'team2_win_probability': team2_win_prob,
            'predicted_winner': 'team1' if team1_win_prob > team2_win_prob else 'team2',
            'confidence': abs(team1_win_prob - team2_win_prob)
        }