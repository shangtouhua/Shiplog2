"""
Data Validation

This module provides functions for validating sports data and odds data.
"""

from typing import Dict, List, Union, Optional
import logging

logger = logging.getLogger(__name__)

def validate_odds_data(odds_data: List[Dict]) -> Dict[str, Union[bool, List[str]]]:
    """
    Validate odds data structure and content.

    Args:
        odds_data: List of odds data dictionaries

    Returns:
        Validation results with success status and error messages
    """
    validation_result = {
        'is_valid': True,
        'errors': [],
        'warnings': []
    }

    if not odds_data:
        validation_result['is_valid'] = False
        validation_result['errors'].append("Odds data is empty")
        return validation_result

    required_event_fields = ['sport_key', 'home_team', 'away_team', 'bookmakers']
    required_bookmaker_fields = ['key', 'title', 'markets']
    required_market_fields = ['key', 'outcomes']
    required_outcome_fields = ['name', 'price']

    for i, event in enumerate(odds_data):
        # Validate event level
        for field in required_event_fields:
            if field not in event:
                validation_result['is_valid'] = False
                validation_result['errors'].append(f"Event {i}: Missing required field '{field}'")

        if 'bookmakers' in event:
            if not isinstance(event['bookmakers'], list):
                validation_result['is_valid'] = False
                validation_result['errors'].append(f"Event {i}: 'bookmakers' must be a list")
            elif len(event['bookmakers']) == 0:
                validation_result['warnings'].append(f"Event {i}: No bookmakers found")

            # Validate bookmakers
            for j, bookmaker in enumerate(event.get('bookmakers', [])):
                for field in required_bookmaker_fields:
                    if field not in bookmaker:
                        validation_result['is_valid'] = False
                        validation_result['errors'].append(
                            f"Event {i}, Bookmaker {j}: Missing required field '{field}'"
                        )

                if 'markets' in bookmaker:
                    if not isinstance(bookmaker['markets'], list):
                        validation_result['is_valid'] = False
                        validation_result['errors'].append(
                            f"Event {i}, Bookmaker {j}: 'markets' must be a list"
                        )

                    # Validate markets
                    for k, market in enumerate(bookmaker.get('markets', [])):
                        for field in required_market_fields:
                            if field not in market:
                                validation_result['is_valid'] = False
                                validation_result['errors'].append(
                                    f"Event {i}, Bookmaker {j}, Market {k}: Missing required field '{field}'"
                                )

                        if 'outcomes' in market:
                            if not isinstance(market['outcomes'], list):
                                validation_result['is_valid'] = False
                                validation_result['errors'].append(
                                    f"Event {i}, Bookmaker {j}, Market {k}: 'outcomes' must be a list"
                                )
                            elif len(market['outcomes']) < 2:
                                validation_result['warnings'].append(
                                    f"Event {i}, Bookmaker {j}, Market {k}: Less than 2 outcomes found"
                                )

                            # Validate outcomes
                            for l, outcome in enumerate(market.get('outcomes', [])):
                                for field in required_outcome_fields:
                                    if field not in outcome:
                                        validation_result['is_valid'] = False
                                        validation_result['errors'].append(
                                            f"Event {i}, Bookmaker {j}, Market {k}, Outcome {l}: Missing required field '{field}'"
                                        )

                                # Validate odds price
                                if 'price' in outcome:
                                    price = outcome['price']
                                    if not isinstance(price, (int, float)):
                                        validation_result['is_valid'] = False
                                        validation_result['errors'].append(
                                            f"Event {i}, Bookmaker {j}, Market {k}, Outcome {l}: Price must be numeric"
                                        )
                                    elif price < 1.0:
                                        validation_result['is_valid'] = False
                                        validation_result['errors'].append(
                                            f"Event {i}, Bookmaker {j}, Market {k}, Outcome {l}: Price must be >= 1.0"
                                        )

    return validation_result

def validate_game_data(game_data: List[Dict]) -> Dict[str, Union[bool, List[str]]]:
    """
    Validate game data structure and content.

    Args:
        game_data: List of game data dictionaries

    Returns:
        Validation results with success status and error messages
    """
    validation_result = {
        'is_valid': True,
        'errors': [],
        'warnings': []
    }

    if not game_data:
        validation_result['is_valid'] = False
        validation_result['errors'].append("Game data is empty")
        return validation_result

    required_fields = ['home_team', 'away_team', 'home_score', 'away_score']

    for i, game in enumerate(game_data):
        # Validate required fields
        for field in required_fields:
            if field not in game:
                validation_result['is_valid'] = False
                validation_result['errors'].append(f"Game {i}: Missing required field '{field}'")

        # Validate score fields are numeric
        score_fields = ['home_score', 'away_score']
        for field in score_fields:
            if field in game:
                score = game[field]
                if not isinstance(score, (int, float)):
                    validation_result['is_valid'] = False
                    validation_result['errors'].append(
                        f"Game {i}: '{field}' must be numeric, got {type(score)}"
                    )
                elif score < 0:
                    validation_result['is_valid'] = False
                    validation_result['errors'].append(
                        f"Game {i}: '{field}' must be non-negative"
                    )

        # Validate team names are strings
        team_fields = ['home_team', 'away_team']
        for field in team_fields:
            if field in game:
                team = game[field]
                if not isinstance(team, str):
                    validation_result['is_valid'] = False
                    validation_result['errors'].append(
                        f"Game {i}: '{field}' must be a string, got {type(team)}"
                    )
                elif not team.strip():
                    validation_result['warnings'].append(
                        f"Game {i}: '{field}' is empty"
                    )

        # Validate date field if present
        if 'date' in game:
            date_str = game['date']
            if not isinstance(date_str, str):
                validation_result['warnings'].append(
                    f"Game {i}: 'date' should be a string"
                )

    return validation_result

