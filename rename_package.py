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

def fix_buildSrc_files(new_package):
    print("Fixing buildSrc source files...")
    new_path_part = new_package.replace('.', '/')
    
    # We want to replace these strings in all buildSrc source files
    replacements = {
        "app/src/main/java/io/github/vomw/im/": f"app/src/main/java/{new_path_part}/",
        "app/src/main/java/org/thunderdog/challegram/": f"app/src/main/java/{new_path_part}/",
        "package io.github.vomw.im": f"package {new_package}",
        "import io.github.vomw.im": f"import {new_package}",
    }
    
    # Simple strings to replace (risky if too short, but io.github.vomw.im is unique enough)
    string_replacements = [
        ("io.github.vomw.im", new_package),
        ("org.thunderdog.challegram", new_package)
    ]

    for root, dirs, files in os.walk('buildSrc'):
        for file in files:
            if file.endswith('.kt') or file.endswith('.java'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    original_content = content
                    
                    # Apply path replacements first
                    for old, new in replacements.items():
                        content = content.replace(old, new)
                    
                    # Apply general string replacements
                    for old, new in string_replacements:
                        content = content.replace(old, new)
                        
                    if content != original_content:
                        print(f"Patched buildSrc file: {file_path}")
                        with open(file_path, 'w', encoding='utf-8') as f:
                            f.write(content)
                except Exception as e:
                    print(f"Error patching {file_path}: {e}")

def rename_package(old_packages, new_package):
    print(f"Renaming packages {old_packages} to {new_package}...")
    
    # First, fix buildSrc tasks to ensure they point to the new locations and allow the build to proceed
    fix_buildSrc_files(new_package)

    extensions_to_process = ('.java', '.kt', '.xml', '.gradle', '.kts', '.pro', '.json', '.sh', '.c', '.cpp', '.h', '.cmake')
    
    # Move all directories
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
                
                temp_dir = old_dir + '__temp__'
                if os.path.exists(temp_dir):
                    shutil.rmtree(temp_dir)
                
                shutil.move(old_dir, temp_dir)
                
                os.makedirs(os.path.dirname(new_dir), exist_ok=True)
                
                shutil.move(temp_dir, new_dir)

                parts = old_path_rel.split(os.sep)
                for i in range(len(parts), 0, -1):
                    parent_to_check = os.path.join(source_root, *parts[:i])
                    if os.path.exists(parent_to_check) and not os.listdir(parent_to_check):
                        os.rmdir(parent_to_check)
                        print(f"Removed empty directory: {parent_to_check}")

    # Replace all strings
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
    
    old_pkgs_str = sys.argv[1]
    # Ensure both historical packages are always included
    old_pkgs = set(old_pkgs_str.split(','))
    old_pkgs.add("io.github.vomw.im")
    old_pkgs.add("org.thunderdog.challegram")
    old_pkgs.add("io.github.vomw.im.square") # Handle potential previous rename artifacts

    new_pkg = sys.argv[2]
    rename_package(list(old_pkgs), new_pkg)
