#!/usr/bin/env python3
"""
Pure-Stdlib Cross-Vendor Independent Auditor for f43d/agy-usstock (US Equity Fundamental & Forensic Analysis).

Eliminates the D4 same-vendor (Gemini Flash auditing Gemini Pro) degradation by sending a
bounded, read-only audit packet to ANY OpenAI-compatible non-Gemini endpoint:
  - External Qwen latest API (Alibaba Cloud DashScope International or Mainland CN)
  - Local Ollama / vLLM running on a Google Colab GPU (using Google AI Pro 200 CCUs/mo)
  - DeepSeek, OpenRouter, RunPod, Modal, or any custom OpenAI-compatible `/v1/chat/completions` URL

Zero third-party dependencies (100% Python stdlib; optional `truststore` if installed).
Strictly read-only on source reports/metrics; writes ONLY `audit_report_cross_vendor.md`.
Never prints, logs, or writes API keys.

Examples:
  # 1. External Qwen API (International / HK — uses DASHSCOPE_API_KEY env or ~/.secrets/dashscope_api_key)
  python3 scripts/audit_cross_vendor.py --ticker AAPL --provider qwen-intl --model qwen-max

  # 2. External Qwen API (Mainland China DashScope)
  python3 scripts/audit_cross_vendor.py --ticker AAPL --provider qwen-cn --model qwen-max

  # 3. Google Colab GPU running local Ollama (0 extra cost via Google AI Pro 200 CCUs/mo)
  python3 scripts/audit_cross_vendor.py --ticker AAPL --provider ollama --model qwen2.5:32b

  # 4. Google Colab GPU running local vLLM
  python3 scripts/audit_cross_vendor.py --ticker AAPL --provider vllm --model Qwen/Qwen2.5-32B-Instruct-AWQ

  # 5. Dry-run (inspect resolved provider/endpoint & context budget without network calls)
  python3 scripts/audit_cross_vendor.py --ticker AAPL --provider qwen-intl --dry-run

Exit Codes:
  0 = AUDIT_VERDICT: PASS (or successful --dry-run)
  1 = AUDIT_VERDICT: FAIL or missing/ambiguous verdict (fail-closed)
  2 = Configuration, missing input, missing API key, or HTTP/transport error
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

try:
    import truststore
    truststore.inject_into_ssl()
except ImportError:
    pass

SCRIPT_DIR = Path(__file__).resolve().parent


def _find_repo_root(start: Path) -> Path:
    for p in (start, *start.parents):
        if (p / "tests").is_dir() and (p / "AGENTS.md").is_file():
            return p
    return start.parent


REPO_ROOT = _find_repo_root(SCRIPT_DIR)
REPO_SLUG = "f43d/agy-usstock"
REPORT_CANDIDATES: List[str] = ["report_zh_v1.md", "report_v1.md"]
CHART_CANDIDATES: List[str] = ["charts_zh_v1.json", "charts_v1.json"]
EXTRA_WS_FILES: List[str] = ["number_check.md", "verified_metrics.json", "market_context.json", "forensic_findings.md"]
SYSTEM_PROMPT: str = "You are a strictly read-only, independent CROSS-VENDOR buy-side US equity risk auditor (non-Gemini model family). Verify the US equity research report against verified_metrics.json, market_context.json, number_check.md, and scripts/metrics_registry.yaml.\n\n## Four Audit Pillars\n1. Numerical Zero-Error (BLOCKER): Cross-check amounts, percentages, multiples (EV/EBIT, EV/EBITDA, FCF Yield), units ($M vs $B), and periods (FY vs Q vs TTM) against verified_metrics.json and number_check.md. Any discrepancy > 0.01 or basis mismatch is a BLOCKER.\n2. US GAAP & Methodology Compliance (BLOCKER): Confirm SBC disclosure (FCF - SBC, SBC % of OCF, net share dilution), ASC 842 operating lease inclusion in Net Debt, sector-appropriate metrics (no EV/EBITDA on banks; FFO/AFFO on REITs), 4-part anomaly discipline (never accusing fraud), and alignment with metrics_registry.yaml.\n3. Thesis & Valuation Discipline (WARNING): Confirm Reverse DCF implied expectations and concrete next-quarter invalidation triggers.\n4. Clarity & Evidence (NOTE): Confirm specific SEC filing citations and zero generic filler.\n\n## Mandatory Output Format\n1. `## Verdict`: First line MUST be `AUDIT_VERDICT: PASS` or `AUDIT_VERDICT: FAIL`.\n2. `## BLOCKER List`: Markdown table `| # | Draft Text (Location) | Expected Value | Source Field |` (or `None`).\n3. `## WARNING`: Bulleted moderate issues.\n4. `## NOTE`: Bulleted minor/editorial notes.\n5. `## Numerical Verification Table`: At least 25 rows `| # | Report Metric & Basis | Verified Value | Source File / Field | Status (PASS/FAIL) |`."

DEFAULT_MAX_INPUT_CHARS = 110000
DEFAULT_MAX_TOKENS = 4096
DEFAULT_TIMEOUT_SEC = 300

PROVIDER_PRESETS: Dict[str, Dict[str, Any]] = {
    "qwen-intl": {
        "base_url": "https://dashscope-intl.aliyuncs.com/compatible-mode/v1",
        "default_model": "qwen-max",
        "env_keys": ("DASHSCOPE_API_KEY", "CROSS_VENDOR_API_KEY"),
        "secret_file": "dashscope_api_key",
        "base_url_envs": ("CROSS_VENDOR_BASE_URL", "DASHSCOPE_BASE_URL"),
        "requires_key": True,
        "label": "Alibaba Cloud DashScope International (Qwen OpenAI-Compatible)",
    },
    "qwen-cn": {
        "base_url": "https://dashscope.aliyuncs.com/compatible-mode/v1",
        "default_model": "qwen-max",
        "env_keys": ("DASHSCOPE_API_KEY", "CROSS_VENDOR_API_KEY"),
        "secret_file": "dashscope_api_key",
        "base_url_envs": ("CROSS_VENDOR_BASE_URL", "DASHSCOPE_BASE_URL"),
        "requires_key": True,
        "label": "Alibaba Cloud DashScope China (Qwen OpenAI-Compatible)",
    },
    "ollama": {
        "base_url": "http://127.0.0.1:11434/v1",
        "default_model": "qwen2.5:32b",
        "env_keys": ("CROSS_VENDOR_API_KEY",),
        "secret_file": None,
        "base_url_envs": ("CROSS_VENDOR_BASE_URL", "OLLAMA_BASE_URL"),
        "requires_key": False,
        "label": "Local / Colab GPU Ollama (OpenAI-Compatible)",
    },
    "vllm": {
        "base_url": "http://127.0.0.1:8000/v1",
        "default_model": "Qwen/Qwen2.5-32B-Instruct-AWQ",
        "env_keys": ("CROSS_VENDOR_API_KEY",),
        "secret_file": None,
        "base_url_envs": ("CROSS_VENDOR_BASE_URL", "VLLM_BASE_URL"),
        "requires_key": False,
        "label": "Local / Colab GPU vLLM (OpenAI-Compatible)",
    },
    "deepseek": {
        "base_url": "https://api.deepseek.com/v1",
        "default_model": "deepseek-reasoner",
        "env_keys": ("DEEPSEEK_API_KEY", "CROSS_VENDOR_API_KEY"),
        "secret_file": "deepseek_api_key",
        "base_url_envs": ("CROSS_VENDOR_BASE_URL",),
        "requires_key": True,
        "label": "DeepSeek API (OpenAI-Compatible)",
    },
    "openrouter": {
        "base_url": "https://openrouter.ai/api/v1",
        "default_model": "qwen/qwen-max",
        "env_keys": ("OPENROUTER_API_KEY", "CROSS_VENDOR_API_KEY"),
        "secret_file": "openrouter_api_key",
        "base_url_envs": ("CROSS_VENDOR_BASE_URL",),
        "requires_key": True,
        "label": "OpenRouter API (OpenAI-Compatible)",
    },
    "custom": {
        "base_url": "",
        "default_model": "qwen-max",
        "env_keys": ("CROSS_VENDOR_API_KEY", "OPENAI_API_KEY"),
        "secret_file": None,
        "base_url_envs": ("CROSS_VENDOR_BASE_URL",),
        "requires_key": False,
        "label": "Custom OpenAI-Compatible Endpoint",
    },
}


def resolve_endpoint(
    provider: str,
    base_url_override: Optional[str] = None,
    model_override: Optional[str] = None,
    api_key_env_override: Optional[str] = None,
    allow_same_vendor: bool = False,
) -> Dict[str, Any]:
    """Resolve provider base URL, model, and API key without ever exposing secret values."""
    if provider not in PROVIDER_PRESETS:
        raise ValueError(f"Unsupported provider '{provider}'. Choose from: {sorted(PROVIDER_PRESETS)}")
    preset = PROVIDER_PRESETS[provider]

    base_url = (base_url_override or "").strip()
    if not base_url:
        for env_name in preset["base_url_envs"]:
            val = os.environ.get(env_name, "").strip()
            if val:
                base_url = val
                break
    if not base_url and provider in ("qwen-intl", "qwen-cn"):
        sec_url = Path.home() / ".secrets" / "dashscope_base_url"
        if sec_url.is_file():
            base_url = sec_url.read_text(encoding="utf-8").strip()
    if not base_url:
        base_url = str(preset["base_url"]).strip()
    if not base_url:
        raise ValueError("Missing base URL: pass --base-url or set CROSS_VENDOR_BASE_URL for provider='custom'.")
    base_url = base_url.rstrip("/")

    model = (model_override or os.environ.get("CROSS_VENDOR_MODEL", "") or preset["default_model"]).strip()

    if not allow_same_vendor:
        lower_url = base_url.lower()
        lower_model = model.lower()
        if "generativelanguage.googleapis.com" in lower_url or "gemini" in lower_model:
            raise ValueError(
                "Cross-vendor guard triggered: Gemini endpoint/model detected. "
                "Use a non-Gemini model (e.g., qwen-max, qwen2.5:32b, deepseek-reasoner) "
                "or explicitly pass --allow-same-vendor."
            )

    api_key = ""
    key_source = "none"
    if api_key_env_override:
        api_key = os.environ.get(api_key_env_override, "").strip()
        if api_key:
            key_source = f"env:{api_key_env_override}"
    else:
        for env_name in preset["env_keys"]:
            val = os.environ.get(env_name, "").strip()
            if val:
                api_key = val
                key_source = f"env:{env_name}"
                break
        if not api_key and preset.get("secret_file"):
            sec_path = Path.home() / ".secrets" / str(preset["secret_file"])
            if sec_path.is_file():
                val = sec_path.read_text(encoding="utf-8").strip()
                if val:
                    api_key = val
                    key_source = f"file:~/.secrets/{preset['secret_file']}"

    if not api_key and not preset["requires_key"]:
        api_key = "local-no-key"
        key_source = "local-no-key"

    parsed = urllib.parse.urlparse(base_url)
    host_display = parsed.netloc or base_url

    return {
        "provider": provider,
        "provider_label": preset["label"],
        "base_url": base_url,
        "chat_completions_url": base_url if base_url.endswith("/chat/completions") else f"{base_url}/chat/completions",
        "host_display": host_display,
        "model": model,
        "api_key": api_key,
        "api_key_configured": bool(api_key and api_key != "local-no-key"),
        "requires_key": bool(preset["requires_key"]),
        "key_source": key_source,
    }


def _read_truncated(path: Path, budget: int) -> Tuple[str, bool]:
    text = path.read_text(encoding="utf-8", errors="replace")
    if len(text) <= budget:
        return text, False
    marker = f"\n\n[... TRUNCATED {len(text) - budget} chars to fit cross-vendor audit context budget ...]\n"
    return text[: max(0, budget - len(marker))] + marker, True


def assemble_audit_packet(
    workspace_dir: Path,
    registry_path: Optional[Path] = None,
    max_input_chars: int = DEFAULT_MAX_INPUT_CHARS,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Assemble a deterministic, bounded Markdown audit packet from workspace artifacts."""
    if not workspace_dir.is_dir():
        raise FileNotFoundError(f"Workspace directory not found: {workspace_dir}")

    ordered_files: List[Tuple[str, Path]] = []

    report_path = next((workspace_dir / name for name in REPORT_CANDIDATES if (workspace_dir / name).is_file()), None)
    if report_path is None:
        raise FileNotFoundError(
            f"No draft report found in {workspace_dir} (expected one of {REPORT_CANDIDATES})"
        )
    ordered_files.append((f"DRAFT REPORT ({report_path.name})", report_path))

    # Core verification files first so they are never starved
    for fname in ("number_check.md", "verified_metrics.json"):
        fp = workspace_dir / fname
        if fname in EXTRA_WS_FILES and fp.is_file():
            ordered_files.append((fname, fp))

    reg = registry_path or (SCRIPT_DIR / "metrics_registry.yaml")
    if reg.is_file():
        ordered_files.append(("scripts/metrics_registry.yaml (Phase 2 Certified Registry)", reg))

    for fname in EXTRA_WS_FILES:
        if fname in ("number_check.md", "verified_metrics.json"):
            continue
        fp = workspace_dir / fname
        if fp.is_file():
            ordered_files.append((fname, fp))

    chart_path = next((workspace_dir / name for name in CHART_CANDIDATES if (workspace_dir / name).is_file()), None)
    if chart_path is not None:
        ordered_files.append((chart_path.name, chart_path))

    sections: List[str] = [
        f"# Cross-Vendor Independent Audit Packet ({REPO_SLUG} / {workspace_dir.name})\n",
        "Inspect every artifact below carefully and return the mandatory 5-section audit report.\n",
    ]
    included_meta: List[Dict[str, Any]] = []
    remaining = max_input_chars

    for idx, (label, path) in enumerate(ordered_files):
        if remaining <= 500:
            included_meta.append({"label": label, "path": path.name, "chars": 0, "truncated": True, "skipped": True})
            continue
        files_left = len(ordered_files) - idx
        # Reserve at least 6,000 chars per remaining file so no core artifact is ever skipped
        reserve_for_rest = 6000 * (files_left - 1)
        cap = 35000 if idx == 0 else 18000
        allowance = min(remaining, max(6000, min(cap, remaining - reserve_for_rest)))
        chunk, truncated = _read_truncated(path, allowance)
        sections.append(f"\n---\n## FILE: {label}\n```text\n{chunk}\n```\n")
        remaining -= len(chunk)
        included_meta.append({"label": label, "path": path.name, "chars": len(chunk), "truncated": truncated, "skipped": False})

    return "".join(sections), included_meta