def validate_probability_estimates(probabilities: Dict[str, float]) -> Dict[str, Union[bool, List[str]]]:
    """
    Validate probability estimates.

    Args:
        probabilities: Dictionary of outcome names to probabilities

    Returns:
        Validation results
    """
    validation_result = {
        'is_valid': True,
        'errors': [],
        'warnings': []
    }

    if not probabilities:
        validation_result['is_valid'] = False
        validation_result['errors'].append("Probabilities dictionary is empty")
        return validation_result

    total_probability = sum(probabilities.values())

    for outcome, prob in probabilities.items():
        if not isinstance(prob, (int, float)):
            validation_result['is_valid'] = False
            validation_result['errors'].append(
                f"Probability for '{outcome}' must be numeric, got {type(prob)}"
            )
        elif prob < 0 or prob > 1:
            validation_result['is_valid'] = False
            validation_result['errors'].append(
                f"Probability for '{outcome}' must be between 0 and 1, got {prob}"
            )

    # Check if probabilities sum to approximately 1
    if abs(total_probability - 1.0) > 0.01:  # Allow small rounding errors
        validation_result['warnings'].append(
            f"Probabilities sum to {total_probability:.3f}, expected 1.0"
        )

    return validation_result

def validate_betting_position(position: Dict) -> Dict[str, Union[bool, List[str]]]:
    """
    Validate a betting position.

    Args:
        position: Betting position dictionary

    Returns:
        Validation results
    """
    validation_result = {
        'is_valid': True,
        'errors': [],
        'warnings': []
    }

    required_fields = ['event', 'outcome', 'odds', 'stake', 'bookmaker']

    for field in required_fields:
        if field not in position:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"Missing required field '{field}'")

    # Validate specific fields
    if 'odds' in position:
        odds = position['odds']
        if not isinstance(odds, (int, float)):
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"Odds must be numeric, got {type(odds)}")
        elif odds < 1.0:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"Odds must be >= 1.0, got {odds}")

    if 'stake' in position:
        stake = position['stake']
        if not isinstance(stake, (int, float)):
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"Stake must be numeric, got {type(stake)}")
        elif stake <= 0:
            validation_result['is_valid'] = False
            validation_result['errors'].append(f"Stake must be positive, got {stake}")

    if 'event' in position and not isinstance(position['event'], str):
        validation_result['is_valid'] = False
        validation_result['errors'].append(f"Event must be a string, got {type(position['event'])}")

    if 'outcome' in position and not isinstance(position['outcome'], str):
        validation_result['is_valid'] = False
        validation_result['errors'].append(f"Outcome must be a string, got {type(position['outcome'])}")

    if 'bookmaker' in position and not isinstance(position['bookmaker'], str):
        validation_result['is_valid'] = False
        validation_result['errors'].append(f"Bookmaker must be a string, got {type(position['bookmaker'])}")

    return validation_result

def sanitize_data(data: Union[Dict, List]) -> Union[Dict, List]:
    """
    Sanitize data by removing None values and converting types.

    Args:
        data: Data to sanitize

    Returns:
        Sanitized data
    """
    if isinstance(data, dict):
        sanitized = {}
        for key, value in data.items():
            if value is not None:
                if isinstance(value, (dict, list)):
                    sanitized[key] = sanitize_data(value)
                elif isinstance(value, str):
                    sanitized[key] = value.strip()
                else:
                    sanitized[key] = value
        return sanitized
    elif isinstance(data, list):
        return [sanitize_data(item) for item in data if item is not None]
    else:
        return data

def check_data_completeness(data: List[Dict], required_fields: List[str]) -> Dict[str, float]:
    """
    Check completeness of data fields.

    Args:
        data: List of data dictionaries
        required_fields: List of required field names

    Returns:
        Dictionary with completeness percentages for each field
    """
    if not data:
        return {field: 0.0 for field in required_fields}

    completeness = {}
    total_records = len(data)

    for field in required_fields:
        complete_records = sum(1 for record in data if field in record and record[field] is not None)
        completeness[field] = (complete_records / total_records) * 100

    return completeness