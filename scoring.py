from scanner import Scanner
from dependency import DependencyAnalyzer
from duplicate_detector import DuplicateDetector
from metrics import MetricsCalculator


class Scorer:
    def __init__(self, path):
        self.path = path
        self.health_score = 100
        self.breakdown = {}
    
    def score(self):
        """Generate overall quality score for the codebase."""
        # Collect all metrics
        scanner_results = self._run_scanner()
        dependency_results = self._run_dependency_analyzer()
        duplicate_results = self._run_duplicate_detector()
        metrics_results = self._run_metrics_calculator()
        
        # Apply scoring rules
        self._apply_circular_dependency_penalty(dependency_results)
        self._apply_large_file_penalty(scanner_results)
        self._apply_duplicate_penalty(duplicate_results)
        self._apply_complexity_penalty(metrics_results)
        
        # Clamp score between 0 and 100
        self.health_score = max(0, min(100, self.health_score))
        
        return self.get_results()
    
    def _run_scanner(self):
        """Run Scanner analysis."""
        scanner = Scanner(self.path)
        return scanner.scan()
    
    def _run_dependency_analyzer(self):
        """Run DependencyAnalyzer analysis."""
        analyzer = DependencyAnalyzer(self.path)
        return analyzer.analyze()
    
    def _run_duplicate_detector(self):
        """Run DuplicateDetector analysis."""
        detector = DuplicateDetector(self.path)
        return detector.detect()
    
    def _run_metrics_calculator(self):
        """Run MetricsCalculator analysis."""
        calculator = MetricsCalculator(self.path)
        return calculator.calculate()
    
    def _apply_circular_dependency_penalty(self, results):
        """Apply -5 penalty per circular dependency cycle."""
        cycles_found = results.get('circular_dependencies_found', 0)
        penalty = cycles_found * 5
        self.health_score -= penalty
        self.breakdown['circular_dependencies'] = {
            'count': cycles_found,
            'penalty': penalty
        }
    
    def _apply_large_file_penalty(self, results):
        """Apply -3 penalty per large file (>600 LOC)."""
        large_files = results.get('large_files', [])
        penalty = len(large_files) * 3
        self.health_score -= penalty
        self.breakdown['large_files'] = {
            'count': len(large_files),
            'penalty': penalty,
            'files': large_files
        }
    
    def _apply_duplicate_penalty(self, results):
        """Apply -2 penalty per duplicate group."""
        duplicate_groups = results.get('duplicate_groups', [])
        penalty = len(duplicate_groups) * 2
        self.health_score -= penalty
        self.breakdown['duplicate_functions'] = {
            'groups': len(duplicate_groups),
            'total_duplicated': results.get('total_duplicated_functions', 0),
            'penalty': penalty
        }
    
    def _apply_complexity_penalty(self, results):
        """Apply -1 penalty per function over complexity threshold."""
        functions_over_threshold = results.get('functions_over_threshold', [])
        penalty = len(functions_over_threshold) * 1
        self.health_score -= penalty
        self.breakdown['high_complexity'] = {
            'count': len(functions_over_threshold),
            'penalty': penalty,
            'threshold': results.get('complexity_threshold', 10),
            'avg_complexity': results.get('average_complexity', 0)
        }
    
    def _get_risk_level(self):
        """Classify risk level based on score."""
        if self.health_score >= 80:
            return "Low"
        elif self.health_score >= 60:
            return "Moderate"
        elif self.health_score >= 40:
            return "High"
        else:
            return "Critical"
    
    def calculate_score(self):
        """Calculate numeric quality score."""
        return self.score()
    
    def generate_report(self):
        """Generate a detailed scoring report."""
        results = self.score()
        risk = results['risk_level']
        score = results['health_score']
        
        report = f"Architecture Health Score Report\n"
        report += f"=" * 60 + "\n\n"
        report += f"Overall Health Score: {score}/100\n"
        report += f"Risk Level: {risk}\n\n"
        
        report += "Score Breakdown:\n"
        report += "-" * 60 + "\n"
        
        if self.breakdown.get('circular_dependencies', {}).get('count', 0) > 0:
            cd = self.breakdown['circular_dependencies']
            report += f"Circular Dependencies: {cd['count']} found (-{cd['penalty']} points)\n"
        
        if self.breakdown.get('large_files', {}).get('count', 0) > 0:
            lf = self.breakdown['large_files']
            report += f"Large Files (>600 LOC): {lf['count']} files (-{lf['penalty']} points)\n"
        
        if self.breakdown.get('duplicate_functions', {}).get('groups', 0) > 0:
            df = self.breakdown['duplicate_functions']
            report += f"Duplicate Functions: {df['groups']} groups (-{df['penalty']} points)\n"
        
        if self.breakdown.get('high_complexity', {}).get('count', 0) > 0:
            hc = self.breakdown['high_complexity']
            report += f"High Complexity Functions: {hc['count']} functions (-{hc['penalty']} points)\n"
        
        report += "\nRecommendations:\n"
        report += "-" * 60 + "\n"
        report += self._generate_recommendations()
        
        return report
    
    def _generate_recommendations(self):
        """Generate improvement recommendations based on breakdown."""
        recommendations = []
        
        if self.breakdown.get('circular_dependencies', {}).get('count', 0) > 0:
            recommendations.append("• Refactor to eliminate circular dependencies")
        
        if self.breakdown.get('large_files', {}).get('count', 0) > 0:
            recommendations.append("• Break down large files into smaller modules")
        
        if self.breakdown.get('duplicate_functions', {}).get('groups', 0) > 0:
            recommendations.append("• Extract duplicate functions into shared utilities")
        
        if self.breakdown.get('high_complexity', {}).get('count', 0) > 0:
            recommendations.append("• Simplify complex functions (break into smaller ones)")
        
        if not recommendations:
            recommendations.append("• Maintain current code quality standards")
        
        return "\n".join(recommendations)
    
    def get_results(self):
        """Return structured results."""
        return {
            'health_score': self.health_score,
            'risk_level': self._get_risk_level(),
            'breakdown': self.breakdown
        }
