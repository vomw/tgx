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

def fix_buildSrc_paths(new_package):
    print("Fixing hardcoded paths in buildSrc...")
    new_path_part = new_package.replace('.', '/')
    
    tasks_to_fix = [
        "buildSrc/src/main/kotlin/tgx/gradle/task/CheckEmojiKeyboardTask.kt",
        "buildSrc/src/main/kotlin/tgx/gradle/task/GenerateResourcesAndThemesTask.kt"
    ]
    
    for task_file in tasks_to_fix:
        if os.path.exists(task_file):
            print(f"Patching {task_file}")
            with open(task_file, 'r', encoding='utf-8', errors='ignore') as f:
                content = f.read()
            
            # This is fragile, but necessary given the hardcoded paths
            content = content.replace("app/src/main/java/io/github/vomw/im/", f"app/src/main/java/{new_path_part}/")
            content = content.replace("app/src/main/java/org/thunderdog/challegram/", f"app/src/main/java/{new_path_part}/")

            with open(task_file, 'w', encoding='utf-8') as f:
                f.write(content)

def rename_package(old_packages, new_package):
    print(f"Renaming packages {old_packages} to {new_package}...")
    
    # First, fix hardcoded paths in buildSrc tasks
    fix_buildSrc_paths(new_package)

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

    new_pkg = sys.argv[2]
    rename_package(list(old_pkgs), new_pkg)
