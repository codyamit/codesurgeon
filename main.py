#!/usr/bin/env python3
import argparse
import sys
import json
from scanner import Scanner
from dependency import DependencyAnalyzer
from metrics import MetricsCalculator
from duplicate_detector import DuplicateDetector
from scoring import Scorer
from refactor_simulator import RefactorSimulator
from recommendation_engine import RecommendationEngine


def print_header(title):
    """Print a formatted section header."""
    width = 70
    print()
    print("=" * width)
    print(f"  {title}")
    print("=" * width)


def print_section(title):
    """Print a formatted subsection header."""
    print(f"\n{title}")
    print("-" * 70)


def print_metric(label, value, unit=""):
    """Print a metric with aligned formatting."""
    unit_str = f" {unit}" if unit else ""
    print(f"  {label:<35} {str(value):>20}{unit_str}")


def print_divider():
    """Print a simple divider line."""
    print("-" * 70)


def output_json(data):
    """Output data as formatted JSON to stdout."""
    print(json.dumps(data, indent=2))


def collect_all_results(path):
    """Collect all analysis results."""
    return {
        'path': path,
        'scanner': Scanner(path).scan(),
        'dependencies': DependencyAnalyzer(path).analyze(),
        'metrics': MetricsCalculator(path).calculate(),
        'duplicates': DuplicateDetector(path).detect(),
        'health_score': Scorer(path).score(),
        'recommendations': RecommendationEngine(path).analyze()
    }


