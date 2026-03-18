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
    
    # Define all possible old package names (dot and slash notations)
    # The order matters for replacement to avoid partial matches on dot notation affecting slash notation.
    # It's safer to have full dot/slash strings here.
    old_package_variants = [
        "io.github.vomw.im",
        "io/github/vomw/im",
        "org.thunderdog.challegram",
        "org/thunderdog/challegram",
        # Include this for safety, based on previous log analysis, to ensure no lingering partial renames
        "io.github.vomw.im.square", 
        "io/github/vomw/im/square"
    ]
    
    replacements = {}
    for old_variant in old_package_variants:
        # For dot notation, create replacements for package and import statements
        if '.' in old_variant and '/' not in old_variant:
            replacements[f"package {old_variant}"] = f"package {new_package}"
            replacements[f"import {old_variant}"] = f"import {new_package}"
        
        # For both dot and slash, create general string replacements
        replacements[old_variant] = new_package if '.' in old_variant else new_path_part

        # Handle specific hardcoded file paths that use package names
        replacements[f"app/src/main/java/{old_variant.replace('.', '/')}/"] = f"app/src/main/java/{new_path_part}/"
        replacements[f"app/src/main/kotlin/{old_variant.replace('.', '/')}/"] = f"app/src/main/kotlin/{new_path_part}/"


    for root, dirs, files in os.walk('buildSrc'):
        for file in files:
            if file.endswith('.kt') or file.endswith('.java'):
                file_path = os.path.join(root, file)
                try:
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        content = f.read()
                    
                    original_content = content
                    
                    # Apply replacements. Iterate in reverse order of keys to handle longer matches first
                    # e.g., "io.github.vomw.im.square" before "io.github.vomw.im"
                    # However, with distinct string matching, this isn't strictly necessary for the current replacements.
                    # It's more critical for regex-based replacements. For literal string.replace, order doesn't matter much
                    # unless one string is a substring of another and you want specific behavior.
                    # Here, we're replacing full package names, so simple iteration is fine.
                    
                    for old_str, new_str in replacements.items():
                        content = content.replace(old_str, new_str)
                        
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

    extensions_to_process = ('.java', '.kt', '.xml', '.gradle', '.kts', '.pro', '.json', '.sh', '.c', '.cpp', '.h', '.cmake', '.txt')
    
    # Move all directories
    for old_package in old_packages:
        print(f"Processing directory moves for old package: {old_package}")
        old_path_rel = old_package.replace('.', os.sep)
        new_path_rel = new_package.replace('.', os.sep)
        
        source_roots = []
        for root, dirs, files in os.walk('.'):
            if '.git' in root or 'build' in root or 'buildSrc' in root: # Exclude build and buildSrc dirs from main moves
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
        # Also include slash-delimited version for replacement
        old_package_slash = old_package.replace('.', os.sep)

        for root, dirs, files in os.walk('.'):
            if '.git' in root or 'build' in root or 'buildSrc' in root: # Exclude build and buildSrc dirs from main string replacements
                continue
            for file in files:
                if file.endswith(extensions_to_process):
                    file_path = os.path.join(root, file)
                    # Replace both dot and slash versions
                    modified_dot = False
                    modified_slash = False
                    try:
                        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                            content = f.read()
                        
                        original_content = content

                        if old_package in content:
                            content = content.replace(old_package, new_package)
                            modified_dot = True
                        if old_package_slash in content:
                            content = content.replace(old_package_slash, new_package.replace('.', os.sep))
                            modified_slash = True

                        if modified_dot or modified_slash:
                            with open(file_path, 'w', encoding='utf-8') as f:
                                f.write(content)
                            print(f"Updated: {file_path}")
                    except Exception as e:
                        print(f"Error processing {file_path}: {e}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python rename_package.py <old_packages_comma_separated> <new_package>")
        sys.exit(1)
    
    old_pkgs_str = sys.argv[1]
    # Ensure both historical packages are always included
    old_pkgs_set = set(old_pkgs_str.split(','))
    old_pkgs_set.add("io.github.vomw.im")
    old_pkgs_set.add("org.thunderdog.challegram")
    old_pkgs_set.add("io.github.vomw.im.square") # Handle potential previous rename artifacts

    new_pkg = sys.argv[2]
    rename_package(list(old_pkgs_set), new_pkg)