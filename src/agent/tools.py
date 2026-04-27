from __future__ import annotations

import os
from pathlib import Path

import git

from src.config import PRODUCTS, REPOS_DIR, SSH_KEY_PATH


def get_product_list() -> str:
    if not PRODUCTS:
        return "No products configured."

    lines: list[str] = []
    for product in PRODUCTS:
        lines.append(f"- {product['name']}: {product.get('description', 'No description')}")
    return "\n".join(lines)


def _find_product(product_name: str) -> dict | None:
    return next((p for p in PRODUCTS if p["name"].lower() == product_name.lower()), None)


def clone_or_pull_repo(product_name: str, repo_role: str) -> str:
    product = _find_product(product_name)
    if not product:
        return f"Error: Product '{product_name}' not found."

    repo_cfg = next((r for r in product.get("repos", []) if r.get("role") == repo_role), None)
    if not repo_cfg:
        return f"Error: Repo role '{repo_role}' not configured for product '{product_name}'."

    local_path = Path(REPOS_DIR) / product_name / repo_role
    local_path.mkdir(parents=True, exist_ok=True)

    ssh_command = f"ssh -i {SSH_KEY_PATH} -o StrictHostKeyChecking=no"

    try:
        if (local_path / ".git").exists():
            repo = git.Repo(str(local_path))
            with repo.git.custom_environment(GIT_SSH_COMMAND=ssh_command):
                repo.remotes.origin.pull()
            return f"Pulled latest code to: {local_path}"

        git.Repo.clone_from(
            repo_cfg["url"],
            str(local_path),
            branch=repo_cfg.get("branch", "main"),
            env={"GIT_SSH_COMMAND": ssh_command},
        )
        return f"Cloned repo to: {local_path}"
    except Exception as e:  # noqa: BLE001
        return f"Git error: {e}"


def list_files(repo_path: str, max_depth: int = 3, max_lines: int = 250) -> str:
    if not repo_path.startswith(REPOS_DIR):
        return "Error: Access denied."

    if not os.path.isdir(repo_path):
        return f"Error: Path does not exist: {repo_path}"

    skip_dirs = {".git", "node_modules", "__pycache__", ".next", "dist", "build", "venv", ".venv"}
    output: list[str] = []

    for root, dirs, files in os.walk(repo_path):
        dirs[:] = [d for d in dirs if d not in skip_dirs]

        depth = root.replace(repo_path, "").count(os.sep)
        if depth > max_depth:
            continue

        indent = "  " * depth
        output.append(f"{indent}{os.path.basename(root) or Path(repo_path).name}/")

        for file_name in files:
            output.append(f"{indent}  {file_name}")
            if len(output) >= max_lines:
                return "\n".join(output) + "\n... (truncated)"

    return "\n".join(output)


def read_file(file_path: str, max_chars: int = 16000) -> str:
    if not file_path.startswith(REPOS_DIR):
        return "Error: Access denied. Can only read files inside repos directory."

    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return f"Error: File not found: {file_path}"

    try:
        content = path.read_text(encoding="utf-8", errors="ignore")
        if not content:
            return "(empty file)"
        if len(content) > max_chars:
            return content[:max_chars] + "\n\n... (truncated)"
        return content
    except Exception as e:  # noqa: BLE001
        return f"Error reading file: {e}"