def main():
    parser = argparse.ArgumentParser(
        description="CodeSurgeon - Code quality analysis and refactoring suggestions"
    )
    parser.add_argument(
        "path", 
        help="Path to codebase or file to analyze"
    )
    parser.add_argument(
        "--scan",
        action="store_true",
        help="Scan codebase for code patterns"
    )
    parser.add_argument(
        "--dependencies",
        action="store_true",
        help="Analyze dependencies"
    )
    parser.add_argument(
        "--metrics",
        action="store_true",
        help="Calculate code metrics"
    )
    parser.add_argument(
        "--duplicates",
        action="store_true",
        help="Detect duplicate code"
    )
    parser.add_argument(
        "--score",
        action="store_true",
        help="Generate quality score"
    )
    parser.add_argument(
        "--simulate",
        action="store_true",
        help="Simulate refactoring changes"
    )
    parser.add_argument(
        "--recommendations",
        action="store_true",
        help="Generate actionable recommendations"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results as JSON"
    )
    parser.add_argument(
        "--ci",
        action="store_true",
        help="CI mode: fail if health score below threshold"
    )
    parser.add_argument(
        "--threshold",
        type=int,
        default=80,
        help="Health score threshold for CI mode (default: 80)"
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Run all analyses"
    )
    
    args = parser.parse_args()
    
    # CI mode: run full analysis and check health score
    if args.ci:
        all_results = collect_all_results(args.path)
        health_score = all_results['health_score']['health_score']
        
        if args.json:
            output_json(all_results)
        
        if health_score < args.threshold:
            print(f"CI FAILED: Architecture health {health_score}/100 below threshold {args.threshold}")
            sys.exit(1)
        else:
            print(f"CI PASSED: Architecture health {health_score}/100 meets threshold {args.threshold}")
            sys.exit(0)
    
    # If --json flag is set, collect and output all results
    if args.json:
        output_json(collect_all_results(args.path))
        return
    
    if args.all:
        args.scan = args.dependencies = args.metrics = args.duplicates = args.score = args.recommendations = args.simulate = True
    
    if args.scan:
        scanner = Scanner(args.path)
        results = scanner.scan()
        
        print_header("CODE SCANNER ANALYSIS")
        print_metric("Total Python Files", results['total_files'])
        print_metric("Total Lines of Code", results['total_lines'], "LOC")
        print_metric("Average File Size", results['average_file_size'], "lines")
        print_metric("Largest Files (>600 LOC)", len(results['large_files']))
        
        if results['large_files']:
            print_section("Large Files")
            for file in results['large_files']:
                print(f"  • {file['path']}: {file['lines']} lines")
    
    if args.dependencies:
        analyzer = DependencyAnalyzer(args.path)
        results = analyzer.analyze()
        
        print_header("DEPENDENCY ANALYSIS")
        print_metric("Total Modules", results['total_modules'])
        print_metric("Total Dependencies", results['total_dependencies'])
        print_metric("Circular Dependencies Found", results['circular_dependencies_found'])
        
        if results['cycles']:
            print_section("Circular Dependency Cycles")
            for i, cycle in enumerate(results['cycles'], 1):
                cycle_str = " → ".join(cycle)
                print(f"  {i}. {cycle_str}")
    
    if args.metrics:
        calculator = MetricsCalculator(args.path)
        results = calculator.calculate()
        
        print_header("CODE METRICS")
        print_metric("Total Functions", results['total_functions'])
        print_metric("Average Complexity", results['average_complexity'])
        print_metric("Complexity Range", f"{results['min_complexity']} - {results['max_complexity']}")
        print_metric("Functions Over Threshold (>10)", len(results['functions_over_threshold']))
        print_metric("Total Lines of Code", results['total_lines'], "LOC")
        
        if results['functions_over_threshold']:
            print_section("High Complexity Functions")
            for func in results['functions_over_threshold']:
                print(f"  • {func['file']}:{func['lineno']} ({func['name']}) - Complexity: {func['complexity']}")
    
    if args.duplicates:
        detector = DuplicateDetector(args.path)
        results = detector.detect()
        
        print_header("DUPLICATE CODE DETECTION")
        print_metric("Total Functions", results['total_functions'])
        print_metric("Duplicate Groups Found", results['duplicate_count'])
        print_metric("Total Duplicated Functions", results['total_duplicated_functions'])
        
        if results['duplicate_groups']:
            print_section("Duplicate Function Groups")
            for i, group in enumerate(results['duplicate_groups'], 1):
                print(f"\n  Group {i}:")
                for func in group:
                    print(f"    • {func['file']}:{func['lineno']} ({func['name']})")
    
    if args.score:
        scorer = Scorer(args.path)
        results = scorer.score()
        risk_level = results['risk_level']
        score = results['health_score']
        
        # Special formatting for health score
        print()
        print("╔" + "═" * 68 + "╗")
        print(f"║  ARCHITECTURE HEALTH SCORE: {score}/100 ({risk_level} Risk)".ljust(67) + "║")
        print("╚" + "═" * 68 + "╝")
        
        breakdown = results['breakdown']
        
        print_section("Score Breakdown")
        if breakdown.get('circular_dependencies', {}).get('count', 0) > 0:
            cd = breakdown['circular_dependencies']
            print_metric("Circular Dependencies", f"{cd['count']} found", f"(-{cd['penalty']} pts)")
        
        if breakdown.get('large_files', {}).get('count', 0) > 0:
            lf = breakdown['large_files']
            print_metric("Large Files (>600 LOC)", f"{lf['count']} found", f"(-{lf['penalty']} pts)")
        
        if breakdown.get('duplicate_functions', {}).get('groups', 0) > 0:
            df = breakdown['duplicate_functions']
            print_metric("Duplicate Function Groups", f"{df['groups']} found", f"(-{df['penalty']} pts)")
        
        if breakdown.get('high_complexity', {}).get('count', 0) > 0:
            hc = breakdown['high_complexity']
            print_metric("High Complexity Functions", f"{hc['count']} found", f"(-{hc['penalty']} pts)")
        
        print_section("Recommendations")
        recommendations = scorer._generate_recommendations()
        for rec in recommendations.split('\n'):
            print(f"  {rec}")
    
    if args.recommendations:
        engine = RecommendationEngine(args.path)
        results = engine.analyze()
        
        print_header("RECOMMENDATION ENGINE")
        print_metric("Total Recommendations", results['total_recommendations'])
        print_metric("High Priority Issues", results['by_severity'].get('high', 0))
        print_metric("Medium Priority Issues", results['by_severity'].get('medium', 0))
        print_metric("Low Priority Issues", results['by_severity'].get('low', 0))
        
        if results['recommendations']:
            print_section("Priority Recommendations")
            for i, rec in enumerate(results['recommendations'], 1):
                severity = rec.get('severity', 'low').upper()
                print(f"\n  [{severity}] {i}. {rec['title']}")
                print(f"      {rec['description']}")
                print(f"\n      Actions:")
                for action in rec['actions']:
                    print(f"      • {action}")
                print(f"\n      Impact: {rec['impact']}")
        else:
            print("\n  No recommendations at this time. Great job!")
    
    if args.simulate:
        simulator = RefactorSimulator(args.path)
        simulator.simulate()


if __name__ == "__main__":
    main()