def parse_audit_verdict(markdown_text: str) -> str:
    """Strictly parse AUDIT_VERDICT: PASS|FAIL (fail-closed -> UNKNOWN)."""
    m = re.search(r"AUDIT_VERDICT\s*:\s*\*?\*?\s*(PASS|FAIL)\b", markdown_text, flags=re.IGNORECASE)
    if not m:
        return "UNKNOWN"
    return m.group(1).upper()


def call_openai_compatible(
    endpoint: Dict[str, Any],
    system_prompt: str,
    user_packet: str,
    temperature: float = 0.0,
    max_tokens: int = DEFAULT_MAX_TOKENS,
    timeout_sec: int = DEFAULT_TIMEOUT_SEC,
) -> Tuple[str, Dict[str, Any]]:
    """Call an OpenAI-compatible /v1/chat/completions endpoint using pure stdlib urllib."""
    payload = {
        "model": endpoint["model"],
        "temperature": temperature,
        "max_tokens": max_tokens,
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_packet},
        ],
    }
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "User-Agent": f"{REPO_SLUG}-cross-vendor-auditor/1.0",
    }
    if endpoint.get("api_key"):
        headers["Authorization"] = f"Bearer {endpoint['api_key']}"

    req = urllib.request.Request(endpoint["chat_completions_url"], data=body, headers=headers, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout_sec) as resp:
            raw_text = resp.read().decode("utf-8", errors="replace")
    except urllib.error.HTTPError as exc:
        err_preview = exc.read().decode("utf-8", errors="replace")[:400]
        # Never echo Authorization headers or raw keys
        raise RuntimeError(f"HTTP {exc.code} from {endpoint['host_display']}: {err_preview}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Connection failed to {endpoint['host_display']}: {exc.reason}") from exc

    data = json.loads(raw_text)
    choices = data.get("choices") or []
    if not choices or not isinstance(choices[0], dict):
        raise RuntimeError(f"Unexpected OpenAI-compatible response (missing choices): {raw_text[:300]}")
    msg = choices[0].get("message") or {}
    content = str(msg.get("content") or "").strip()
    if not content:
        raise RuntimeError("Cross-vendor model returned empty audit content.")
    usage = data.get("usage") if isinstance(data.get("usage"), dict) else {}
    return content, usage


