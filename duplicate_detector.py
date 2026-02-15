import os
import ast
import hashlib
import re


class DuplicateDetector:
    def __init__(self, path):
        self.path = path
        self.functions = []
        self.hash_map = {}
        self.duplicate_groups = []
    
    def detect(self):
        """Detect duplicate code in the codebase."""
        self._extract_functions()
        self._find_duplicates()
        return self.get_results()
    
    def _extract_functions(self):
        """Extract all function definitions from Python files."""
        for root, dirs, files in os.walk(self.path):
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'venv', 'env')]
            
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    self._extract_from_file(filepath)
    
    def _extract_from_file(self, filepath):
        """Extract function definitions from a single file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                tree = ast.parse(f.read())
            
            for node in ast.walk(tree):
                if isinstance(node, ast.FunctionDef):
                    func_hash = self._hash_function(node)
                    func_info = {
                        'file': filepath,
                        'name': node.name,
                        'lineno': node.lineno,
                        'hash': func_hash
                    }
                    self.functions.append(func_info)
                    
                    # Group by hash
                    if func_hash not in self.hash_map:
                        self.hash_map[func_hash] = []
                    self.hash_map[func_hash].append(func_info)
        except Exception:
            pass
    
    def _hash_function(self, func_node):
        """Normalize and hash a function body."""
        try:
            # Get function body as string
            body_str = ast.unparse(func_node)
            
            # Normalize: remove leading/trailing whitespace, collapse multiple spaces
            normalized = re.sub(r'\s+', ' ', body_str).strip()
            
            # Hash the normalized body
            return hashlib.md5(normalized.encode()).hexdigest()
        except Exception:
            return None
    
    def _find_duplicates(self):
        """Identify groups of duplicate functions."""
        for func_hash, funcs in self.hash_map.items():
            if len(funcs) > 1:
                # This hash appears multiple times - it's a duplicate group
                group = [
                    {
                        'file': f['file'],
                        'name': f['name'],
                        'lineno': f['lineno']
                    }
                    for f in funcs
                ]
                self.duplicate_groups.append(group)
    
    def find_duplicates(self, min_length=3):
        """Find code blocks that appear more than once."""
        return self.duplicate_groups
    
    def get_results(self):
        """Return structured results."""
        return {
            'total_functions': len(self.functions),
            'duplicate_count': len(self.duplicate_groups),
            'total_duplicated_functions': sum(len(group) for group in self.duplicate_groups),
            'duplicate_groups': self.duplicate_groups,
            'duplicates_by_file': self._group_by_file()
        }
    
    def _group_by_file(self):
        """Group duplicates by file for easier analysis."""
        by_file = {}
        for group in self.duplicate_groups:
            for func in group:
                filepath = func['file']
                if filepath not in by_file:
                    by_file[filepath] = []
                by_file[filepath].append(func['name'])
        return by_file
    
    def report_duplicates(self):
        """Generate a detailed report of duplicate code."""
        results = self.get_results()
        report = f"Duplicate Detection Report\n"
        report += f"=" * 50 + "\n"
        report += f"Total functions: {results['total_functions']}\n"
        report += f"Duplicate groups found: {results['duplicate_count']}\n"
        report += f"Total duplicated functions: {results['total_duplicated_functions']}\n\n"
        
        if results['duplicate_groups']:
            report += "Duplicate Groups:\n"
            report += "-" * 50 + "\n"
            for i, group in enumerate(results['duplicate_groups'], 1):
                report += f"Group {i}:\n"
                for func in group:
                    report += f"  - {func['file']}:{func['lineno']} ({func['name']})\n"
                report += "\n"
        else:
            report += "No duplicates found.\n"
        
        return report
