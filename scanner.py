import os


class Scanner:
    def __init__(self, path):
        self.path = path
        self.files = []
        self.total_lines = 0
        self.large_files = []
    
    def scan(self):
        """Scan codebase for code patterns and issues."""
        self._collect_python_files()
        return self.get_results()
    
    def _collect_python_files(self):
        """Walk through directory and collect all .py files."""
        for root, dirs, files in os.walk(self.path):
            # Skip hidden directories and common non-source directories
            dirs[:] = [d for d in dirs if not d.startswith('.') and d not in ('__pycache__', 'venv', 'env')]
            
            for file in files:
                if file.endswith('.py'):
                    filepath = os.path.join(root, file)
                    lines = self.analyze_file(filepath)
                    
                    self.files.append({
                        'path': filepath,
                        'lines': lines,
                        'size_kb': os.path.getsize(filepath) / 1024
                    })
                    
                    self.total_lines += lines
                    
                    if lines > 600:
                        self.large_files.append({
                            'path': filepath,
                            'lines': lines
                        })
    
    def analyze_file(self, filepath):
        """Count lines of code in a single file."""
        try:
            with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
                return len(f.readlines())
        except Exception:
            return 0
    
    def get_results(self):
        """Return structured results as dictionary."""
        return {
            'path': self.path,
            'total_files': len(self.files),
            'total_lines': self.total_lines,
            'large_files_count': len(self.large_files),
            'large_files': self.large_files,
            'files': self.files,
            'average_file_size': self.total_lines // len(self.files) if self.files else 0
        }
