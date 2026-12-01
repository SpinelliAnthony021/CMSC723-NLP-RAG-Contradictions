"""Small helpers to pin and fetch files from Hugging Face datasets and GitHub repos."""
from __future__ import annotations

from pathlib import Path

import requests

from src.sources._download import UA, fetch, record, rel


def hf_revision(repo: str) -> str:
    r = requests.get(f"https://huggingface.co/api/datasets/{repo}", headers=UA, timeout=60)
    r.raise_for_status()
    return r.json()["sha"]


def hf_files(repo: str, revision: str) -> list[str]:
    r = requests.get(
        f"https://huggingface.co/api/datasets/{repo}/tree/{revision}", headers=UA, timeout=60,
        params={"recursive": "true"},
    )
    r.raise_for_status()
    return [f["path"] for f in r.json() if f.get("type") == "file"]


def hf_fetch(source: str, repo: str, revision: str, file: str, dest: Path, license: str) -> Path:
    url = f"https://huggingface.co/datasets/{repo}/resolve/{revision}/{file}"
    fetch(url, dest)
    record(source, rel(dest), url, revision=revision, license=license)
    return dest


def gh_revision(repo: str) -> str:
    r = requests.get(f"https://api.github.com/repos/{repo}", headers=UA, timeout=60)
    r.raise_for_status()
    branch = r.json()["default_branch"]
    r = requests.get(f"https://api.github.com/repos/{repo}/commits/{branch}", headers=UA, timeout=60)
    r.raise_for_status()
    return r.json()["sha"]


def gh_fetch(source: str, repo: str, revision: str, file: str, dest: Path, license: str) -> Path:
    url = f"https://raw.githubusercontent.com/{repo}/{revision}/{file}"
    fetch(url, dest)
    record(source, rel(dest), url, revision=revision, license=license)
    return dest
