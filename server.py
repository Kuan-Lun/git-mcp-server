# server.py
from __future__ import annotations

import subprocess
from pathlib import Path

from mcp.server.fastmcp import FastMCP

# 建一個 MCP server，名字會顯示在 MCP client 裡
mcp = FastMCP("git-mcp-server")


def run_git(repo_path: str, *args: str) -> str:
    """
    在指定 repo_path 下執行 git 指令，回傳 stdout / stderr。
    """
    repo = Path(repo_path).expanduser().resolve()
    if not (repo / ".git").exists():
        return f"[git-mcp] ERROR: {repo} 不是一個 Git repository（找不到 .git）"

    try:
        result = subprocess.run(
            ["git", *args],
            cwd=str(repo),
            capture_output=True,
            text=True,
            check=False,  # 我們自己處理 exit code
        )
    except FileNotFoundError:
        return "[git-mcp] ERROR: 找不到 git 指令，請確認已安裝 Git 並在 PATH 中。"

    out = result.stdout.strip()
    err = result.stderr.strip()
    code = result.returncode

    text_parts = [f"$ git {' '.join(args)} (cwd={repo})", ""]
    if out:
        text_parts.append("STDOUT:")
        text_parts.append(out)
        text_parts.append("")

    if err:
        text_parts.append("STDERR:")
        text_parts.append(err)
        text_parts.append("")

    text_parts.append(f"exit code: {code}")
    return "\n".join(text_parts)


@mcp.tool()
def git_status(repo_path: str = ".") -> str:
    """
    顯示 git status（簡要模式）。
    """
    return run_git(repo_path, "status", "-sb")


@mcp.tool()
def git_log(repo_path: str = ".", n: int = 5) -> str:
    """
    顯示最近 n 筆 commit。
    """
    # --oneline 方便 AI 閱讀
    return run_git(repo_path, "log", f"-{n}", "--oneline", "--decorate")


@mcp.tool()
def git_diff(repo_path: str = ".", staged: bool = False) -> str:
    """
    顯示目前的 diff。
    staged=True 則顯示已 add 的區塊（--cached）。
    """
    if staged:
        return run_git(repo_path, "diff", "--cached")
    else:
        return run_git(repo_path, "diff")


@mcp.tool()
def git_commit(repo_path: str, message: str) -> str:
    """
    進行一次 commit（假設要 commit 的檔案已經 git add 過）。

    ⚠ 安全起見：這裡不幫你自動 add 檔案。
    """
    msg = message.strip()
    if not msg:
        return "[git-mcp] ERROR: commit message 不能是空字串。"

    return run_git(repo_path, "commit", "-m", msg)


if __name__ == "__main__":
    # 直接跑：python server.py
    # 或使用：mcp run server.py
    mcp.run()
