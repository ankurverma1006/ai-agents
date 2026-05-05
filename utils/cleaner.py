import re
import json

def clean_code(text):
    # Remove <think> tags
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL)
    
    # Remove code block markers (```language and ```)
    text = re.sub(r"```[a-zA-Z]*\n?", "", text)
    text = text.replace("```", "")
    
    # Extract JSON if present
    json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', text, re.DOTALL)
    if json_match:
        text = json_match.group(0)
    
    text = text.strip()
    
    # Try to fix common JSON issues
    # Remove trailing commas before closing brackets
    text = re.sub(r',\s*([}\]])', r'\1', text)
    
    # Replace single quotes with double quotes (but be careful with escaped quotes)
    # Only replace quotes that appear to be JSON delimiters
    text = re.sub(r"'([^']*?)':", r'"\1":', text)
    text = re.sub(r":\s*'([^']*?)'([,\n}])", r': "\1"\2', text)
    
    return text