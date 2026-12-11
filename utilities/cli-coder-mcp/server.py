#!/usr/bin/env python3
"""CLI Coder Shell MCP server (read-only MVP).

Typed, guarded access to local repo tooling (git, rtk grep, ast-grep,
difft, scc) for frontier-model delegation. The local Ornith/daemon models
only summarize output and draft commit messages inside the server; all
execution is argv constructed in code from validated parameters — no shell
strings, no free-form command generation. Mutating operations are out of
scope for this MVP (see README trust model).

Env:
  LLAMA_ROUTER_URL     Router base (default http://127.0.0.1:18080)
  LLAMA_DAEMON_MODEL   Summarizer preset alias (default daemon)
  LLAMA_ORNITH_MODEL   Drafting preset alias (default ornith)
  CLI_CODER_TIMEOUT    Per-command timeout seconds (default 30)
  CLI_CODER_MAX_OUTPUT Max chars returned per tool (default 12000)
  CLI_CODER_AUDIT_LOG  Audit jsonl path
                       (default ~/.llama-router/logs/cli-coder-audit.jsonl)
"""

import asyncio
import json
import logging
import os
import re
import shutil
import time
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

import httpx
from fastmcp import FastMCP

logger = logging.getLogger("cli-coder-mcp")

ANSI_RE = re.compile(r"\x1b\[[0-9;]*m")
BRANCH_RE = re.compile(r"^## (\S+)(?:\.\.\.(\S+))?(?: \[(.*)\])?$")
AHEAD_RE = re.compile(r"ahead (\d+)")
BEHIND_RE = re.compile(r"behind (\d+)")


@dataclass(frozen=True)
class Settings:
    router_url: str = "http://127.0.0.1:18080"
    daemon_model: str = "daemon"
    ornith_model: str = "ornith"
    timeout_seconds: float = 30.0
    max_output_chars: int = 12000
    audit_log: Path = Path.home() / ".llama-router" / "logs" / "cli-coder-audit.jsonl"

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            router_url=os.environ.get(
                "LLAMA_ROUTER_URL", "http://127.0.0.1:18080"
            ).rstrip("/"),
            daemon_model=os.environ.get("LLAMA_DAEMON_MODEL", "daemon"),
            ornith_model=os.environ.get("LLAMA_ORNITH_MODEL", "ornith"),
            timeout_seconds=float(os.environ.get("CLI_CODER_TIMEOUT", "30")),
            max_output_chars=int(os.environ.get("CLI_CODER_MAX_OUTPUT", "12000")),
            audit_log=Path(
                os.environ.get(
                    "CLI_CODER_AUDIT_LOG",
                    str(
                        Path.home() / ".llama-router" / "logs" / "cli-coder-audit.jsonl"
                    ),
                )
            ).expanduser(),
        )


settings = Settings.from_env()
mcp = FastMCP("cli-coder")

_BINARIES: dict[str, str | None] = {
    "git": shutil.which("git") or "/usr/bin/git",
    "rtk": shutil.which("rtk"),
    "sg": shutil.which("sg") or shutil.which("ast-grep"),
    "difft": shutil.which("difft"),
    "scc": shutil.which("scc"),
}
_INSTALL_HINTS = {
    "rtk": "brew install rtk-ai/tap/rtk or see https://github.com/rtk-ai/rtk",
    "sg": "brew install ast-grep",
    "difft": "brew install difftastic",
    "scc": "brew install scc",
}


def _bin(name: str) -> str:
    path = _BINARIES.get(name)
    if not path:
        raise RuntimeError(
            f"required binary not found on PATH: {name} "
            f"({_INSTALL_HINTS.get(name, 'see README')})"
        )
    return path


def _resolve_root(workdir: str) -> Path:
    root = Path(workdir).expanduser().resolve()
    if not root.is_dir():
        raise RuntimeError(f"workdir is not a directory: {workdir}")
    return root


