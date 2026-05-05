import json
import os
from datetime import datetime
from typing import List, Dict, Any

ISSUES_FILE = "issues.json"

def load_issues() -> Dict[str, Any]:
    """Load issues from JSON file"""
    if not os.path.exists(ISSUES_FILE):
        print(f"⚠️ {ISSUES_FILE} not found. Creating new file...")
        return {"issues": [], "metadata": {"total_issues": 0, "open_issues": 0, "resolved_issues": 0}}
    
    try:
        with open(ISSUES_FILE, "r") as f:
            data = json.load(f)
            print(f"✓ Loaded {len(data.get('issues', []))} issues from {ISSUES_FILE}")
            return data
    except Exception as e:
        print(f"❌ Error loading issues: {e}")
        return {"issues": [], "metadata": {"total_issues": 0, "open_issues": 0, "resolved_issues": 0}}

def save_issues(data: Dict[str, Any]) -> bool:
    """Save issues to JSON file"""
    try:
        # Update metadata
        issues = data.get("issues", [])
        data["metadata"]["total_issues"] = len(issues)
        data["metadata"]["open_issues"] = len([i for i in issues if i["status"] == "open"])
        data["metadata"]["resolved_issues"] = len([i for i in issues if i["status"] == "resolved"])
        data["metadata"]["last_updated"] = datetime.now().isoformat() + "Z"
        
        with open(ISSUES_FILE, "w") as f:
            json.dump(data, f, indent=2)
        print(f"✓ Saved issues to {ISSUES_FILE}")
        return True
    except Exception as e:
        print(f"❌ Error saving issues: {e}")
        return False

def get_open_issues() -> List[Dict[str, Any]]:
    """Get all open issues"""
    data = load_issues()
    open_issues = [i for i in data.get("issues", []) if i["status"] == "open"]
    print(f"📋 Found {len(open_issues)} open issues")
    return open_issues

def update_issue(issue_id: str, fix: str, status: str = "resolved") -> bool:
    """Update an issue with a fix"""
    data = load_issues()
    
    for issue in data.get("issues", []):
        if issue["id"] == issue_id:
            issue["fix"] = fix
            issue["status"] = status
            issue["fixed_at"] = datetime.now().isoformat() + "Z"
            print(f"✓ Updated issue {issue_id} with status: {status}")
            return save_issues(data)
    
    print(f"❌ Issue {issue_id} not found")
    return False

def add_issue(title: str, description: str, file: str, severity: str = "medium") -> bool:
    """Add a new issue"""
    data = load_issues()
    
    # Generate ID
    issue_id = f"ISSUE-{len(data.get('issues', [])) + 1:03d}"
    
    new_issue = {
        "id": issue_id,
        "title": title,
        "description": description,
        "file": file,
        "status": "open",
        "severity": severity,
        "created_at": datetime.now().isoformat() + "Z",
        "fixed_at": None,
        "fix": None
    }
    
    data.get("issues", []).append(new_issue)
    print(f"✓ Added new issue: {issue_id}")
    return save_issues(data)

def get_issue_summary() -> str:
    """Get a summary of all issues"""
    data = load_issues()
    issues = data.get("issues", [])
    metadata = data.get("metadata", {})
    
    summary = f"""
📊 ISSUE SUMMARY
================
Total Issues: {metadata.get('total_issues', 0)}
Open Issues: {metadata.get('open_issues', 0)}
Resolved Issues: {metadata.get('resolved_issues', 0)}

OPEN ISSUES:
"""
    for issue in issues:
        if issue["status"] == "open":
            summary += f"\n  [{issue['id']}] {issue['title']} (Severity: {issue['severity']}) - File: {issue['file']}"
    
    return summary
