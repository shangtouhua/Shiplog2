"""
Test Script for Sports Data Analyzer

This script tests the core functionality of the sports data analyzer package
to ensure everything is working correctly.
"""

import sys
import logging
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported successfully."""
    print("Testing imports...")

    try:
        from sports_data_analyzer import (
            OddsCollector, SportsDataCollector, OddsAnalyzer, TrendAnalyzer,
            BettingModel, ArbitrageFinder
        )
        print("✓ Main package imports successful")

        from sports_data_analyzer.utils import (
            setup_logging, validate_odds_format, convert_odds,
            validate_odds_data, validate_game_data, create_mock_odds_data
        )
        print("✓ Utils imports successful")

        return True
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        return False

def test_basic_functionality():
    """Test basic functionality of the package."""
    print("\nTesting basic functionality...")

    try:
        # Test odds conversion
        from sports_data_analyzer.utils import convert_odds

        # Convert American to Decimal
        american_odds = 150
        decimal_odds = convert_odds(american_odds, 'american', 'decimal')
        expected_decimal = 2.5

        if abs(decimal_odds - expected_decimal) < 0.01:
            print("✓ Odds conversion test passed")
        else:
            print(f"✗ Odds conversion failed: expected {expected_decimal}, got {decimal_odds}")
            return False

        # Test mock data generation
        from sports_data_analyzer.utils import create_mock_odds_data
        mock_data = create_mock_odds_data(3)

        if len(mock_data) == 3:
            print("✓ Mock data generation test passed")
        else:
            print(f"✗ Mock data generation failed: expected 3 events, got {len(mock_data)}")
            return False

        # Test data validation
        from sports_data_analyzer.utils import validate_odds_data
        validation_result = validate_odds_data(mock_data)

        if validation_result['is_valid']:
            print("✓ Data validation test passed")
        else:
            print(f"✗ Data validation failed: {validation_result['errors']}")
            return False

        # Test arbitrage finder
        from sports_data_analyzer import ArbitrageFinder
        finder = ArbitrageFinder(min_profit_threshold=0.5)
        opportunities = finder.find_arbitrage_opportunities(mock_data)

        print(f"✓ Arbitrage finder test passed (found {len(opportunities)} opportunities)")

        # Test betting model
        from sports_data_analyzer import BettingModel
        model = BettingModel(bankroll=1000.0)

        bet_evaluation = model.evaluate_bet(odds=2.0, probability=0.55)

        if bet_evaluation['is_value_bet']:
            print("✓ Bet evaluation test passed")
        else:
            print("✗ Bet evaluation failed: bet should be a value bet")
            return False

        # Test trend analyzer
        from sports_data_analyzer import TrendAnalyzer
        analyzer = TrendAnalyzer()

        # Create mock game data
        mock_games = [
            {
                'date': '2023-01-01',
                'home_team': 'Lakers',
                'away_team': 'Warriors',
                'home_score': 100,
                'away_score': 95
            },
            {
                'date': '2023-01-02',
                'home_team': 'Celtics',
                'away_team': 'Heat',
                'home_score': 110,
                'away_score': 105
            }
        ]

        team_trends = analyzer.identify_team_trends(mock_games)

        if 'Lakers' in team_trends and 'Warriors' in team_trends:
            print("✓ Trend analysis test passed")
        else:
            print("✗ Trend analysis failed: teams not found in results")
            return False

        return True

    except Exception as e:
        print(f"✗ Functionality test failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_logging():
    """Test logging setup."""
    print("\nTesting logging setup...")

    try:
        from sports_data_analyzer.utils import setup_logging
        setup_logging('INFO')

        logger = logging.getLogger(__name__)
        logger.info("Test log message")

        print("✓ Logging setup test passed")
        return True

    except Exception as e:
        print(f"✗ Logging setup failed: {e}")
        return False

def main():
    """Run all tests."""
    print("Sports Data Analyzer - Test Suite")
    print("=" * 40)

    tests = [
        test_imports,
        test_basic_functionality,
        test_logging
    ]

    passed = 0
    total = len(tests)

    for test in tests:
        if test():
            passed += 1
        else:
            print(f"Test failed: {test.__name__}")

    print("\n" + "=" * 40)
    print(f"Test Results: {passed}/{total} tests passed")

    if passed == total:
        print("🎉 All tests passed! The package is working correctly.")
        print("\nYou can now run the example script:")
        print("python example_usage.py")
        return 0
    else:
        print("❌ Some tests failed. Please check the error messages above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())