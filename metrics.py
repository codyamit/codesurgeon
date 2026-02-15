import os
import ast


class MetricsCalculator:
    def __init__(self, path):
        self.path = path
        self.functions = []
        self.total_lines = 0
    
    def calculate(self):
        """Calculate code metrics for the codebase."""
        self._analyze_files()
        return self.get_results()
    
    def _analyze_files(self):
        """Walk through directory and analyze all Python files."""
        for root, dirs, files in os.walk(self.path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'venv', 'env')]
            
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    self._analyze_file(filepath)
    
    def _analyze_file(self, filepath):
        """Analyze a single Python file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
                self.total_lines += len(content.splitlines())
            
            tree = ast.parse(content)
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    complexity = self.cyclomatic_complexity(node)
                    self.functions.append({
                        'file': filepath,
                        'name': node.name,
                        'lineno': node.lineno,
                        'complexity': complexity,
                        'lines': self._count_function_lines(node)
                    })
        except Exception:
            pass
    
    def cyclomatic_complexity(self, func_node):
        """Calculate cyclomatic complexity for a function.
        
        Cyclomatic complexity = 1 + number of branching nodes
        Branching nodes: If, For, While, Try, With, BoolOp
        """
        branching_count = 0
        
        for node in ast.walk(func_node):
            if isinstance(node, (ast.If, ast.For, ast.While, ast.Try, ast.With)):
                branching_count += 1
            elif isinstance(node, ast.BoolOp):
                # Each boolean operator adds complexity
                branching_count += 1
        
        return 1 + branching_count
    
    def _count_function_lines(self, func_node):
        """Count lines in a function."""
        if hasattr(func_node, 'end_lineno') and func_node.end_lineno:
            return func_node.end_lineno - func_node.lineno + 1
        return 0
    
    def lines_of_code(self, filepath):
        """Count lines of code in a file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return len(f.readlines())
        except Exception:
            return 0
    
    def maintainability_index(self, filepath):
        """Calculate maintainability index (simplified)."""
        # Simplified calculation based on average complexity
        if not self.functions:
            return 100
        avg_complexity = sum(f['complexity'] for f in self.functions) / len(self.functions)
        # Simple heuristic: 100 - (avg_complexity * 5)
        return max(0, 100 - (avg_complexity * 5))
    
    def get_results(self):
        """Return structured results."""
        if not self.functions:
            return {
                'total_functions': 0,
                'average_complexity': 0,
                'functions_over_threshold': [],
                'complexity_threshold': 10,
                'total_lines': self.total_lines,
                'all_functions': []
            }
        
        complexities = [f['complexity'] for f in self.functions]
        avg_complexity = sum(complexities) / len(complexities)
        
        functions_over_threshold = [
            {
                'file': f['file'],
                'name': f['name'],
                'lineno': f['lineno'],
                'complexity': f['complexity'],
                'lines': f['lines']
            }
            for f in self.functions if f['complexity'] > 10
        ]
        
        return {
            'total_functions': len(self.functions),
            'average_complexity': round(avg_complexity, 2),
            'min_complexity': min(complexities),
            'max_complexity': max(complexities),
            'functions_over_threshold': functions_over_threshold,
            'complexity_threshold': 10,
            'total_lines': self.total_lines,
            'all_functions': self.functions
        }
