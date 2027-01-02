---
name: start
description: Interactive `/start` quick launcher for f43d/agy-usstock (US Equity Fundamental & Forensic Analysis) — pick target ticker/code, LLM provider (q=Qwen, d=DeepSeek, o=Colab Ollama, v=vLLM), and model (a=qwen4-max, b=qwen3.8-max, c=qwen3.8-flash, etc.) with zero long CLI commands.
---

# `/start` — Interactive Quick Launcher (`f43d/agy-usstock`)

When the user types `/start` (or asks for the interactive menu):

1. **Ask Step 1 (Target)**: Enter US stock ticker (e.g. AAPL, ORCL, NVDA) (also list any existing folders in `workspace/` as numbered shortcuts).
2. **Ask Step 2 (Provider)**:
   - `q` — **Qwen (DashScope Intl — HK/Singapore)** `(Recommended)`
   - `c` — **Qwen (DashScope Mainland CN)**
   - `d` — **DeepSeek API**
   - `o` — **Google Colab / Local GPU Ollama** *(uses AI Pro 200 CCUs, \$0 extra)*
   - `v` — **Google Colab / Local GPU vLLM** *(uses AI Pro 200 CCUs, \$0 extra)*
   - `r` — **OpenRouter**
3. **Ask Step 3 (Model)**:
   - If Qwen (`q`/`c`): `a` = `qwen4-max` *(Recommended)*, `b` = `qwen3.8-max`, `c` = `qwen3.8-flash`, `d` = `qwen3.7-plus`, or `z` = custom model ID.
   - If DeepSeek (`d`): `a` = `deepseek-v4-pro` *(Recommended)*, `b` = `deepseek-flash`, or `z` = custom model ID.
   - If Ollama (`o`): `a` = `qwen4:35b-a3b`, `b` = `qwen3.8:27b`, `c` = `qwen2.5:32b`, or `z` = custom model ID.
   - If vLLM (`v`): `a` = `Qwen/Qwen4-35B-A3B`, `b` = `Qwen/Qwen3.8-27B`, `c` = `Qwen/Qwen2.5-32B-Instruct-AWQ`, or `z` = custom model ID.
4. **Execute automatically** (do NOT ask the user to copy-paste long commands):
   - Run `python3 scripts/audit_cross_vendor.py --ticker <TARGET> --provider <PROVIDER> --model <MODEL>` (or `--dry-run` first if the user wants to inspect files/key status).
   - For terminal users, they can simply run `python3 scripts/start.py` to get the exact same interactive menu (e.g., target `AAPL`).
