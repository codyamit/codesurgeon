from scanner import Scanner
from dependency import DependencyAnalyzer
from metrics import MetricsCalculator
from duplicate_detector import DuplicateDetector


class RecommendationEngine:
    def __init__(self, path):
        self.path = path
        self.recommendations = []
    
    def analyze(self):
        """Analyze codebase and generate recommendations."""
        self.recommendations = []
        
        # Gather all analysis results
        scanner_results = self._run_scanner()
        dependency_results = self._run_dependency_analyzer()
        metrics_results = self._run_metrics_calculator()
        duplicate_results = self._run_duplicate_detector()
        
        # Generate recommendations based on results
        self._recommend_large_file_refactoring(scanner_results)
        self._recommend_complexity_reduction(metrics_results)
        self._recommend_circular_dependency_fixes(dependency_results)
        self._recommend_duplicate_consolidation(duplicate_results)
        
        return self.get_results()
    
    def _run_scanner(self):
        """Run Scanner analysis."""
        scanner = Scanner(self.path)
        return scanner.scan()
    
    def _run_dependency_analyzer(self):
        """Run DependencyAnalyzer analysis."""
        analyzer = DependencyAnalyzer(self.path)
        return analyzer.analyze()
    
    def _run_metrics_calculator(self):
        """Run MetricsCalculator analysis."""
        calculator = MetricsCalculator(self.path)
        return calculator.calculate()
    
    def _run_duplicate_detector(self):
        """Run DuplicateDetector analysis."""
        detector = DuplicateDetector(self.path)
        return detector.detect()
    
    def _recommend_large_file_refactoring(self, scanner_results):
        """Generate recommendations for large files."""
        large_files = scanner_results.get('large_files', [])
        
        for file_info in large_files:
            filepath = file_info['path']
            lines = file_info['lines']
            excess = lines - 600
            
            self.recommendations.append({
                'type': 'large_file',
                'severity': 'high' if lines > 1000 else 'medium',
                'file': filepath,
                'lines': lines,
                'title': f'Break down large file: {filepath}',
                'description': f'This file has {lines} lines ({excess} lines over 600 LOC threshold)',
                'actions': [
                    f'Split {filepath} into multiple focused modules',
                    'Group related classes/functions into separate files',
                    'Consider extracting utilities into a common module'
                ],
                'impact': 'Improves maintainability and testability'
            })
    
    def _recommend_complexity_reduction(self, metrics_results):
        """Generate recommendations for high-complexity functions."""
        high_complexity = metrics_results.get('functions_over_threshold', [])
        
        for func in high_complexity:
            filepath = func['file']
            name = func['name']
            complexity = func['complexity']
            excess = complexity - 10
            
            self.recommendations.append({
                'type': 'high_complexity',
                'severity': 'high' if complexity > 15 else 'medium',
                'file': filepath,
                'function': name,
                'complexity': complexity,
                'title': f'Reduce complexity of {name}() in {filepath}',
                'description': f'Cyclomatic complexity is {complexity} (threshold is 10, excess is {excess})',
                'actions': [
                    f'Break {name}() into smaller functions with single responsibilities',
                    'Extract conditional logic into separate helper functions',
                    'Consider using design patterns (Strategy, State) to reduce branching',
                    'Add unit tests to ensure correctness after refactoring'
                ],
                'impact': 'Reduces bugs and makes code easier to understand'
            })
    
    def _recommend_circular_dependency_fixes(self, dependency_results):
        """Generate recommendations for circular dependencies."""
        cycles = dependency_results.get('cycles', [])
        
        for cycle in cycles:
            cycle_str = ' → '.join(cycle)
            
            self.recommendations.append({
                'type': 'circular_dependency',
                'severity': 'high',
                'modules': cycle,
                'title': f'Break circular dependency: {cycle_str}',
                'description': f'Circular dependency detected: {cycle_str}',
                'actions': [
                    'Move shared functionality to a new independent module',
                    'Use dependency injection to break the cycle',
                    'Reorganize module boundaries to reduce coupling',
                    f'Consider if {cycle[0]} and {cycle[1]} should be merged'
                ],
                'impact': 'Enables better testing and module reusability'
            })
    
    def _recommend_duplicate_consolidation(self, duplicate_results):
        """Generate recommendations for duplicate code."""
        duplicate_groups = duplicate_results.get('duplicate_groups', [])
        
        for i, group in enumerate(duplicate_groups, 1):
            files_and_funcs = [f"{f['file']}:{f['name']}()" for f in group]
            
            self.recommendations.append({
                'type': 'duplicate_code',
                'severity': 'medium',
                'group_id': i,
                'locations': group,
                'title': f'Extract duplicate function group {i}',
                'description': f'Identical implementation found in {len(group)} locations: {", ".join(files_and_funcs)}',
                'actions': [
                    'Create a shared utility module with the common implementation',
                    'Update all occurrences to call the shared function',
                    'Add parameters to handle any minor variations',
                    'Add unit tests for the shared function'
                ],
                'impact': 'Reduces code maintenance burden and ensures consistency'
            })
    
    def get_results(self):
        """Return structured recommendations."""
        # Sort by severity (high first)
        severity_order = {'high': 0, 'medium': 1, 'low': 2}
        sorted_recs = sorted(
            self.recommendations,
            key=lambda x: severity_order.get(x.get('severity', 'low'), 3)
        )
        
        return {
            'total_recommendations': len(sorted_recs),
            'by_type': self._group_by_type(sorted_recs),
            'by_severity': self._group_by_severity(sorted_recs),
            'recommendations': sorted_recs
        }
    
    def _group_by_type(self, recommendations):
        """Group recommendations by type."""
        grouped = {}
        for rec in recommendations:
            rec_type = rec['type']
            if rec_type not in grouped:
                grouped[rec_type] = 0
            grouped[rec_type] += 1
        return grouped
    
    def _group_by_severity(self, recommendations):
        """Group recommendations by severity."""
        grouped = {}
        for rec in recommendations:
            severity = rec.get('severity', 'low')
            if severity not in grouped:
                grouped[severity] = 0
            grouped[severity] += 1
        return grouped
    
    def get_priority_recommendations(self, limit=5):
        """Get top priority recommendations."""
        results = self.get_results()
        return results['recommendations'][:limit]
    
    def generate_report(self):
        """Generate a detailed recommendations report."""
        results = self.get_results()
        
        report = "DETAILED RECOMMENDATIONS\n"
        report += "=" * 70 + "\n\n"
        
        if not results['recommendations']:
            report += "No recommendations at this time. Great job!\n"
            return report
        
        report += f"Total: {results['total_recommendations']} recommendations\n"
        report += f"By Severity: High: {results['by_severity'].get('high', 0)} | "
        report += f"Medium: {results['by_severity'].get('medium', 0)} | "
        report += f"Low: {results['by_severity'].get('low', 0)}\n\n"
        
        for i, rec in enumerate(results['recommendations'], 1):
            severity = rec.get('severity', 'low').upper()
            rec_type = rec['type'].replace('_', ' ').title()
            
            report += f"{i}. [{severity}] {rec['title']}\n"
            report += "-" * 70 + "\n"
            report += f"   {rec['description']}\n\n"
            
            report += "   Actions:\n"
            for action in rec['actions']:
                report += f"   • {action}\n"
            
            report += f"\n   Impact: {rec['impact']}\n\n"
        
        return report
