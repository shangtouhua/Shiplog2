"""
Sports Data Collector

This module provides tools to collect general sports statistics and data
from various legitimate sources for educational and research purposes.
"""

import requests
import json
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Union
import logging

logger = logging.getLogger(__name__)

class SportsDataCollector:
    """
    A class to collect sports statistics and data from various APIs.

    This class demonstrates how to interface with legitimate sports data APIs
    for educational and research purposes.
    """

    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize the SportsDataCollector.

        Args:
            api_key: API key for sports data service (optional for some sources)
        """
        self.api_key = api_key
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'SportsDataAnalyzer/1.0 (Educational Use)'
        })

    def get_nba_teams(self) -> List[Dict]:
        """
        Get NBA team information (example using a free API).

        Returns:
            List of NBA teams with basic information
        """
        try:
            url = "https://www.balldontlie.io/api/v1/teams"
            response = self.session.get(url)
            response.raise_for_status()

            data = response.json()
            teams = data.get('data', [])
            logger.info(f"Retrieved {len(teams)} NBA teams")
            return teams

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching NBA teams: {e}")
            return []

    def get_nba_games(self, season: int = 2023, team_id: Optional[int] = None) -> List[Dict]:
        """
        Get NBA games for a specific season.

        Args:
            season: NBA season year (e.g., 2023 for 2023-2024 season)
            team_id: Optional team ID to filter games

        Returns:
            List of NBA games
        """
        try:
            url = "https://www.balldontlie.io/api/v1/games"
            params = {
                'seasons[]': season,
                'per_page': 100,
                'page': 1
            }

            if team_id:
                params['team_ids[]'] = team_id

            all_games = []

            while True:
                response = self.session.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                games = data.get('data', [])
                all_games.extend(games)

                # Check if there are more pages
                meta = data.get('meta', {})
                if meta.get('next_page') is None:
                    break

                params['page'] = meta['next_page']

                # Rate limiting
                import time
                time.sleep(0.1)

            logger.info(f"Retrieved {len(all_games)} NBA games for season {season}")
            return all_games

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching NBA games: {e}")
            return []

    def get_nba_players(self, team_id: Optional[int] = None,
                       search: Optional[str] = None) -> List[Dict]:
        """
        Get NBA player information.

        Args:
            team_id: Optional team ID to filter players
            search: Optional search term for player names

        Returns:
            List of NBA players
        """
        try:
            url = "https://www.balldontlie.io/api/v1/players"
            params = {'per_page': 100, 'page': 1}

            if team_id:
                params['team_ids[]'] = team_id
            if search:
                params['search'] = search

            all_players = []

            while True:
                response = self.session.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                players = data.get('data', [])
                all_players.extend(players)

                # Check if there are more pages
                meta = data.get('meta', {})
                if meta.get('next_page') is None:
                    break

                params['page'] = meta['next_page']

                # Rate limiting
                import time
                time.sleep(0.1)

            logger.info(f"Retrieved {len(all_players)} NBA players")
            return all_players

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching NBA players: {e}")
            return []

    def get_nba_stats(self, game_id: Optional[int] = None,
                     player_id: Optional[int] = None,
                     team_id: Optional[int] = None) -> List[Dict]:
        """
        Get NBA statistics for games, players, or teams.

        Args:
            game_id: Optional game ID
            player_id: Optional player ID
            team_id: Optional team ID

        Returns:
            List of statistics records
        """
        try:
            url = "https://www.balldontlie.io/api/v1/stats"
            params = {'per_page': 100, 'page': 1}

            if game_id:
                params['game_ids[]'] = game_id
            if player_id:
                params['player_ids[]'] = player_id
            if team_id:
                params['team_ids[]'] = team_id

            all_stats = []

            while True:
                response = self.session.get(url, params=params)
                response.raise_for_status()

                data = response.json()
                stats = data.get('data', [])
                all_stats.extend(stats)

                # Check if there are more pages
                meta = data.get('meta', {})
                if meta.get('next_page') is None:
                    break

                params['page'] = meta['next_page']

                # Rate limiting
                import time
                time.sleep(0.1)

            logger.info(f"Retrieved {len(all_stats)} statistics records")
            return all_stats

        except requests.exceptions.RequestException as e:
            logger.error(f"Error fetching NBA stats: {e}")
            return []

    def get_historical_odds_data(self, sport: str = 'basketball_nba',
                               days_back: int = 30) -> List[Dict]:
        """
        Simulate historical odds data collection for analysis.

        Note: This is a simulation for educational purposes.
        In practice, you would use paid APIs or data providers.

        Args:
            sport: Sport type
            days_back: Number of days to look back

        Returns:
            Simulated historical odds data
        """
        import random

        # This is simulated data for educational purposes
        sports_mapping = {
            'basketball_nba': ['Lakers', 'Warriors', 'Celtics', 'Heat', 'Nets'],
            'football_nfl': ['Patriots', 'Chiefs', 'Packers', 'Cowboys', '49ers'],
            'baseball_mlb': ['Yankees', 'Dodgers', 'Red Sox', 'Astros', 'Giants']
        }

        teams = sports_mapping.get(sport, ['Team A', 'Team B', 'Team C'])
        historical_data = []

        for i in range(days_back):
            date = datetime.now() - timedelta(days=i)

            # Simulate 2-4 games per day
            num_games = random.randint(2, 4)

            for _ in range(num_games):
                home_team = random.choice(teams)
                away_team = random.choice([t for t in teams if t != home_team])

                # Simulate odds
                home_odds = round(random.uniform(1.5, 3.0), 2)
                away_odds = round(random.uniform(1.5, 3.0), 2)

                # Simulate actual outcome
                home_score = random.randint(80, 120)
                away_score = random.randint(80, 120)

                game_data = {
                    'date': date.strftime('%Y-%m-%d'),
                    'sport': sport,
                    'home_team': home_team,
                    'away_team': away_team,
                    'home_odds': home_odds,
                    'away_odds': away_odds,
                    'home_score': home_score,
                    'away_score': away_score,
                    'home_won': home_score > away_score
                }

                historical_data.append(game_data)

        logger.info(f"Generated {len(historical_data)} historical data points")
        return historical_data

    def calculate_team_statistics(self, games_data: List[Dict]) -> Dict[str, Dict]:
        """
        Calculate basic team statistics from games data.

        Args:
            games_data: List of game data

        Returns:
            Dictionary of team statistics
        """
        team_stats = {}

        for game in games_data:
            home_team = game.get('home_team')
            away_team = game.get('away_team')
            home_score = game.get('home_score', 0)
            away_score = game.get('away_score', 0)

            # Initialize team stats if not exists
            for team in [home_team, away_team]:
                if team not in team_stats:
                    team_stats[team] = {
                        'games_played': 0,
                        'wins': 0,
                        'losses': 0,
                        'points_for': 0,
                        'points_against': 0,
                        'home_games': 0,
                        'away_games': 0,
                        'home_wins': 0,
                        'away_wins': 0
                    }

            # Update home team stats
            team_stats[home_team]['games_played'] += 1
            team_stats[home_team]['home_games'] += 1
            team_stats[home_team]['points_for'] += home_score
            team_stats[home_team]['points_against'] += away_score

            if home_score > away_score:
                team_stats[home_team]['wins'] += 1
                team_stats[home_team]['home_wins'] += 1
            else:
                team_stats[home_team]['losses'] += 1

            # Update away team stats
            team_stats[away_team]['games_played'] += 1
            team_stats[away_team]['away_games'] += 1
            team_stats[away_team]['points_for'] += away_score
            team_stats[away_team]['points_against'] += home_score

            if away_score > home_score:
                team_stats[away_team]['wins'] += 1
                team_stats[away_team]['away_wins'] += 1
            else:
                team_stats[away_team]['losses'] += 1

        # Calculate derived statistics
        for team, stats in team_stats.items():
            if stats['games_played'] > 0:
                stats['win_percentage'] = stats['wins'] / stats['games_played']
                stats['points_per_game'] = stats['points_for'] / stats['games_played']
                stats['points_against_per_game'] = stats['points_against'] / stats['games_played']
                stats['point_differential'] = stats['points_for'] - stats['points_against']

        return team_stats

    def close(self):
        """Close the HTTP session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()