import os
import sys
import shutil

def replace_in_file(file_path, old_str, new_string):
    try:
        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
        if old_str in content:
            new_content = content.replace(old_str, new_string)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            return True
    except Exception as e:
        print(f"Error processing {file_path}: {e}")
    return False

def rename_package(old_package, new_package):
    print(f"Renaming package from {old_package} to {new_package}...")
    
    # 1. Replace strings in all relevant files (code, configs, manifests, etc.)
    extensions_to_process = ('.java', '.kt', '.xml', '.gradle', '.kts', '.pro', '.json', '.sh')
    
    for root, dirs, files in os.walk('.'):
        if '.git' in root or 'build' in root:
            continue
        for file in files:
            if file.endswith(extensions_to_process):
                file_path = os.path.join(root, file)
                if replace_in_file(file_path, old_package, new_package):
                    print(f"Updated: {file_path}")

    # 2. Rename directory structure to match new package
    old_path_rel = old_package.replace('.', os.sep)
    new_path_rel = new_package.replace('.', os.sep)
    
    # Automatically find all source sets (main, google, legacy, etc.)
    source_roots = []
    for root, dirs, files in os.walk('.'):
        if '.git' in root or 'build' in root:
            continue
        if root.endswith(os.sep + 'java') or root.endswith(os.sep + 'kotlin'):
            source_roots.append(root)
            
    for source_root in source_roots:
        old_dir = os.path.join(source_root, old_path_rel)
        if os.path.exists(old_dir):
            new_dir = os.path.join(source_root, new_path_rel)
            print(f"Moving source files: {old_dir} -> {new_dir}")
            
            os.makedirs(os.path.dirname(new_dir), exist_ok=True)
            
            if os.path.exists(new_dir):
                # Merge if directory already exists
                for item in os.listdir(old_dir):
                    s = os.path.join(old_dir, item)
                    d = os.path.join(new_dir, item)
                    if os.path.isdir(s):
                        shutil.copytree(s, d, dirs_exist_ok=True)
                        shutil.rmtree(s)
                    else:
                        shutil.move(s, d)
                os.rmdir(old_dir)
            else:
                shutil.move(old_dir, new_dir)
            
            # Cleanup now-empty parent directories
            parts = old_path_rel.split(os.sep)
            for i in range(len(parts), 0, -1):
                parent_to_check = os.path.join(source_root, *parts[:i])
                if os.path.exists(parent_to_check) and not os.listdir(parent_to_check):
                    os.rmdir(parent_to_check)
                    print(f"Removed empty directory: {parent_to_check}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python rename_package.py <old_package> <new_package>")
        sys.exit(1)
    
    rename_package(sys.argv[1], sys.argv[2])
