# from langgraph.graph import StateGraph
# from agents import analyzer, fixer

# from typing import TypedDict

# class State(TypedDict, total=False):
#     code: str
#     analysis: str
#     fixed_code: str

# graph = StateGraph(State)

# graph.add_node("analyzer", analyzer)
# graph.add_node("fixer", fixer)

# graph.set_entry_point("analyzer")
# graph.add_edge("analyzer", "fixer")

# app = graph.compile()

# app = graph.compile()

from typing import TypedDict
from langgraph.graph import StateGraph

from agents.analyzer import analyzer
from agents.fixer import fixer
from agents.diff_agent import diff_agent

class State(TypedDict, total=False):
    files: dict
    analysis: dict
    fixes: list
    diffs: list

graph = StateGraph(State)

graph.add_node("analyzer", analyzer)
graph.add_node("fixer", fixer)
graph.add_node("diff", diff_agent)

graph.set_entry_point("analyzer")

graph.add_edge("analyzer", "fixer")
graph.add_edge("fixer", "diff")

app = graph.compile()