def _resolve_inside(root: Path, path: str) -> Path:
    raw = Path(path).expanduser()
    resolved = raw.resolve() if raw.is_absolute() else (root / raw).resolve()
    if resolved != root and root not in resolved.parents:
        raise RuntimeError(f"path escapes workdir: {path}")
    return resolved


def _validate_token(value: str, name: str) -> str:
    if not value or value.startswith("-"):
        raise RuntimeError(f"invalid {name}: {value!r}")
    if any(ord(c) < 32 for c in value):
        raise RuntimeError(f"invalid {name}: control characters not allowed")
    return value


def _truncate(text: str, limit: int | None = None) -> tuple[str, bool]:
    limit = limit or settings.max_output_chars
    if len(text) <= limit:
        return text, False
    return text[:limit] + "\n[truncated]", True


def _audit(
    tool: str, args_summary: str, exit_code: int | None, started: float, out_chars: int
) -> None:
    record = {
        "ts": datetime.now(UTC).isoformat(),
        "tool": tool,
        "args": args_summary[:200],
        "exit_code": exit_code,
        "duration_ms": round((time.monotonic() - started) * 1000),
        "output_chars": out_chars,
    }
    try:
        settings.audit_log.parent.mkdir(parents=True, exist_ok=True)
        with settings.audit_log.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(record) + "\n")
    except OSError as exc:  # best-effort; audit must never break the tool
        logger.debug("audit write failed: %s", exc)


