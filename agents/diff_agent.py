import difflib

def diff_agent(state):
    files = state["files"]
    fixes = state["fixes"]

    diffs = []

    for fix in fixes:
        old = files.get(fix["path"], "")
        new = fix["code"]

        diff = "\n".join(difflib.unified_diff(
            old.splitlines(),
            new.splitlines()
        ))

        diffs.append({
            "path": fix["path"],
            "diff": diff
        })

    state["diffs"] = diffs
    return state