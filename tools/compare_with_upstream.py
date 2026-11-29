import os
import filecmp

dir1 = os.path.abspath('.')
dir2 = r'F:\FlatCAM_beta_8.994_sources\FlatCAM_beta_8.994_sources'

added = []
modified = []
removed = []

ignore_dirs = {'.git', '.venv', '.venv314', '.venvqt6', '__pycache__', '.idea', '.vscode'}

for root, dirs, files in os.walk(dir1):
    dirs[:] = [d for d in dirs if d not in ignore_dirs]
    rel_dir = os.path.relpath(root, dir1)
    target_dir = os.path.join(dir2, rel_dir) if rel_dir != '.' else dir2

    for f in files:
        if f.endswith(('.pyc', '.mo', '.FlatPrj.bak')):
            continue
        rel_file = os.path.normpath(os.path.join(rel_dir, f)) if rel_dir != '.' else f
        file1 = os.path.join(root, f)
        file2 = os.path.join(target_dir, f)

        if not os.path.exists(file2):
            added.append(rel_file)
        else:
            try:
                if not filecmp.cmp(file1, file2, shallow=False):
                    modified.append(rel_file)
            except Exception:
                modified.append(rel_file)

for root, dirs, files in os.walk(dir2):
    dirs[:] = [d for d in dirs if d not in ignore_dirs]
    rel_dir = os.path.relpath(root, dir2)
    target_dir = os.path.join(dir1, rel_dir) if rel_dir != '.' else dir1

    for f in files:
        if f.endswith(('.pyc', '.mo')):
            continue
        rel_file = os.path.normpath(os.path.join(rel_dir, f)) if rel_dir != '.' else f
        file2 = os.path.join(root, f)
        file1 = os.path.join(target_dir, f)
        if not os.path.exists(file1):
            removed.append(rel_file)

print('=== COMPARISON SUMMARY ===')
print(f'Modified files ({len(modified)}):')
for m in sorted(modified):
    print(f'  M {m}')

print(f'\nAdded files (non-assets/non-examples) ({len(added)} total):')
for a in sorted(added):
    if not (a.startswith('excams') or a.startswith('docs') or a.startswith('tools')):
        print(f'  A {a}')

print(f'\nRemoved files ({len(removed)}):')
for r in sorted(removed):
    print(f'  D {r}')