def format_audit_document(
    target: str,
    endpoint: Dict[str, Any],
    included_meta: List[Dict[str, Any]],
    verdict: str,
    model_output: str,
    usage: Dict[str, Any],
) -> str:
    now_utc = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    files_list = ", ".join(f"`{m['path']}` ({m['chars']} chars)" for m in included_meta if not m.get("skipped"))
    usage_str = (
        f"prompt={usage.get('prompt_tokens')}, completion={usage.get('completion_tokens')}, total={usage.get('total_tokens')}"
        if usage else "not_reported"
    )
    header = (
        f"# Cross-Vendor Independent Audit Report — `{target}`\n\n"
        f"- **Audit Mode**: True Cross-Vendor Independent Audit (Non-Gemini Model Family + Deterministic Scripts)\n"
        f"- **Repository**: `{REPO_SLUG}`\n"
        f"- **Audited At (UTC)**: `{now_utc}`\n"
        f"- **Provider**: `{endpoint['provider']}` ({endpoint['provider_label']})\n"
        f"- **Endpoint Host**: `{endpoint['host_display']}`\n"
        f"- **Auditor Model**: `{endpoint['model']}`\n"
        f"- **Parsed Verdict**: `{verdict}`\n"
        f"- **Token Usage**: `{usage_str}`\n"
        f"- **Inputs Inspected**: {files_list}\n\n"
        f"---\n\n"
    )
    return header + model_output.strip() + "\n"


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description=f"Pure-stdlib Cross-Vendor Independent Auditor for {REPO_SLUG} (Qwen API, Colab Ollama/vLLM, DeepSeek, OpenRouter)."
    )
    parser.add_argument("--target", "--ticker", dest="target", required=True, help="Target workspace slug (e.g. AAPL)")
    parser.add_argument("--workspace-dir", default="", help="Optional explicit workspace directory path (defaults to workspace/<TARGET>)")
    parser.add_argument("--output", default="", help="Optional output path (defaults to <workspace_dir>/audit_report_cross_vendor.md)")
    parser.add_argument("--provider", choices=sorted(PROVIDER_PRESETS.keys()), default="qwen-intl", help="Provider preset (default: qwen-intl)")
    parser.add_argument("--base-url", default="", help="Override OpenAI-compatible base URL")
    parser.add_argument("--model", default="", help="Override model ID (e.g. qwen-max, qwen3-max, qwen2.5:32b)")
    parser.add_argument("--api-key-env", default="", help="Explicit environment variable name holding the API key")
    parser.add_argument("--max-input-chars", type=int, default=DEFAULT_MAX_INPUT_CHARS, help="Max total context chars sent to auditor")
    parser.add_argument("--max-tokens", type=int, default=DEFAULT_MAX_TOKENS, help="Max completion tokens")
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT_SEC, help="HTTP request timeout in seconds")
    parser.add_argument("--allow-same-vendor", action="store_true", help="Disable the Gemini same-vendor guardrail (not recommended)")
    parser.add_argument("--dry-run", action="store_true", help="Assemble packet and verify config without calling the API")
    args = parser.parse_args(argv)

    target = str(args.target).strip()
    ws_dir = Path(args.workspace_dir) if args.workspace_dir else (REPO_ROOT / "workspace" / target)
    out_path = Path(args.output) if args.output else (ws_dir / "audit_report_cross_vendor.md")

    try:
        endpoint = resolve_endpoint(
            provider=args.provider,
            base_url_override=args.base_url or None,
            model_override=args.model or None,
            api_key_env_override=args.api_key_env or None,
            allow_same_vendor=args.allow_same_vendor,
        )
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    try:
        packet, included_meta = assemble_audit_packet(ws_dir, max_input_chars=args.max_input_chars)
    except FileNotFoundError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 2

    if args.dry_run:
        summary = {
            "repo": REPO_SLUG,
            "target": target,
            "provider": endpoint["provider"],
            "host": endpoint["host_display"],
            "model": endpoint["model"],
            "api_key_configured": endpoint["api_key_configured"],
            "key_source": endpoint["key_source"],
            "packet_chars": len(packet),
            "files_included": included_meta,
            "output_path": str(out_path),
        }
        print(json.dumps(summary, ensure_ascii=False, indent=2))
        return 0

    if endpoint["requires_key"] and not endpoint["api_key_configured"]:
        env_hint = args.api_key_env or " / ".join(PROVIDER_PRESETS[args.provider]["env_keys"])
        print(
            f"[ERROR] Missing API key for provider '{args.provider}'. "
            f"Set environment variable {env_hint} (or ~/.secrets/{PROVIDER_PRESETS[args.provider]['secret_file']}).",
            file=sys.stderr,
        )
        return 2

    try:
        model_output, usage = call_openai_compatible(
            endpoint=endpoint,
            system_prompt=SYSTEM_PROMPT,
            user_packet=packet,
            max_tokens=args.max_tokens,
            timeout_sec=args.timeout,
        )
    except Exception as exc:
        print(f"[ERROR] Cross-vendor audit call failed: {exc}", file=sys.stderr)
        return 2

    verdict = parse_audit_verdict(model_output)
    rendered = format_audit_document(target, endpoint, included_meta, verdict, model_output, usage)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(rendered, encoding="utf-8")

    print(f"[{verdict}] Cross-vendor audit written -> {out_path} (provider={endpoint['provider']}, model={endpoint['model']})")
    return 0 if verdict == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
