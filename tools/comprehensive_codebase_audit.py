import os
import re
import ast
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IGNORE_DIRS = {'.git', '.venv', '.venvqt6', '.venv314', '__pycache__', 'build', 'dist', 'dist_installer', 'dist_verified', '.idea', '.vscode'}

def is_ignored(d):
    return d in IGNORE_DIRS or d.startswith('.venv') or d.startswith('.')

PATTERNS = [
    # NumPy removals
    (r'\bnp\.(float|int|bool|complex|object|str)\b(?!\w)', 'Deprecated NumPy alias (np.float/int/bool/etc.)'),
    (r'\bnumpy\.(float|int|bool|complex|object|str)\b(?!\w)', 'Deprecated NumPy alias (numpy.float/int/bool/etc.)'),
    (r'\bnp\.(alltrue|sometrue)\b', 'Removed NumPy function (alltrue/sometrue)'),

    # Collections ABC
    (r'\bcollections\.(Iterable|Mapping|MutableMapping|Sequence|MutableSequence|Callable|Set|MutableSet)\b', 'Moved collections abstract class (must use collections.abc)'),

    # Removed stdlib functions
    (r'\binspect\.getargspec\b', 'Removed function inspect.getargspec (use getfullargspec)'),
    (r'\btime\.clock\b', 'Removed function time.clock (use time.perf_counter)'),
    (r'\bcgi\.(escape|parse_header)\b', 'Removed cgi module/function (Python 3.13+)'),

    # Matplotlib 3.7+ ArtistList
    (r'\.(patches|lines|artists|collections|texts)\.clear\(\)', 'Matplotlib ArtistList has no clear() method'),

    # PyQt5 / Qt6 issues
    (r'\bfrom PyQt5\b', 'Direct PyQt5 import in codebase'),
    (r'\bimport PyQt5\b', 'Direct PyQt5 import in codebase'),
    (r'\.delta\(\)', 'QWheelEvent.delta() is removed in Qt6 (use angleDelta().y())'),
    (r'\bQMatrix\b', 'QMatrix is removed in Qt6 (use QTransform)'),
    (r'\bQRegExp\b', 'QRegExp is deprecated/removed in Qt6 (use QRegularExpression)'),

    # Shapely 2.0 removals
    (r'\bcascaded_union\b', 'Shapely cascaded_union is removed (use unary_union)'),
]

def scan_files():
    total_files = 0
    issues = []
    syntax_errors = []

    for root, dirs, files in os.walk(BASE_DIR):
        dirs[:] = [d for d in dirs if not is_ignored(d)]
        for f in files:
            if not f.endswith('.py'):
                continue
            total_files += 1
            path = os.path.join(root, f)
            rel_path = os.path.relpath(path, BASE_DIR)

            try:
                with open(path, 'r', encoding='utf-8', errors='replace') as fp:
                    content = fp.read()
            except Exception as e:
                issues.append((rel_path, 0, f"Cannot read file: {e}"))
                continue

            # Check AST compilation for syntax errors
            try:
                ast.parse(content, filename=rel_path)
            except SyntaxError as se:
                syntax_errors.append((rel_path, se.lineno, f"SyntaxError: {se.msg}"))

            # Check regex patterns
            if f == 'comprehensive_codebase_audit.py':
                continue
            lines = content.splitlines()
            for lineno, line in enumerate(lines, 1):
                # Ignore comments
                stripped = line.strip()
                if stripped.startswith('#'):
                    continue
                for pat, desc in PATTERNS:
                    if re.search(pat, line):
                        issues.append((rel_path, lineno, f"{desc}: `{line.strip()}`"))

    print(f"Scanned {total_files} Python files.")
    print(f"Found {len(syntax_errors)} syntax errors.")
    for p, l, m in syntax_errors:
        print(f"  [SYNTAX] {p}:{l} -> {m}")

    print(f"\nFound {len(issues)} pattern violations:")
    # Group issues by category/file
    for p, l, m in issues[:100]:
        print(f"  {p}:{l} -> {m}")
    if len(issues) > 100:
        print(f"  ... and {len(issues) - 100} more.")

    return syntax_errors, issues

if __name__ == '__main__':
    syntax_errors, issues = scan_files()
    if syntax_errors or issues:
        sys.exit(1)
    print("\nALL AUDIT CHECKS PASSED PERFECTLY!")
    sys.exit(0)
