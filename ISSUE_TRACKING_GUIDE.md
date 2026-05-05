# JSON Issue Tracking System - Implementation Guide

## 📋 Overview
You now have a JSON-based issue tracking system that replaces Jira. Issues are stored in `issues.json` and managed through Python tools.

## 📁 Files Created/Modified

### 1. **issues.json** (Project Root)
- Stores all issues in structured JSON format
- Fields: `id`, `title`, `description`, `file`, `status`, `severity`, `created_at`, `fixed_at`, `fix`
- Tracks metadata: total issues, open issues, resolved issues

### 2. **tools/issues_tool.py** (New)
Core functions:
- `load_issues()` - Read issues from JSON
- `save_issues()` - Save issues to JSON
- `get_open_issues()` - Get all open issues
- `update_issue()` - Update issue with fix and mark as resolved
- `add_issue()` - Add new issue
- `get_issue_summary()` - Get formatted summary

### 3. **app.py** (Updated)
New endpoints:

#### GET `/issues`
```bash
curl http://localhost:8000/issues
```
Returns: All issues with metadata

#### POST `/fix-issues`
```bash
curl -X POST http://localhost:8000/fix-issues
```
Workflow:
1. Reads open issues from issues.json
2. Analyzes relevant code files
3. Generates fixes via AI agent
4. Updates issues.json with fixes
5. Creates GitHub PR with fixes

#### POST `/add-issue`
```bash
curl -X POST "http://localhost:8000/add-issue?title=Bug&description=Desc&file=app.js&severity=high"
```
Adds new issue to issues.json

#### POST `/fix-all` (Original)
Still available for analyzing all files without specific issues

## 🔄 Workflow

### Option 1: Manual Issues
```
1. Edit issues.json manually
2. POST /fix-issues
3. System reads, analyzes, fixes, updates
```

### Option 2: API-based Issues
```
1. POST /add-issue (add new)
2. GET /issues (view all)
3. POST /fix-issues (process)
```

### Option 3: Hybrid
```
1. Manually add issues to issues.json OR use /add-issue
2. POST /fix-issues to auto-fix them
3. Track results in issues.json
```

## 📊 Issue JSON Structure

```json
{
  "id": "ISSUE-001",
  "title": "Fix null reference error",
  "description": "Null reference exception when accessing undefined property",
  "file": "app.js",
  "status": "open",          // or "resolved"
  "severity": "high",        // high/medium/low
  "created_at": "2026-04-29T00:00:00Z",
  "fixed_at": null,          // updated after fix
  "fix": null                // populated with fixed code
}
```

## 💡 Example Workflow

1. **Add an issue:**
   ```bash
   curl -X POST "http://localhost:8000/add-issue?title=Remove console.log&description=Clean up debug logs&file=middleware.js&severity=low"
   ```

2. **View issues:**
   ```bash
   curl http://localhost:8000/issues
   ```

3. **Fix all open issues:**
   ```bash
   curl -X POST http://localhost:8000/fix-issues
   ```

4. **Check results in issues.json** - Shows which issues were fixed and PR URL

## 🔗 Integration with GitHub

- Fixed issues are included in a single GitHub PR
- PR title: "🤖 AI Multi Bug Fix"
- PR body: Auto generated fixes
- All fixes from issues.json are committed in one branch

## 📝 Next Steps

1. Add issues via API or JSON file
2. Run `/fix-issues` endpoint
3. Review fixes and PR
4. Merge PR
5. issues.json will show resolved status

