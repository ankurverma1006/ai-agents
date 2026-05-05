# from fastapi import FastAPI
# from graph import app as agent_app
# from file_ops import read_file, write_file

# api = FastAPI()

# @api.post("/fix")
# def fix(data: dict):
#     try:
#         print("STEP 1: API CALLED")

#         file_path = data.get("file")
#         print("STEP 2: FILE PATH =", file_path)

#         code = read_file(file_path)
#         print("STEP 3: FILE READ SUCCESS")
#         print("INPUT TO AGENT:", {
#             "code": code
#         })
#         result = agent_app.invoke({
#             "code": code,
#             "input": data.get("query", "")
#         })

#         print("STEP 4: AGENT RESULT =", result)

#         fixed_code = result.get("fixed_code")

#         if not fixed_code:
#             print("❌ NO fixed_code RETURNED")
#             return {"error": "No fixed_code"}

#         write_file(file_path, fixed_code)
#         print("STEP 5: FILE WRITTEN")

#         return {"status": "fixed"}

#     except Exception as e:
#         print("ERROR:", str(e))
#         return {"error": str(e)}


from fastapi import FastAPI
from graph import app as agent_app
from tools.file_ops import read_all_js, write_files
from tools.github_tool import create_pr
from tools.issues_tool import load_issues, get_open_issues, update_issue, add_issue, get_issue_summary

api = FastAPI()

@api.get("/issues")
def get_issues():
    """Get all issues summary"""
    summary = get_issue_summary()
    data = load_issues()
    return {
        "summary": summary,
        "issues": data.get("issues", []),
        "metadata": data.get("metadata", {})
    }

@api.post("/fix-issues")
def fix_issues():
    """Read issues from JSON, analyze, fix, and update file"""
    print("\n" + "="*60)
    print("🚀 STARTING ISSUE-BASED FIX WORKFLOW")
    print("="*60 + "\n")
    
    # Get open issues
    open_issues = get_open_issues()
    
    if not open_issues:
        return {
            "status": "no_issues",
            "message": "No open issues found",
            "fixes_count": 0
        }
    
    print(f"\n📋 Processing {len(open_issues)} open issues...\n")
    
    # Read all JS files
    files = read_all_js()
    
    all_fixes = []
    
    # Process each issue
    for issue in open_issues:
        print(f"\n📌 Processing: [{issue['id']}] {issue['title']}")
        print(f"   File: {issue['file']}")
        print(f"   Description: {issue['description']}")
        
        # Filter files related to this issue
        relevant_files = {k: v for k, v in files.items() if issue['file'] in k}
        
        if not relevant_files:
            print(f"   ⚠️ No matching files found for {issue['file']}")
            continue
        
        # Invoke agent with issue context
        result = agent_app.invoke({
            "files": relevant_files,
            "issue": issue['description'],
            "issue_id": issue['id']
        })
        
        # Extract fixes
        fixes = result.get("fixes", [])
        
        if fixes:
            print(f"   ✅ Generated {len(fixes)} fix(es)")
            all_fixes.extend(fixes)
            
            # Update issue with fix
            fix_code = fixes[0].get("code", "") if fixes else ""
            update_issue(issue['id'], fix_code, "resolved")
        else:
            print(f"   ❌ No fixes generated for this issue")
    
    # Write all fixes
    if all_fixes:
        write_files(all_fixes)
        print(f"\n✓ Wrote {len(all_fixes)} fixes to files")
    
    # Create PR if there are fixes
    pr_url = None
    if all_fixes:
        print("\n🚀 Creating PR with fixes...")
        pr_url = create_pr(all_fixes)
        if pr_url:
            print(f"✅ PR Created: {pr_url}")
        else:
            print("❌ Could not create PR")
    
    return {
        "status": "completed",
        "issues_processed": len(open_issues),
        "fixes_count": len(all_fixes),
        "pr": pr_url
    }

@api.post("/add-issue")
def add_new_issue(title: str, description: str, file: str, severity: str = "medium"):
    """Add a new issue to the JSON file"""
    success = add_issue(title, description, file, severity)
    return {
        "status": "added" if success else "failed",
        "issue": {"title": title, "file": file, "severity": severity}
    }

@api.get("/node-app/status")
def get_node_app_status():
    """Get status of node-app project - files and issues"""
    files = read_all_js()
    data = load_issues()
    
    return {
        "project": "node-app",
        "path": r"C:\Users\node-app",
        "files_found": len(files),
        "files": list(files.keys()),
        "issues": data.get("issues", []),
        "metadata": data.get("metadata", {})
    }

@api.post("/fix-all")
def fix_all():

    files = read_all_js()
    print(f"\n{'='*60}")
    print(f"FILES FOUND: {len(files)}")
    print(f"FILE PATHS: {list(files.keys())}")
    if files:
        print(f"First file preview: {list(files.keys())[0]}")
        first_content = list(files.values())[0]
        print(f"Content (first 200 chars): {first_content[:200]}...")
    print(f"{'='*60}\n")

    result = agent_app.invoke({
        "files": files
    })

    print(f"\n{'='*60}")
    print(f"ANALYSIS RESULT: {result.get('analysis')}")
    print(f"FIXES RESULT: {result.get('fixes')}")
    print(f"DIFFS: {result['diffs']}")
    print(f"{'='*60}\n")

    write_files(result["fixes"])

    pr_url = None
    if result["fixes"]:
        print("\n🚀 Creating PR with fixes...")
        pr_url = create_pr(result["fixes"])
        if pr_url:
            print(f"✅ PR Created: {pr_url}")
        else:
            print("❌ Could not create PR")
    else:
        print("⚠ No fixes to create PR for")

    return {
        "status": "done",
        "fixes_count": len(result.get("fixes", [])),
        "pr": pr_url
    }