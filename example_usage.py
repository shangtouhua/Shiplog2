"""
Example Usage of Sports Data Analyzer

This script demonstrates how to use the sports data analyzer package
for educational and research purposes.
"""

import logging
from sports_data_analyzer import (
    OddsCollector, SportsDataCollector, OddsAnalyzer, TrendAnalyzer,
    BettingModel, ArbitrageFinder, SimpleProbabilityModel
)
from sports_data_analyzer.utils import (
    setup_logging, create_mock_odds_data, generate_report_summary
)

def main():
    """Main function demonstrating the sports data analyzer usage."""
    # Setup logging
    setup_logging('INFO')
    logger = logging.getLogger(__name__)

    print("Sports Data Analyzer - Educational Example")
    print("=" * 50)

    # Example 1: Mock Data Analysis
    print("\n1. Analyzing Mock Odds Data")
    print("-" * 30)

    # Create mock data for demonstration
    mock_odds_data = create_mock_odds_data(5)
    print(f"Generated {len(mock_odds_data)} mock events")

    # Initialize analyzers
    odds_analyzer = OddsAnalyzer()
    trend_analyzer = TrendAnalyzer()
    arbitrage_finder = ArbitrageFinder(min_profit_threshold=1.0)

    # Find arbitrage opportunities
    arbitrage_opportunities = arbitrage_finder.find_arbitrage_opportunities(mock_odds_data)
    print(f"Found {len(arbitrage_opportunities)} arbitrage opportunities")

    for opportunity in arbitrage_opportunities[:3]:  # Show first 3
        print(f"  Event: {opportunity['event']}")
        print(f"  Profit margin: {opportunity['profit_margin']:.2f}%")
        print(f"  Guaranteed profit: ${opportunity['guaranteed_profit']:.2f}")
        print()

    # Example 2: Value Betting Analysis
    print("\n2. Value Betting Analysis")
    print("-" * 30)

    # Create a simple probability model
    prob_model = SimpleProbabilityModel()

    # Initialize value betting model
    from sports_data_analyzer import ValueBettingModel
    value_model = ValueBettingModel(bankroll=1000.0, min_ev_threshold=0.05)

    # Find value bets
    value_positions = value_model.find_value_bets(mock_odds_data, prob_model)
    print(f"Found {len(value_positions)} value betting opportunities")

    for position in value_positions[:3]:  # Show first 3
        print(f"  Event: {position.event}")
        print(f"  Outcome: {position.outcome}")
        print(f"  Odds: {position.odds}")
        print(f"  Recommended stake: ${position.stake:.2f}")
        print(f"  Expected value: ${position.expected_value:.2f}")
        print()

    # Example 3: Trend Analysis
    print("\n3. Trend Analysis")
    print("-" * 30)

    # Create some mock historical data
    sports_collector = SportsDataCollector()
    historical_data = sports_collector.get_historical_odds_data('basketball_nba', 10)

    # Analyze trends
    team_trends = trend_analyzer.identify_team_trends(historical_data)
    league_trends = trend_analyzer.analyze_league_trends(historical_data)

    print(f"Analyzed {len(historical_data)} historical games")
    print(f"Team trends identified for {len(team_trends)} teams")

    # Show league trends
    if league_trends:
        print(f"League average total points: {league_trends.get('scoring_trends', {}).get('overall_avg_score', 0):.1f}")
        print(f"Home win percentage: {league_trends.get('competitive_balance', {}).get('home_win_percentage', 0):.1f}%")

    # Example 4: Performance Simulation
    print("\n4. Betting Performance Simulation")
    print("-" * 30)

    # Simulate some bets
    simulation_model = BettingModel(bankroll=1000.0)

    # Create some mock betting positions
    mock_positions = [
        type('Position', (), {
            'event': 'Lakers vs Warriors',
            'outcome': 'Lakers',
            'odds': 2.0,
            'stake': 50.0,
            'bookmaker': 'Bet365',
            'expected_value': 0.1,
            'probability': 0.55
        }),
        type('Position', (), {
            'event': 'Celtics vs Heat',
            'outcome': 'Celtics',
            'odds': 1.8,
            'stake': 75.0,
            'bookmaker': 'William Hill',
            'expected_value': 0.05,
            'probability': 0.6
        })
    ]

    # Simulate bets (random outcomes for demonstration)
    import random
    for position in mock_positions:
        actual_outcome = random.random() < position.probability
        profit = simulation_model.simulate_bet(position, actual_outcome)
        print(f"  Bet on {position.event}: {'Won' if actual_outcome else 'Lost'} ${abs(profit):.2f}")

    # Show performance metrics
    performance = simulation_model.calculate_performance_metrics()
    if performance:
        print(f"\nPerformance Metrics:")
        print(f"  Total profit: ${performance.get('total_profit', 0):.2f}")
        print(f"  Win rate: {performance.get('win_rate', 0) * 100:.1f}%")
        print(f"  Current bankroll: ${performance.get('current_bankroll', 0):.2f}")

    # Example 5: Monte Carlo Simulation
    print("\n5. Monte Carlo Simulation")
    print("-" * 30)

    # Run Monte Carlo simulation
    simulation_results = odds_analyzer.monte_carlo_simulation(
        odds=2.0,
        probability=0.55,
        bankroll=1000.0,
        num_simulations=1000
    )

    print(f"Monte Carlo Simulation Results (1000 simulations):")
    print(f"  Initial bankroll: ${simulation_results['initial_bankroll']:.2f}")
    print(f"  Average final bankroll: ${simulation_results['final_bankroll_mean']:.2f}")
    print(f"  Profit probability: {simulation_results['profit_probability'] * 100:.1f}%")
    print(f"  Ruin probability: {simulation_results['ruin_probability'] * 100:.1f}%")
    print(f"  Best case: ${simulation_results['best_case']:.2f}")
    print(f"  Worst case: ${simulation_results['worst_case']:.2f}")

    print("\n" + "=" * 50)
    print("Analysis complete! This demonstrates the educational framework.")
    print("Remember: This is for research and learning purposes only.")

if __name__ == "__main__":
    main()