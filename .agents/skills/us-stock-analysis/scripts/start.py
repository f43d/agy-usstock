#!/usr/bin/env python3
"""
Interactive `/start` CLI Launcher for f43d/agy-usstock (US Equity Fundamental & Forensic Analysis).

Zero flags to memorize — simply run:
  python3 scripts/start.py

Walks you through 3 quick single-key prompts:
  1. Target ticker / 5-digit HK stock code / metal (or pick an existing workspace)
  2. LLM Provider (q=Qwen Intl, c=Qwen CN, d=DeepSeek, o=Colab/Local Ollama, v=vLLM, r=OpenRouter)
  3. Specific Model (a/b/c/d shortcuts + z=custom)
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Callable, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "tests").is_dir() and (p / "AGENTS.md").is_file():
            return p
    return start.parent


REPO_ROOT = _find_repo_root(SCRIPT_DIR)
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import audit_cross_vendor as acv  # noqa: E402

REPO_SLUG = "f43d/agy-usstock"
DOMAIN_LABEL = "US Equity Fundamental & Forensic Analysis"
EXTRA_FLAG = "--ticker"
EXAMPLE_TARGET = "AAPL"
TARGET_PROMPT = "Enter US stock ticker (e.g. AAPL, ORCL, NVDA)"
TARGET_KIND = "us_ticker"

PROVIDER_MENU: List[Tuple[str, str, str]] = [
    ("q", "qwen-intl", "Qwen (Alibaba Cloud DashScope Intl — HK/Singapore) [Recommended]"),
    ("c", "qwen-cn", "Qwen (Alibaba Cloud DashScope Mainland China)"),
    ("d", "deepseek", "DeepSeek API (V4 Pro / V4.1 Flash)"),
    ("o", "ollama", "Google Colab / Local GPU Ollama (AI Pro 200 CCUs, $0 extra)"),
    ("v", "vllm", "Google Colab / Local GPU vLLM (AI Pro 200 CCUs, $0 extra)"),
    ("r", "openrouter", "OpenRouter API"),
]

MODEL_MENU: Dict[str, List[Tuple[str, str, str]]] = {
    "qwen-intl": [
        ("a", "qwen4-max", "Qwen 4.0 Max (Flagship) [Recommended]"),
        ("b", "qwen3.8-max", "Qwen 3.8 Max (1M context, 2.4T MoE)"),
        ("c", "qwen3.8-flash", "Qwen 3.8 Flash (Fast & low-cost)"),
        ("d", "qwen3.7-plus", "Qwen 3.7 Plus"),
    ],
    "qwen-cn": [
        ("a", "qwen4-max", "Qwen 4.0 Max (Flagship) [Recommended]"),
        ("b", "qwen3.8-max", "Qwen 3.8 Max (1M context, 2.4T MoE)"),
        ("c", "qwen3.8-flash", "Qwen 3.8 Flash (Fast & low-cost)"),
        ("d", "qwen3.7-plus", "Qwen 3.7 Plus"),
    ],
    "deepseek": [
        ("a", "deepseek-v4-pro", "DeepSeek V4 Pro (Flagship) [Recommended]"),
        ("b", "deepseek-flash", "DeepSeek V4.1 Flash (Latest fast reasoning)"),
    ],
    "ollama": [
        ("a", "qwen4:35b-a3b", "Qwen 4.0 35B-A3B MoE (Fits Colab L4 24GB) [Recommended]"),
        ("b", "qwen3.8:27b", "Qwen 3.8 27B (Fits Colab L4 24GB)"),
        ("c", "qwen2.5:32b", "Qwen 2.5 32B (Battle-tested Colab L4 24GB)"),
    ],
    "vllm": [
        ("a", "Qwen/Qwen4-35B-A3B", "Qwen 4.0 35B-A3B (Colab L4/A100) [Recommended]"),
        ("b", "Qwen/Qwen3.8-27B", "Qwen 3.8 27B (Colab L4/A100)"),
        ("c", "Qwen/Qwen2.5-32B-Instruct-AWQ", "Qwen 2.5 32B AWQ (Colab L4 24GB)"),
    ],
    "openrouter": [
        ("a", "qwen/qwen4-max", "Qwen 4.0 Max via OpenRouter [Recommended]"),
        ("b", "deepseek/deepseek-v4-pro", "DeepSeek V4 Pro via OpenRouter"),
    ],
}


def normalize_target(raw: str) -> str:
    """Normalize user target input cleanly per repository conventions."""
    val = raw.strip()
    if not val:
        return ""
    if TARGET_KIND == "metals":
        shortcuts = {"a": "XAU", "b": "XAG", "c": "XAU_vs_XAG", "gold": "XAU", "silver": "XAG"}
        return shortcuts.get(val.lower(), val.upper())
    if TARGET_KIND == "hk_a_code":
        # Preserve leading zeros; pad 1-4 digit HK numeric codes to 5 digits
        cleaned = val.upper().replace(".HK", "")
        if cleaned.isdigit() and len(cleaned) <= 5:
            return cleaned.zfill(5)
        return cleaned
    if TARGET_KIND == "etf_ticker":
        # Accept 02800 / 2800 / 2800.HK -> 2800.HK; preserve US/LSE tickers uppercased
        up = val.upper()
        if up.isdigit():
            num = str(int(up)).zfill(4)
            return f"{num}.HK"
        return up
    return val.upper()


def list_existing_workspaces(repo_root: Path = REPO_ROOT) -> List[str]:
    ws_root = repo_root / "workspace"
    if not ws_root.is_dir():
        return []
    return sorted(p.name for p in ws_root.iterdir() if p.is_dir() and not p.name.startswith("."))


def run_interactive_menu(
    input_fn: Callable[[str], str] = input,
    workspace_dir_override: Optional[Path] = None,
) -> int:
    print(f"\n====================================================")
    print(f"  /start — {REPO_SLUG} ({DOMAIN_LABEL})")
    print(f"====================================================")

    # Step 1: Target
    existing = list_existing_workspaces()
    print(f"\n[1/4] {TARGET_PROMPT}")
    if TARGET_KIND == "metals":
        print("  Quick picks: [a] XAU (Gold)  [b] XAG (Silver)  [c] XAU_vs_XAG")
    elif existing:
        listed = "  ".join(f"[{i}] {name}" for i, name in enumerate(existing, 1))
        print(f"  Existing workspaces: {listed}")
    raw_target = input_fn(f"  Target [default: {existing[0] if existing else EXAMPLE_TARGET}]: ").strip()
    if not raw_target:
        target = existing[0] if existing else EXAMPLE_TARGET
    elif existing and raw_target.isdigit() and 1 <= int(raw_target) <= len(existing):
        target = existing[int(raw_target) - 1]
    else:
        target = normalize_target(raw_target)

    # Step 2: Provider
    print("\n[2/4] Which LLM provider do you want to use?")
    provider_by_key = {k: p for k, p, _ in PROVIDER_MENU}
    for key, _, label in PROVIDER_MENU:
        print(f"  [{key}] {label}")
    while True:
        choice = input_fn("  Enter provider key [default: q]: ").strip().lower() or "q"
        if choice in provider_by_key:
            provider = provider_by_key[choice]
            break
        print(f"  Invalid choice '{choice}'. Please choose one of: {', '.join(provider_by_key)}")

    # Step 3: Model
    print(f"\n[3/4] Which model do you want to use for '{provider}'?")
    models = MODEL_MENU[provider]
    model_by_key = {k: m for k, m, _ in models}
    for key, model_id, label in models:
        print(f"  [{key}] {model_id:<32} — {label}")
    print("  [z] Custom model ID (type your own)")
    while True:
        m_choice = input_fn("  Enter model key [default: a]: ").strip().lower() or "a"
        if m_choice in model_by_key:
            model = model_by_key[m_choice]
            break
        if m_choice == "z":
            custom = input_fn("  Enter exact model ID: ").strip()
            if custom:
                model = custom
                break
        print(f"  Invalid choice '{m_choice}'. Please enter a..{models[-1][0]} or z.")

    # Step 4: Mode
    print("\n[4/4] Action:")
    print("  [1] Run Cross-Vendor Independent Audit now (default)")
    print("  [2] Dry-run preview (check files & API key status, zero network calls)")
    print("  [3] Print CLI command only")
    action = input_fn("  Choose action [default: 1]: ").strip() or "1"

    cli_args = [EXTRA_FLAG, target, "--provider", provider, "--model", model]
    if workspace_dir_override is not None:
        cli_args.extend(["--workspace-dir", str(workspace_dir_override)])

    cmd_preview = f"python3 scripts/audit_cross_vendor.py {EXTRA_FLAG} {target} --provider {provider} --model {model}"
    print(f"\n-> Selected: target={target} | provider={provider} | model={model}")

    if action == "3":
        print(f"-> Command: {cmd_preview}")
        return 0
    if action == "2":
        cli_args.append("--dry-run")

    return acv.main(cli_args)


def main() -> int:
    try:
        return run_interactive_menu()
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
