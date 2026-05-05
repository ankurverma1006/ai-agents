from langchain_groq import ChatGroq
from utils.cleaner import clean_code
import json

from config import GROQ_API_KEY

llm = ChatGroq(
    model="qwen/qwen3-32b",
    api_key=GROQ_API_KEY,
    temperature=0)

def fixer(state):
    files = state["files"]
    analysis = state["analysis"]
    
    if not analysis.get("bugs"):
        print("✓ No bugs found, skipping fixer")
        state["fixes"] = []
        return state

    # Organize bugs by file
    bugs_by_file = {}
    for bug in analysis["bugs"]:
        file_path = bug["file"].replace("../node-app\\", "").replace("../node-app/", "")
        if file_path not in bugs_by_file:
            bugs_by_file[file_path] = []
        bugs_by_file[file_path].append(bug)

    print(f"\n📋 Bugs by file: {list(bugs_by_file.keys())}")
    print(f"📋 Available files: {list(files.keys())}")

    fixes = []
    
    # For each file with bugs, ask LLM to fix it
    for file_path, file_bugs in bugs_by_file.items():
        # Find matching file (handle path variations)
        original_code = None
        matched_path = None
        
        for available_path, code in files.items():
            if file_path in available_path or available_path in file_path:
                original_code = code
                matched_path = available_path
                break
        
        if not original_code:
            print(f"⚠ Could not find file: {file_path}")
            continue

        print(f"\n🔧 Fixing {matched_path} ({len(file_bugs)} bugs)...")
        
        # Create a specific prompt for this file
        bugs_description = "\n".join([
            f"Line {b['line']}: {b['issue']} → {b['fix']}"
            for b in file_bugs
        ])
        
        res = llm.invoke(f"""
You are a Node.js code fixer. Fix the bugs in this file.

BUGS TO FIX:
{bugs_description}

ORIGINAL CODE:
{original_code}

Return ONLY the complete fixed code. No JSON, no markdown, no explanations. Just the fixed JavaScript code.
""")

        fixed_code = res.content.strip()
        
        # Remove code block markers if present
        if "```" in fixed_code:
            fixed_code = fixed_code.split("```")[1]
            if "javascript" in fixed_code or "js" in fixed_code:
                fixed_code = fixed_code.split("\n", 1)[1]
            if fixed_code.endswith("```"):
                fixed_code = fixed_code[:-3]
            fixed_code = fixed_code.strip()
        
        fixes.append({
            "path": matched_path.replace("\\", "/").replace("../node-app/", "").replace("../node-app\\", ""),
            "code": fixed_code
        })
        
        print(f"✓ Fixed: {matched_path}")
        print(f"  Preview: {fixed_code[:100]}...")

    state["fixes"] = fixes
    print(f"\n✓ Total fixes: {len(fixes)}\n")
    return state