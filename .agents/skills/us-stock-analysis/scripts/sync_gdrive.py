#!/usr/bin/env python3
"""
Hybrid Storage Google Drive Sync Helper for agy-usstock (stdlib-only).

Mirrors the Hybrid Storage Architecture (GitHub Portable Brain + Google Drive
Heavy Cache & Archive):
  - GitHub keeps lightweight plain-text cache (`companies/<TICKER>/stance.md`,
    `workspace/<TICKER>/*.json`, digested `workspace/<TICKER>/*.md`, and
    NotebookLM `output/<TICKER>_*.md`).
  - Google Drive (`US-Stocks/<TICKER>/<PERIOD>/` + optional `raw_sec_cache/`)
    archives binary deliverables (`PDF`, `HTML`, NotebookLM `.md`) and heavy
    raw SEC caches.

Usage:
  python3 scripts/sync_gdrive.py --status
  python3 scripts/sync_gdrive.py --push ORCL [--period FY2026]
  python3 scripts/sync_gdrive.py --pull ORCL [--period FY2026] [--include-raw-cache] [--force]
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

DEFAULT_ROOT_NAME = "US-Stocks"
DEFAULT_ROOT_ID = os.environ.get("US_GDRIVE_ROOT_ID", "1mN4xr9SCTFdfhXlsl0IqIWb7xTckeoO7")
DELIVERABLE_EXTS = {".pdf", ".html", ".md"}


def normalize_ticker(ticker: str) -> str:
    cleaned = (ticker or "").strip().upper()
    if not cleaned:
        raise ValueError("Ticker cannot be empty.")
    return cleaned


def normalize_period_label(raw: str) -> str:
    """Normalize Chinese or raw period tokens to canonical Drive folder names (e.g. 2026全年 -> FY2026)."""
    token = (raw or "").strip()
    if not token:
        return "latest"
    m_full = re.fullmatch(r"(?:FY)?(\d{4})(?:全年|年報|FY)?", token, re.IGNORECASE)
    if m_full:
        return f"FY{m_full.group(1)}"
    m_q = re.fullmatch(r"(?:FY)?(\d{4})[-_ ]?Q([1-4])", token, re.IGNORECASE)
    if m_q:
        return f"FY{m_q.group(1)}Q{m_q.group(2)}"
    m_q_rev = re.fullmatch(r"Q([1-4])[-_ ]?(?:FY)?(\d{4})", token, re.IGNORECASE)
    if m_q_rev:
        return f"FY{m_q_rev.group(2)}Q{m_q_rev.group(1)}"
    m_h = re.fullmatch(r"(?:FY)?(\d{4})[-_ ]?H([12])", token, re.IGNORECASE)
    if m_h:
        return f"FY{m_h.group(1)}H{m_h.group(2)}"
    return token


def extract_period_from_filename(filename: str, ticker: str) -> Optional[str]:
    """Extract period token from deliverable filename like ORCL_2026全年_us_zh_report.pdf."""
    stem = Path(filename).stem
    prefix = f"{ticker}_"
    if not stem.upper().startswith(prefix):
        return None
    rest = stem[len(prefix) :]
    # Match patterns like 2026全年, FY2026, 2027Q1, FY2027Q2, 2026H1 anywhere in underscore-separated tokens
    for part in rest.split("_"):
        if re.fullmatch(r"(?:FY)?\d{4}(?:全年|H[12]|Q[1-4])?", part, re.IGNORECASE):
            return normalize_period_label(part)
        if re.fullmatch(r"Q[1-4](?:FY)?\d{4}", part, re.IGNORECASE):
            return normalize_period_label(part)
    return None


def detect_latest_period(ticker: str, output_dir: Path, explicit_period: Optional[str] = None) -> str:
    if explicit_period:
        return normalize_period_label(explicit_period)
    ticker = normalize_ticker(ticker)
    periods: List[str] = []
    if output_dir.is_dir():
        for p in sorted(output_dir.iterdir()):
            if not p.is_file() or p.suffix.lower() not in DELIVERABLE_EXTS:
                continue
            if not p.name.upper().startswith(f"{ticker}_"):
                continue
            per = extract_period_from_filename(p.name, ticker)
            if per:
                periods.append(per)
    if periods:
        return sorted(set(periods))[-1]
    return "latest"


def collect_deliverables(ticker: str, output_dir: Path, period: Optional[str] = None) -> List[Path]:
    """Collect PDF, HTML, and NotebookLM MD deliverables for a ticker (optionally filtered by period)."""
    ticker = normalize_ticker(ticker)
    if not output_dir.is_dir():
        return []
    target_period = normalize_period_label(period) if period else None
    matched: List[Path] = []
    for p in sorted(output_dir.iterdir()):
        if not p.is_file() or p.suffix.lower() not in DELIVERABLE_EXTS:
            continue
        if not p.name.upper().startswith(f"{ticker}_"):
            continue
        if target_period and target_period != "latest":
            file_period = extract_period_from_filename(p.name, ticker)
            if file_period and file_period != target_period:
                continue
        matched.append(p)
    return matched


class GDriveError(RuntimeError):
    """Raised when gdrive CLI is unavailable, unauthenticated, or fails."""


class GDriveClient:
    """Thin stdlib subprocess wrapper around the `gdrive` CLI."""

    def __init__(self, binary: str = "gdrive") -> None:
        self.binary = binary

    def is_available(self) -> bool:
        return shutil.which(self.binary) is not None

    def _run(self, args: List[str], expect_json: bool = False) -> Any:
        cmd = [self.binary, *args]
        proc = subprocess.run(cmd, capture_output=True, text=True)
        if proc.returncode != 0:
            msg = (proc.stderr or proc.stdout or f"exit code {proc.returncode}").strip()
            raise GDriveError(f"`{' '.join(cmd)}` failed: {msg}")
        out = proc.stdout.strip()
        if not expect_json:
            return out
        if not out:
            return {}
        try:
            return json.loads(out)
        except json.JSONDecodeError as exc:
            raise GDriveError(f"Invalid JSON from `{' '.join(cmd)}`: {exc}") from exc

    def check_auth(self) -> Tuple[bool, str]:
        if not self.is_available():
            return False, f"`{self.binary}` CLI not found in PATH"
        try:
            out = self._run(["auth", "status"], expect_json=False)
            return True, out or "authenticated"
        except GDriveError as exc:
            return False, str(exc)

    def _parse_items(self, data: Any) -> List[Dict[str, Any]]:
        if isinstance(data, list):
            return [x for x in data if isinstance(x, dict)]
        if isinstance(data, dict):
            for key in ("files", "items", "entries", "results"):
                val = data.get(key)
                if isinstance(val, list):
                    return [x for x in val if isinstance(x, dict)]
            if "id" in data:
                return [data]
        return []

    def find_folder(self, name: str, parent_id: Optional[str] = None) -> Optional[Dict[str, Any]]:
        args = ["readonly", "search", "--name-exact", name, "--json"]
        if parent_id:
            args.extend(["--parent", parent_id])
        data = self._run(args, expect_json=True)
        for item in self._parse_items(data):
            mime = str(item.get("mimeType") or item.get("mime_type") or "")
            if not mime or "folder" in mime:
                return item
        return None

    def ensure_folder(self, name: str, parent_id: Optional[str] = None) -> str:
        existing = self.find_folder(name, parent_id=parent_id)
        if existing and existing.get("id"):
            return str(existing["id"])
        args = ["mutate", "mkdir", "--name", name, "--json"]
        if parent_id:
            args.extend(["--parent", parent_id])
        created = self._run(args, expect_json=True)
        if isinstance(created, dict) and created.get("id"):
            return str(created["id"])
        # Re-query if CLI returned plain text or list
        items = self._parse_items(created)
        if items and items[0].get("id"):
            return str(items[0]["id"])
        refetched = self.find_folder(name, parent_id=parent_id)
        if refetched and refetched.get("id"):
            return str(refetched["id"])
        raise GDriveError(f"Unable to resolve folder ID after creating `{name}`")

    def list_children(self, parent_id: str) -> List[Dict[str, Any]]:
        data = self._run(["readonly", "ls", parent_id, "--json"], expect_json=True)
        return self._parse_items(data)

    def upload_or_update(self, local_path: Path, parent_id: str, existing_by_name: Optional[Dict[str, str]] = None) -> str:
        """Idempotently upload new file or update existing file with matching name."""
        if existing_by_name is None:
            children = self.list_children(parent_id)
            existing_by_name = {
                str(c.get("name") or c.get("title") or ""): str(c.get("id") or "")
                for c in children
                if c.get("id") and (c.get("name") or c.get("title"))
            }
        fname = local_path.name
        if fname in existing_by_name and existing_by_name[fname]:
            file_id = existing_by_name[fname]
            self._run(["mutate", "update", file_id, str(local_path)], expect_json=False)
            return "updated"
        self._run(["mutate", "upload", "--parent", parent_id, str(local_path)], expect_json=False)
        return "uploaded"

    def download_file(self, file_id: str, dest_path: Path) -> None:
        dest_path.parent.mkdir(parents=True, exist_ok=True)
        self._run(["readonly", "download", file_id, "--output", str(dest_path)], expect_json=False)


def resolve_root_id(client: GDriveClient, root_name: str, root_id: Optional[str]) -> str:
    if root_id:
        return root_id
    found = client.find_folder(root_name)
    if found and found.get("id"):
        return str(found["id"])
    return client.ensure_folder(root_name)


def handle_unavailable(reason: str, graceful: bool) -> int:
    level = "WARN" if graceful else "ERROR"
    print(f"[{level}] Google Drive sync skipped: {reason}", file=sys.stderr if not graceful else sys.stdout)
    if graceful:
        print("[INFO] Running in graceful mode (exit 0); local files in workspace/ and output/ remain intact.")
        return 0
    return 1


def cmd_status(client: GDriveClient, root_name: str, root_id: Optional[str], graceful: bool) -> int:
    ok, msg = client.check_auth()
    if not ok:
        return handle_unavailable(msg, graceful)
    print(f"[OK] gdrive auth: {msg}")
    found = client.find_folder(root_name) if not root_id else {"id": root_id, "name": root_name}
    if found and found.get("id"):
        print(f"[OK] Root folder `{root_name}` ID: {found['id']}")
        return 0
    print(f"[WARN] Root folder `{root_name}` not found on Google Drive yet.")
    return 0 if graceful else 1


def cmd_push(
    client: GDriveClient,
    ticker: str,
    repo_root: Path,
    root_name: str,
    root_id: Optional[str],
    period: Optional[str],
    graceful: bool,
) -> int:
    ok, msg = client.check_auth()
    if not ok:
        return handle_unavailable(msg, graceful)

    t = normalize_ticker(ticker)
    output_dir = repo_root / "output"
    ws_raw_cache = repo_root / "workspace" / t / "raw_sec_cache"
    resolved_period = detect_latest_period(t, output_dir, explicit_period=period)
    deliverables = collect_deliverables(t, output_dir, period=resolved_period)

    if not deliverables and not (ws_raw_cache.is_dir() and any(ws_raw_cache.iterdir())):
        print(f"[WARN] No local deliverables in `{output_dir}` or raw cache for {t} ({resolved_period}).")
        return 0

    try:
        r_id = resolve_root_id(client, root_name, root_id)
        ticker_id = client.ensure_folder(t, parent_id=r_id)
        counts = {"uploaded": 0, "updated": 0}

        if deliverables:
            period_id = client.ensure_folder(resolved_period, parent_id=ticker_id)
            children = client.list_children(period_id)
            existing = {
                str(c.get("name") or c.get("title") or ""): str(c.get("id") or "")
                for c in children
                if c.get("id") and (c.get("name") or c.get("title"))
            }
            for fpath in deliverables:
                action = client.upload_or_update(fpath, period_id, existing_by_name=existing)
                counts[action] += 1
                print(f"  [{action.upper()}] {root_name}/{t}/{resolved_period}/{fpath.name}")

        if ws_raw_cache.is_dir():
            cache_files = sorted(p for p in ws_raw_cache.iterdir() if p.is_file())
            if cache_files:
                cache_id = client.ensure_folder("raw_sec_cache", parent_id=ticker_id)
                children = client.list_children(cache_id)
                existing = {
                    str(c.get("name") or c.get("title") or ""): str(c.get("id") or "")
                    for c in children
                    if c.get("id") and (c.get("name") or c.get("title"))
                }
                for fpath in cache_files:
                    action = client.upload_or_update(fpath, cache_id, existing_by_name=existing)
                    counts[action] += 1
                    print(f"  [{action.upper()}] {root_name}/{t}/raw_sec_cache/{fpath.name}")

        print(f"[OK] Push complete for {t} ({resolved_period}): {counts['uploaded']} uploaded, {counts['updated']} updated.")
        return 0
    except GDriveError as exc:
        return handle_unavailable(str(exc), graceful)


def cmd_pull(
    client: GDriveClient,
    ticker: str,
    repo_root: Path,
    root_name: str,
    root_id: Optional[str],
    period: Optional[str],
    include_raw_cache: bool,
    force: bool,
    graceful: bool,
) -> int:
    ok, msg = client.check_auth()
    if not ok:
        return handle_unavailable(msg, graceful)

    t = normalize_ticker(ticker)
    output_dir = repo_root / "output"
    ws_raw_cache = repo_root / "workspace" / t / "raw_sec_cache"

    try:
        r_id = resolve_root_id(client, root_name, root_id)
        ticker_folder = client.find_folder(t, parent_id=r_id)
        if not ticker_folder or not ticker_folder.get("id"):
            print(f"[INFO] No remote Drive folder found for {root_name}/{t}.")
            return 0
        ticker_id = str(ticker_folder["id"])

        downloaded = 0
        skipped = 0

        # Resolve period folder
        target_period = normalize_period_label(period) if period else None
        ticker_children = client.list_children(ticker_id)
        period_folders = [
            c for c in ticker_children
            if "folder" in str(c.get("mimeType") or c.get("mime_type") or "folder")
            and str(c.get("name") or c.get("title") or "") != "raw_sec_cache"
        ]
        chosen_period_folder: Optional[Dict[str, Any]] = None
        if target_period:
            for pf in period_folders:
                if str(pf.get("name") or pf.get("title") or "").upper() == target_period.upper():
                    chosen_period_folder = pf
                    break
        elif period_folders:
            chosen_period_folder = sorted(
                period_folders,
                key=lambda c: str(c.get("name") or c.get("title") or ""),
            )[-1]

        if chosen_period_folder and chosen_period_folder.get("id"):
            pf_name = str(chosen_period_folder.get("name") or chosen_period_folder.get("title"))
            for item in client.list_children(str(chosen_period_folder["id"])):
                fname = str(item.get("name") or item.get("title") or "")
                fid = str(item.get("id") or "")
                if not fname or not fid or "folder" in str(item.get("mimeType") or ""):
                    continue
                dest = output_dir / fname
                if dest.exists() and not force:
                    skipped += 1
                    continue
                client.download_file(fid, dest)
                downloaded += 1
                print(f"  [PULLED] {root_name}/{t}/{pf_name}/{fname} -> {dest}")

        if include_raw_cache:
            cache_folder = client.find_folder("raw_sec_cache", parent_id=ticker_id)
            if cache_folder and cache_folder.get("id"):
                for item in client.list_children(str(cache_folder["id"])):
                    fname = str(item.get("name") or item.get("title") or "")
                    fid = str(item.get("id") or "")
                    if not fname or not fid or "folder" in str(item.get("mimeType") or ""):
                        continue
                    dest = ws_raw_cache / fname
                    if dest.exists() and not force:
                        skipped += 1
                        continue
                    client.download_file(fid, dest)
                    downloaded += 1
                    print(f"  [PULLED] {root_name}/{t}/raw_sec_cache/{fname} -> {dest}")

        print(f"[OK] Pull complete for {t}: {downloaded} downloaded, {skipped} already present locally.")
        return 0
    except GDriveError as exc:
        return handle_unavailable(str(exc), graceful)


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(
        description="Sync agy-usstock binary deliverables & raw SEC cache with Google Drive (stdlib-only)."
    )
    mode = ap.add_mutually_exclusive_group(required=True)
    mode.add_argument("--status", action="store_true", help="Check gdrive CLI auth and US-Stocks root folder status")
    mode.add_argument("--push", metavar="TICKER", help="Idempotently upload/update deliverables for TICKER to Google Drive")
    mode.add_argument("--pull", metavar="TICKER", help="Pull archived deliverables (and optional raw cache) for TICKER")

    ap.add_argument("--period", default=None, help="Period folder name (e.g., FY2026); auto-detected if omitted")
    ap.add_argument("--include-raw-cache", action="store_true", help="Also pull workspace/<TICKER>/raw_sec_cache/ on --pull")
    ap.add_argument("--force", action="store_true", help="Overwrite existing local files during --pull")
    ap.add_argument("--root-name", default=DEFAULT_ROOT_NAME, help=f"Drive root folder name (default: {DEFAULT_ROOT_NAME})")
    ap.add_argument("--root-id", default=DEFAULT_ROOT_ID, help="Drive root folder ID (default: US_GDRIVE_ROOT_ID env var)")
    ap.add_argument("--repo-root", default=".", help="Path to agy-usstock repository root (default: .)")
    ap.add_argument("--graceful", dest="graceful", action="store_true", default=True, help="Exit 0 with warning if gdrive CLI is unavailable/unauthenticated (default)")
    ap.add_argument("--strict", dest="graceful", action="store_false", help="Exit non-zero if gdrive CLI is unavailable or unauthenticated")
    return ap


def main(argv: Optional[List[str]] = None) -> int:
    args = build_parser().parse_args(argv)
    client = GDriveClient()
    repo_root = Path(args.repo_root).resolve()

    if args.status:
        return cmd_status(client, args.root_name, args.root_id, args.graceful)
    if args.push:
        return cmd_push(client, args.push, repo_root, args.root_name, args.root_id, args.period, args.graceful)
    if args.pull:
        return cmd_pull(
            client,
            args.pull,
            repo_root,
            args.root_name,
            args.root_id,
            args.period,
            args.include_raw_cache,
            args.force,
            args.graceful,
        )
    return 1


if __name__ == "__main__":
    sys.exit(main())
