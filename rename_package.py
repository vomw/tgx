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

def rename_package(old_packages, new_package):
    print(f"Renaming packages {old_packages} to {new_package}...")
    
    # Define file types to process
    extensions_to_process = ('.java', '.kt', '.xml', '.gradle', '.kts', '.pro', '.json', '.sh', '.c', '.cpp', '.h', '.cmake')
    
    # First, move all directories
    for old_package in old_packages:
        print(f"Processing directory moves for old package: {old_package}")
        old_path_rel = old_package.replace('.', os.sep)
        new_path_rel = new_package.replace('.', os.sep)
        
        source_roots = []
        for root, dirs, files in os.walk('.'):
            if '.git' in root:
                continue
            if root.endswith(os.sep + 'java') or root.endswith(os.sep + 'kotlin'):
                source_roots.append(root)
                
        for source_root in source_roots:
            old_dir = os.path.join(source_root, old_path_rel)
            if os.path.exists(old_dir):
                new_dir = os.path.join(source_root, new_path_rel)
                print(f"Moving source files: {old_dir} -> {new_dir}")
                
                # To prevent "shutil.Error: Cannot move a directory into itself",
                # we use a temporary directory for the move.
                temp_dir = old_dir + '__temp__'
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                
                shutil.move(old_dir, temp_dir)
                
                os.makedirs(os.path.dirname(new_dir), exist_ok=True)
                
                shutil.move(temp_dir, new_dir)

                # Cleanup old parent directories
                parts = old_path_rel.split(os.sep)
                for i in range(len(parts), 0, -1):
                    parent_to_check = os.path.join(source_root, *parts[:i])
                    if os.path.exists(parent_to_check) and not os.listdir(parent_to_check):
                        os.rmdir(parent_to_check)
                        print(f"Removed empty directory: {parent_to_check}")

    # Second, replace all strings
    for old_package in old_packages:
        print(f"Processing string replacements for old package: {old_package}")
        for root, dirs, files in os.walk('.'):
            if '.git' in root:
                continue
            for file in files:
                if file.endswith(extensions_to_process):
                    file_path = os.path.join(root, file)
                    if replace_in_file(file_path, old_package, new_package):
                        print(f"Updated: {file_path}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python rename_package.py <old_packages_comma_separated> <new_package>")
        sys.exit(1)
    
    old_pkgs = sys.argv[1].split(',')
    new_pkg = sys.argv[2]
    rename_package(old_pkgs, new_pkg)