async def _run(
    argv: list[str], cwd: Path, extra_env: dict[str, str] | None = None
) -> tuple[int, str, str]:
    env = {
        k: os.environ[k] for k in ("PATH", "HOME", "LANG", "LC_ALL") if k in os.environ
    }
    if extra_env:
        env.update(extra_env)
    proc = await asyncio.create_subprocess_exec(
        *argv,
        cwd=str(cwd),
        env=env,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    try:
        out, err = await asyncio.wait_for(
            proc.communicate(), timeout=settings.timeout_seconds
        )
    except TimeoutError:
        proc.kill()
        await proc.wait()
        raise RuntimeError(
            f"command timed out after {settings.timeout_seconds}s: {argv[0]}"
        ) from None
    return (
        proc.returncode or 0,
        out.decode(errors="replace"),
        err.decode(errors="replace"),
    )


async def _chat(
    model: str, system: str, user: str, max_tokens: int, temperature: float = 0.2
) -> str:
    """One chat completion against the router; returns message content."""
    payload = {
        "model": model,
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }
    try:
        async with httpx.AsyncClient(
            timeout=httpx.Timeout(settings.timeout_seconds, connect=5.0)
        ) as client:
            resp = await client.post(
                f"{settings.router_url}/v1/chat/completions", json=payload
            )
            resp.raise_for_status()
            data = resp.json()
    except httpx.ConnectError as exc:
        raise RuntimeError(
            f"llama.cpp router unreachable at {settings.router_url} "
            f"(is com.visualval.llama-router running?): {exc}"
        ) from exc
    except httpx.HTTPStatusError as exc:
        raise RuntimeError(
            f"router returned HTTP {exc.response.status_code} for model {model}"
        ) from exc
    return (data["choices"][0]["message"].get("content") or "").strip()


def _rel(root: Path, target: Path) -> str:
    try:
        return target.relative_to(root).as_posix() or "."
    except ValueError:
        return str(target)


@mcp.tool()
async def git_status(workdir: str = ".") -> dict[str, Any]:
    """Repository status: branch, ahead/behind, and changed entries (capped)."""
    started = time.monotonic()
    root = _resolve_root(workdir)
    code, out, err = await _run(
        [_bin("git"), "-C", str(root), "status", "--porcelain=v1", "-b"], root
    )
    if code != 0:
        raise RuntimeError(f"git status failed: {err.strip()[:300]}")
    lines = out.splitlines()
    branch, upstream, ahead, behind = None, None, 0, 0
    entries = []
    for line in lines:
        if line.startswith("## "):
            m = BRANCH_RE.match(line)
            if m:
                branch, upstream = m.group(1), m.group(2)
                tail = m.group(3) or ""
                ahead = (
                    int(AHEAD_RE.search(tail).group(1)) if AHEAD_RE.search(tail) else 0
                )
                behind = (
                    int(BEHIND_RE.search(tail).group(1))
                    if BEHIND_RE.search(tail)
                    else 0
                )
            continue
        if line.strip():
            path = line[3:]
            if " -> " in path:
                path = path.split(" -> ", 1)[-1]
            entries.append({"status": line[:2], "path": path})
    truncated = len(entries) > 200
    result = {
        "workdir": str(root),
        "branch": branch,
        "upstream": upstream,
        "ahead": ahead,
        "behind": behind,
        "clean": not entries,
        "entries": entries[:200],
        "truncated": truncated,
    }
    _audit("git_status", workdir, code, started, len(out))
    return result


@mcp.tool()
async def git_log(workdir: str = ".", n: int = 10, path: str = "") -> dict[str, Any]:
    """Recent commit history as hash/subject pairs."""
    started = time.monotonic()
    root = _resolve_root(workdir)
    n = max(1, min(50, n))
    argv = [
        _bin("git"),
        "-C",
        str(root),
        "log",
        "--format=%H%x1f%h%x1f%s%x1e",
        "-n",
        str(n),
    ]
    if path:
        argv += ["--", _rel(root, _resolve_inside(root, path))]
    code, out, err = await _run(argv, root)
    if code != 0:
        raise RuntimeError(f"git log failed: {err.strip()[:300]}")
    commits = []
    for rec in out.split("\x1e"):
        parts = rec.strip().split("\x1f")
        if len(parts) == 3 and parts[0]:
            commits.append({"hash": parts[1], "subject": parts[2]})
    _audit("git_log", f"n={n} path={path}", code, started, len(out))
    return {"workdir": str(root), "commits": commits}


@mcp.tool()
async def grep_text(
    pattern: str,
    workdir: str = ".",
    path: str = ".",
    max_results: int = 100,
) -> dict[str, Any]:
    """Search text with rtk grep; returns matched lines (capped).

    `pattern` is a grep regex passed as a single argv (never through a
    shell). Exit 1 from grep (no matches) is a normal empty result.
    """
    started = time.monotonic()
    _validate_token(pattern, "pattern")
    root = _resolve_root(workdir)
    target = _resolve_inside(root, path)
    if not target.exists():
        raise RuntimeError(f"path does not exist: {path}")
    max_results = max(1, min(500, max_results))
    argv = [_bin("rtk"), "grep", "-rn", "-e", pattern, str(target)]
    code, out, err = await _run(argv, root)
    if code not in (0, 1) or (code == 1 and out.strip()):
        raise RuntimeError(f"rtk grep failed (exit {code}): {err.strip()[:300]}")
    lines = [ln for ln in out.splitlines() if ln.strip()]
    result = {
        "pattern": pattern,
        "path": _rel(root, target),
        "matches": lines[:max_results],
        "truncated": len(lines) > max_results,
    }
    _audit("grep_text", f"pattern={pattern[:60]} path={path}", code, started, len(out))
    return result


@mcp.tool()
async def ast_search(
    pattern: str,
    workdir: str = ".",
    lang: str = "",
    path: str = ".",
    max_results: int = 50,
) -> dict[str, Any]:
    """Structural search with ast-grep (sg): AST pattern match, not text grep.

    `pattern` is an ast-grep pattern (e.g. ``print($X)``); `lang` (e.g.
    ``python``) is recommended when the target mixes languages.
    """
    started = time.monotonic()
    _validate_token(pattern, "pattern")
    if lang and not re.fullmatch(r"[A-Za-z0-9_+-]+", lang):
        raise RuntimeError(f"invalid lang: {lang!r}")
    root = _resolve_root(workdir)
    target = _resolve_inside(root, path)
    if not target.exists():
        raise RuntimeError(f"path does not exist: {path}")
    sg = _bin("sg")
    base = [sg, "run", "-p", pattern] + (["-l", lang] if lang else [])
    code, out, err = await _run(base + ["--json=compact", str(target)], root)
    matches: list[dict[str, Any]] = []
    if code == 0 and out.strip().startswith("["):
        try:
            for m in json.loads(out):
                rng = (m.get("range") or {}).get("start") or {}
                matches.append(
                    {
                        "file": m.get("file") or m.get("filename") or "",
                        "line": rng.get("line"),
                        "text": (m.get("text") or "").strip()[:200],
                    }
                )
        except (ValueError, AttributeError):
            matches = []
    if not matches:  # text-mode fallback (older ast-grep without --json)
        code2, out2, err2 = await _run(base + [str(target)], root)
        if code2 not in (0, 1):
            raise RuntimeError(
                f"ast-grep failed (exit {code2}): {(err2 or err).strip()[:300]}"
            )
        for ln in out2.splitlines():
            m = re.match(r"^(.*?):(\d+):(\d+):\s?(.*)$", ln)
            if m:
                matches.append(
                    {
                        "file": m.group(1),
                        "line": int(m.group(2)),
                        "text": m.group(4)[:200],
                    }
                )
    max_results = max(1, min(200, max_results))
    result = {
        "pattern": pattern,
        "lang": lang,
        "matches": matches[:max_results],
        "truncated": len(matches) > max_results,
    }
    _audit("ast_search", f"pattern={pattern[:60]} lang={lang}", code, started, len(out))
    return result


@mcp.tool()
async def diff_review(
    workdir: str = ".", rev: str = "HEAD", staged: bool = False
) -> dict[str, Any]:
    """Review the working-tree (or staged) diff, formatted with difftastic.

    Returns the changed file list plus the formatted diff (capped).
    ``rev`` is compared against the worktree/index (default HEAD).
    """
    started = time.monotonic()
    root = _resolve_root(workdir)
    if rev != "HEAD" and not re.fullmatch(r"[A-Za-z0-9._/-]+", rev):
        raise RuntimeError(f"invalid rev: {rev!r}")
    git = _bin("git")
    diff_args = (
        ["diff"] + (["--cached"] if staged else []) + ([] if rev == "HEAD" else [rev])
    )
    code, names_out, err = await _run(
        [git, "-C", str(root)] + diff_args + ["--name-only"], root
    )
    if code != 0:
        raise RuntimeError(f"git diff --name-only failed: {err.strip()[:300]}")
    files = [ln for ln in names_out.splitlines() if ln.strip()]
    difft = _BINARIES.get("difft")
    extra_env = {"GIT_EXTERNAL_DIFF": difft} if difft else None
    code, out, err = await _run([git, "-C", str(root)] + diff_args, root, extra_env)
    if code != 0:
        raise RuntimeError(f"git diff failed: {err.strip()[:300]}")
    text, truncated = _truncate(ANSI_RE.sub("", out))
    result = {
        "files": files,
        "diff": text,
        "truncated": truncated,
        "difft_used": bool(difft),
        "staged": staged,
        "rev": rev,
    }
    _audit("diff_review", f"rev={rev} staged={staged}", code, started, len(out))
    return result


@mcp.tool()
async def code_count(
    workdir: str = ".", path: str = ".", by_file: bool = False
) -> dict[str, Any]:
    """Line/language counts via scc, summarized (totals + top languages)."""
    started = time.monotonic()
    root = _resolve_root(workdir)
    target = _resolve_inside(root, path)
    if not target.exists():
        raise RuntimeError(f"path does not exist: {path}")
    argv = [_bin("scc"), "--format", "json"]
    if by_file:
        argv.append("--by-file")
    argv.append(str(target))
    code, out, err = await _run(argv, root)
    if code != 0:
        raise RuntimeError(f"scc failed: {err.strip()[:300]}")
    try:
        data = json.loads(out)
    except ValueError as exc:
        raise RuntimeError(f"scc returned non-JSON output: {exc}") from exc
    entries = data if isinstance(data, list) else [data]
    languages = []
    total_code = 0
    total_files = 0
    files_out: list[dict[str, Any]] = []
    for e in entries:
        if not isinstance(e, dict) or "Name" not in e:
            continue
        total_code += int(e.get("Code") or 0)
        total_files += int(e.get("Count") or 0)
        languages.append(
            {
                "name": e.get("Name"),
                "code": int(e.get("Code") or 0),
                "files": int(e.get("Count") or 0),
            }
        )
        for f in e.get("Files") or []:
            if isinstance(f, dict):
                files_out.append(
                    {
                        "file": f.get("Filename") or f.get("Path") or "",
                        "code": int(f.get("Code") or 0),
                        "lines": int(f.get("Lines") or 0),
                    }
                )
    languages.sort(key=lambda d: d["code"], reverse=True)
    files_out.sort(key=lambda d: d["code"], reverse=True)
    result: dict[str, Any] = {
        "path": _rel(root, target),
        "total_code": total_code,
        "total_files": total_files,
        "languages": languages[:10],
    }
    if by_file:
        result["files"] = files_out[:200]
        result["truncated"] = len(files_out) > 200
    _audit("code_count", f"path={path} by_file={by_file}", code, started, len(out))
    return result


@mcp.tool()
async def summarize_output(text: str, max_sentences: int = 3) -> dict[str, Any]:
    """Summarize bulky tool/command output locally (daemon model).

    The caller frontier model receives only the summary — pair with the
    read-only catalog tools to keep raw dumps out of its context.
    """
    started = time.monotonic()
    n = max(1, min(10, max_sentences))
    system = (
        f"You summarize text in at most {n} sentences. Reply with only the summary."
    )
    summary = await _chat(settings.daemon_model, system, text, max_tokens=800)
    _audit("summarize_output", f"chars={len(text)}", 0, started, len(summary))
    return {"summary": summary, "chars_in": len(text)}


@mcp.tool()
async def draft_commit_message(
    workdir: str = ".", staged: bool = True
) -> dict[str, Any]:
    """Draft a commit message for the (staged) diff using the Ornith preset.

    Read-only: gathers the diff, asks the local model to draft, changes
    nothing. Subject line follows the repo convention (imperative, ≤72
    chars) when the diff makes that possible.
    """
    started = time.monotonic()
    root = _resolve_root(workdir)
    git = _bin("git")
    diff_args = ["diff"] + (["--cached"] if staged else [])
    code, names_out, err = await _run(
        [git, "-C", str(root)] + diff_args + ["--name-only"], root
    )
    if code != 0:
        raise RuntimeError(f"git diff --name-only failed: {err.strip()[:300]}")
    files = [ln for ln in names_out.splitlines() if ln.strip()]
    if not files:
        raise RuntimeError(
            "no diff to draft from (stage changes first, or pass staged=false)"
        )
    code, stat_out, _ = await _run(
        [git, "-C", str(root)] + diff_args + ["--stat"], root
    )
    code, diff_out, _ = await _run([git, "-C", str(root)] + diff_args, root)
    diff_text, _ = _truncate(diff_out, 6000)
    system = (
        "You draft git commit messages. Reply with only the message: a "
        "subject line (imperative mood, at most 72 characters, optional "
        "area prefix like 'feat:'/'fix:'/'Docs:'), a blank line, then 1-3 "
        "short bullets describing the change for the user of the code."
    )
    user = f"Diffstat:\n{stat_out.strip()}\n\nDiff:\n{diff_text}"
    message = await _chat(
        settings.ornith_model, system, user, max_tokens=400, temperature=0.3
    )
    _audit(
        "draft_commit_message",
        f"staged={staged} files={len(files)}",
        0,
        started,
        len(message),
    )
    return {"message": message, "files_changed": files, "staged": staged}


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARNING, stream=__import__("sys").stderr)
    mcp.run(transport="stdio")
