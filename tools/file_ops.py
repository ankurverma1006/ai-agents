import os

# Support both relative and absolute paths
BASE_PATH = r"C:\Users\node-app"

def read_all_js():
    """Read all JS files from node-app project"""
    files = {}
    
    if not os.path.exists(BASE_PATH):
        print(f"⚠️ Path not found: {BASE_PATH}")
        return files
    
    for root, dirs, filenames in os.walk(BASE_PATH):
        # Skip node_modules and git directories
        dirs[:] = [d for d in dirs if d not in ["node_modules", ".git", ".next", "dist"]]
        
        for f in filenames:
            if f.endswith(".js") and not f.endswith(".bak"):
                path = os.path.join(root, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        rel_path = os.path.relpath(path, BASE_PATH)
                        files[rel_path] = file.read()
                        print(f"✓ Read: {rel_path}")
                except Exception as e:
                    print(f"❌ Error reading {path}: {e}")
    
    return files


def write_files(fixes):
    """Write fixed code back to node-app project"""
    for fix in fixes:
        path = os.path.join(BASE_PATH, fix["path"].replace("\\", "/"))
        
        # Create backup
        if os.path.exists(path):
            try:
                os.rename(path, path + ".bak")
                print(f"✓ Backup created: {path}.bak")
            except Exception as e:
                print(f"⚠️ Could not create backup: {e}")
        
        # Write fixed code
        try:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            with open(path, "w", encoding="utf-8") as f:
                f.write(fix["code"])
            print(f"✓ Updated: {path}")
        except Exception as e:
            print(f"❌ Error writing {path}: {e}")


def get_js_files_in_project(project_path):
    """Get all JS files from any project path"""
    files = {}
    
    if not os.path.exists(project_path):
        print(f"⚠️ Path not found: {project_path}")
        return files
    
    for root, dirs, filenames in os.walk(project_path):
        dirs[:] = [d for d in dirs if d not in ["node_modules", ".git", ".next", "dist"]]
        
        for f in filenames:
            if f.endswith(".js") and not f.endswith(".bak"):
                path = os.path.join(root, f)
                try:
                    with open(path, "r", encoding="utf-8") as file:
                        rel_path = os.path.relpath(path, project_path)
                        files[rel_path] = file.read()
                except Exception as e:
                    print(f"❌ Error reading {path}: {e}")
    
    return files