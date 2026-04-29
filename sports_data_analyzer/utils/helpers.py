"""
Helper Functions

This module provides utility functions for odds conversion, validation,
and other helper operations.
"""

import logging
from typing import Union, Dict, List
import re

def setup_logging(log_level: str = 'INFO') -> None:
    """
    Setup logging configuration.

    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
    """
    numeric_level = getattr(logging, log_level.upper(), None)
    if not isinstance(numeric_level, int):
        raise ValueError(f'Invalid log level: {log_level}')

    logging.basicConfig(
        level=numeric_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('sports_analyzer.log')
        ]
    )

def validate_odds_format(odds: Union[str, float, int]) -> str:
    """
    Validate and determine the format of odds.

    Args:
        odds: Odds value as string, float, or int

    Returns:
        Format of odds ('decimal', 'american', 'fractional')
    """
    if isinstance(odds, (int, float)):
        if odds > 0:
            return 'decimal' if odds >= 1 else 'american'
        else:
            return 'american'

    odds_str = str(odds).strip()

    # American odds pattern (+150, -200)
    if re.match(r'^[+-]\d+$', odds_str):
        return 'american'

    # Fractional odds pattern (5/2, 3-1)
    if re.match(r'^\d+[/-]\d+$', odds_str):
        return 'fractional'

    # Decimal odds (try to convert to float)
    try:
        float_odds = float(odds_str)
        if float_odds >= 1:
            return 'decimal'
        else:
            return 'american'
    except ValueError:
        raise ValueError(f"Unable to determine odds format for: {odds}")

def convert_odds(odds: Union[str, float, int],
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
    # Normalize input
    if isinstance(odds, str):
        odds = odds.strip()
        if '/' in odds or '-' in odds:
            # Handle fractional odds
            if '/' in odds:
                numerator, denominator = odds.split('/')
            else:
                numerator, denominator = odds.split('-')
            odds = float(numerator.strip()) / float(denominator.strip())
            from_format = 'fractional'
        else:
            odds = float(odds)

    # Convert to decimal first
    if from_format == 'american':
        if odds > 0:
            decimal_odds = (odds / 100) + 1
        else:
            decimal_odds = (100 / abs(odds)) + 1
    elif from_format == 'fractional':
        decimal_odds = odds + 1
    else:  # decimal
        decimal_odds = float(odds)

    # Convert from decimal to target format
    if to_format == 'american':
        if decimal_odds >= 2.0:
            return (decimal_odds - 1) * 100
        else:
            return -100 / (decimal_odds - 1)
    elif to_format == 'fractional':
        return decimal_odds - 1
    else:  # decimal
        return decimal_odds

def format_currency(amount: float, currency: str = 'USD') -> str:
    """
    Format amount as currency.

    Args:
        amount: Amount to format
        currency: Currency code

    Returns:
        Formatted currency string
    """
    if currency == 'USD':
        return f"${amount:,.2f}"
    elif currency == 'EUR':
        return f"€{amount:,.2f}"
    else:
        return f"{currency} {amount:,.2f}"

def calculate_implied_probability(odds: float, odds_format: str = 'decimal') -> float:
    """
    Calculate implied probability from odds.

    Args:
        odds: The odds value
        odds_format: Format of the odds

    Returns:
        Implied probability (0-1)
    """
    decimal_odds = convert_odds(odds, odds_format, 'decimal')

    if decimal_odds <= 1:
        return 0.0

    return 1 / decimal_odds

def calculate_payout(odds: float, stake: float, odds_format: str = 'decimal') -> float:
    """
    Calculate potential payout for a bet.

    Args:
        odds: The odds value
        stake: Amount staked
        odds_format: Format of the odds

    Returns:
        Potential payout (including stake)
    """
    decimal_odds = convert_odds(odds, odds_format, 'decimal')
    return stake * decimal_odds

def calculate_profit(odds: float, stake: float, odds_format: str = 'decimal') -> float:
    """
    Calculate potential profit for a bet.

    Args:
        odds: The odds value
        stake: Amount staked
        odds_format: Format of the odds

    Returns:
        Potential profit (excluding stake)
    """
    payout = calculate_payout(odds, stake, odds_format)
    return payout - stake

def validate_api_response(response_data: Dict) -> bool:
    """
    Validate API response data structure.

    Args:
        response_data: API response data

    Returns:
        True if valid, False otherwise
    """
    required_fields = ['success', 'data']

    for field in required_fields:
        if field not in response_data:
            return False

    return response_data.get('success', False)

def safe_float_conversion(value: Union[str, float, int],
                         default: float = 0.0) -> float:
    """
    Safely convert value to float with default fallback.

    Args:
        value: Value to convert
        default: Default value if conversion fails

    Returns:
        Converted float value
    """
    try:
        return float(value)
    except (ValueError, TypeError):
        return default

def generate_report_summary(data: List[Dict], title: str = "Report") -> str:
    """
    Generate a summary report from data.

    Args:
        data: List of data dictionaries
        title: Report title

    Returns:
        Formatted report string
    """
    if not data:
        return f"{title}\n{'=' * len(title)}\nNo data available.\n"

    report = f"{title}\n{'=' * len(title)}\n"
    report += f"Total records: {len(data)}\n"

    # Add basic statistics if numeric data is present
    if data and isinstance(data[0], dict):
        numeric_fields = []
        for key, value in data[0].items():
            if isinstance(value, (int, float)):
                numeric_fields.append(key)

        for field in numeric_fields:
            values = [item.get(field, 0) for item in data if isinstance(item.get(field), (int, float))]
            if values:
                report += f"{field}: avg={sum(values)/len(values):.2f}, min={min(values):.2f}, max={max(values):.2f}\n"

    return report

def create_mock_odds_data(num_events: int = 5) -> List[Dict]:
    """
    Create mock odds data for testing and demonstration.

    Args:
        num_events: Number of events to generate

    Returns:
        Mock odds data
    """
    import random
    from datetime import datetime, timedelta

    sports = ['basketball_nba', 'football_nfl', 'baseball_mlb']
    teams = {
        'basketball_nba': ['Lakers', 'Warriors', 'Celtics', 'Heat', 'Nets', 'Bucks'],
        'football_nfl': ['Patriots', 'Chiefs', 'Packers', 'Cowboys', '49ers', 'Bills'],
        'baseball_mlb': ['Yankees', 'Dodgers', 'Red Sox', 'Astros', 'Giants', 'Cubs']
    }

    mock_data = []

    for i in range(num_events):
        sport = random.choice(sports)
        sport_teams = teams[sport]
        home_team = random.choice(sport_teams)
        away_team = random.choice([t for t in sport_teams if t != home_team])

        event = {
            'sport_key': sport,
            'home_team': home_team,
            'away_team': away_team,
            'commence_time': (datetime.now() + timedelta(hours=random.randint(1, 48))).isoformat(),
            'bookmakers': []
        }

        # Add bookmakers
        bookmaker_names = ['Bet365', 'William Hill', 'DraftKings', 'FanDuel']
        for bm_name in random.sample(bookmaker_names, random.randint(2, 4)):
            bookmaker = {
                'key': bm_name.lower().replace(' ', '_'),
                'title': bm_name,
                'markets': [
                    {
                        'key': 'h2h',
                        'outcomes': [
                            {
                                'name': home_team,
                                'price': round(random.uniform(1.5, 3.0), 2)
                            },
                            {
                                'name': away_team,
                                'price': round(random.uniform(1.5, 3.0), 2)
                            }
                        ]
                    }
                ]
            }
            event['bookmakers'].append(bookmaker)

        mock_data.append(event)

    return mock_data