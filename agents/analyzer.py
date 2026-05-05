from langchain_groq import ChatGroq

from config import GROQ_API_KEY

llm = ChatGroq(
    model="qwen/qwen3-32b",
    api_key=GROQ_API_KEY,
    temperature=0)

def analyzer(state):
    files = state["files"]

    # Limit total code to 10000 chars to avoid token limit
    combined = ""
    total_chars = 0
    max_chars = 10000
    
    for path, code in files.items():
        file_content = f"FILE: {path}\n{code}\n\n"
        if total_chars + len(file_content) <= max_chars:
            combined += file_content
            total_chars += len(file_content)
        else:
            # Only include partial file if needed
            remaining = max_chars - total_chars
            if remaining > 100:
                combined += f"FILE: {path}\n{code[:remaining]}...[truncated]\n\n"
            break

    res = llm.invoke(f"""
    Analyze this Node.js code for bugs. Look for:
    - Syntax errors (missing quotes, semicolons, brackets)
    - Missing variable declarations
    - Type errors
    - Logic errors
    - Undefined variables
    - Missing commas in objects/arrays

    IMPORTANT: Return ONLY valid JSON, nothing else. No markdown, no explanation.

    Return this exact JSON structure:
    {{
      "bugs": [
        {{
          "file": "filename.js",
          "line": 10,
          "issue": "bug description",
          "fix": "how to fix it"
        }}
      ]
    }}

    If no bugs found, return: {{"bugs": []}}

    CODE:
    {combined}
    """)

    from utils.cleaner import clean_code
    import json

    cleaned = clean_code(res.content)
    print(f"\n{'='*60}")
    print(f"ANALYZER LLM RAW RESPONSE ({len(res.content)} chars):")
    print(f"{'='*60}")
    print(res.content[:1000])  # First 1000 chars
    if len(res.content) > 1000:
        print("... [truncated] ...")
    print(f"{'='*60}")
    print(f"ANALYZER CLEANED RESPONSE ({len(cleaned)} chars):")
    print(f"{'='*60}")
    print(cleaned[:500])
    print(f"{'='*60}\n")
    
    try:
        state["analysis"] = json.loads(cleaned)
    except json.JSONDecodeError as e:
        print(f"❌ ANALYZER JSON DECODE ERROR: {e}")
        print(f"❌ Content length: {len(cleaned)}")
        # Return empty bugs if parsing fails
        state["analysis"] = {"bugs": []}
    
    return state