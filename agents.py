from langchain_groq import ChatGroq
from typing import TypedDict
import re

class State(TypedDict, total=False):
    code: str
    analysis: str
    fixed_code: str

llm = ChatGroq(
    model="qwen/qwen3-32b",
    api_key="GROQ_API_KEY"
)


def clean_code(text: str):
    # remove <think>...</think>
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)

    # remove ```javascript or ```
    text = re.sub(r"```[a-zA-Z]*", "", text)
    text = text.replace("```", "")

    return text.strip()

def analyzer(state: State):
    print("STATE IN ANALYZER:", state)

    code = state["code"]

    res = llm.invoke(f"""
    Find bug in this Node.js code:

    {code}
    """)

    return {
        "code": code,
        "analysis": res.content
    }

def fixer(state: State):
    code = state["code"]
    analysis = state["analysis"]

    res = llm.invoke(f"""
    Fix this Node.js code.

    STRICT RULES:
    - Return ONLY pure JavaScript code
    - No explanation
    - No markdown
    - No <think> tags

    CODE:
    {code}

    ISSUE:
    {analysis}
    """)

    raw_output = res.content if hasattr(res, "content") else str(res)

    cleaned = clean_code(raw_output)

    return {
        "code": code,
        "analysis": analysis,
        "fixed_code": cleaned
    }