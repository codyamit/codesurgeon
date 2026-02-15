import os
import ast
from pathlib import Path


class DependencyAnalyzer:
    def __init__(self, path):
        self.path = path
        self.graph = {}
        self.file_map = {}
        self.cycles = []
    
    def analyze(self):
        """Analyze dependencies in codebase."""
        self.build_dependency_graph()
        self._detect_cycles()
        return self.get_results()
    
    def build_dependency_graph(self):
        """Build a graph of dependencies from Python files."""
        # First pass: collect all module files
        for root, dirs, files in os.walk(self.path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'venv', 'env')]
            
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    module_name = self._filepath_to_module(filepath)
                    self.file_map[module_name] = filepath
                    self.graph[module_name] = set()
        
        # Second pass: extract dependencies
        for module_name, filepath in self.file_map.items():
            imports = self.find_dependencies(filepath)
            # Only add imports that are in the same project
            for imp in imports:
                if imp in self.graph:
                    self.graph[module_name].add(imp)
    
    def find_dependencies(self, filepath):
        """Extract import statements from a Python file."""
        imports = set()
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                tree = ast.parse(f.read())
            
            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        imports.add(alias.name.split('.')[0])
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        imports.add(node.module.split('.')[0])
        except Exception:
            pass
        
        return imports
    
    def _filepath_to_module(self, filepath):
        """Convert filepath to module name."""
        rel_path = os.path.relpath(filepath, self.path)
        # Remove .py extension and convert path separators to dots
        module_name = rel_path.replace('.py', '').replace(os.sep, '.')
        # Handle __init__.py files
        if module_name.endswith('.__init__'):
            module_name = module_name[:-9]
        return module_name
    
    def _detect_cycles(self):
        """Detect circular dependencies using DFS."""
        visited = set()
        rec_stack = set()
        
        for node in self.graph:
            if node not in visited:
                self._dfs(node, visited, rec_stack, [])
    
    def _dfs(self, node, visited, rec_stack, path):
        """DFS to find cycles."""
        visited.add(node)
        rec_stack.add(node)
        path.append(node)
        
        for neighbor in self.graph.get(node, []):
            if neighbor not in visited:
                self._dfs(neighbor, visited, rec_stack, path)
            elif neighbor in rec_stack:
                # Found a cycle
                cycle_start = path.index(neighbor)
                cycle = path[cycle_start:] + [neighbor]
                self.cycles.append(cycle)
        
        path.pop()
        rec_stack.remove(node)
    
    def get_results(self):
        """Return structured results."""
        return {
            'total_modules': len(self.graph),
            'total_dependencies': sum(len(deps) for deps in self.graph.values()),
            'circular_dependencies_found': len(self.cycles),
            'cycles': self.cycles,
            'dependency_graph': {k: list(v) for k, v in self.graph.items()}
        }
