import os
from github import Github, GithubException
from datetime import datetime

g = Github(GITHUB_TOKEN)

def create_pr(fixes):
    github_repo = "ankurverma1006/node-app"
    if not github_repo:
        raise ValueError("GITHUB_REPO environment variable not set")
    if not fixes:
        raise ValueError("No fixes provided to create PR")
    
    try:
        repo = g.get_repo(github_repo)
        print(f"✓ Connected to repo: {github_repo}")
    except GithubException as e:
        raise ValueError(f"Failed to access repo: {e}")

    branch = f"ai-fix-{datetime.now().strftime('%H%M%S')}"
    
    try:
        base = repo.get_branch("main")
        print(f"✓ Found main branch")
    except GithubException as e:
        raise ValueError(f"Failed to get main branch: {e}")

    try:
        repo.create_git_ref(
            ref=f"refs/heads/{branch}",
            sha=base.commit.sha
        )
        print(f"✓ Created branch: {branch}")
    except GithubException as e:
        if "already exists" in str(e):
            print(f"⚠ Branch {branch} already exists")
        else:
            raise ValueError(f"Token lacks 'repo' scope. Please regenerate with repo permissions. Error: {e}")

    for fix in fixes:
        try:
            # Clean path
            file_path = fix["path"].replace("\\", "/").strip()
            print(f"📝 Updating {file_path}...")
            
            contents = repo.get_contents(file_path, ref="main")
            print(f"  ✓ Found file on GitHub")

            repo.update_file(
                path=file_path,
                message="🤖 AI Bug Fix",
                content=fix["code"],
                sha=contents.sha,
                branch=branch
            )
            print(f"  ✓ Committed fix to {branch}")
        except GithubException as e:
            if "404" in str(e):
                print(f"  ❌ File not found on GitHub: {file_path}")
                print(f"  💡 Available files in main: Check your repo structure")
            else:
                print(f"  ❌ Error updating {file_path}: {e}")
            continue

    try:
        # Check if branch has commits
        try:
            comparison = repo.compare("main", branch)
            commit_count = comparison.total_commits
            print(f"📊 Commits on {branch}: {commit_count}")
            
            if commit_count == 0:
                print("⚠ No commits made to branch - no PR created")
                return None
        except:
            print("⚠ Could not verify commits")
        
        pr = repo.create_pull(
            title="🤖 AI Multi Bug Fix",
            body="Auto generated fixes",
            head=branch,
            base="main"
        )
        pr_url = pr.html_url
        print(f"✓ Created PR: {pr_url}")
        return pr_url
    except GithubException as e:
        print(f"❌ Failed to create PR: {e}")
        return None