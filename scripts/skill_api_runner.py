#!/usr/bin/env python3
"""
Run any SKILL.md or agent Markdown file as the system prompt of one Claude Messages API call.

Standard library only. Reads the key from the ANTHROPIC_API_KEY environment variable.
Each call sends the files and prompt to the API and is billed; --dry-run prints the request instead.
"""
import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_URL = "https://api.anthropic.com/v1/messages"


def build_payload(skill_text: str, prompt: str, model: str, effort: str, max_tokens: int) -> dict:
    payload = {
        "model": model,
        "max_tokens": max_tokens,
        "system": skill_text,
        "messages": [{"role": "user", "content": prompt}],
    }
    if effort:
        payload["output_config"] = {"effort": effort}
    return payload


def call_api(payload: dict, api_key: str, timeout: int) -> dict:
    req = urllib.request.Request(
        API_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"x-api-key": api_key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        sys.exit(f"[ERR] API returned {exc.code}: {exc.read().decode('utf-8', 'replace')[:500]}")


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Run a SKILL.md through the Claude Messages API")
    p.add_argument("--skill", required=True, type=Path, help="Markdown file used as the system prompt")
    p.add_argument("--prompt", default="", help="User prompt")
    p.add_argument("--input-file", type=Path, help="Text file appended to the prompt")
    p.add_argument("--model", default="claude-opus-5-5", help="Model ID (default: claude-opus-5-5)")
    p.add_argument("--effort", choices=("low", "medium", "high"), default="", help="Effort level, for models that support it")
    p.add_argument("--max-tokens", type=int, default=8192, help="Output limit, including thinking")
    p.add_argument("--timeout", type=int, default=600)
    p.add_argument("--dry-run", action="store_true", help="Print the request body without calling the API")
    p.add_argument("-o", "--output", type=Path)
    args = p.parse_args()

    prompt = args.prompt
    if args.input_file:
        prompt = (prompt + "\n\n" if prompt else "") + args.input_file.read_text(encoding="utf-8")
    if not prompt.strip():
        sys.exit("[ERR] Provide --prompt or --input-file")
    payload = build_payload(args.skill.read_text(encoding="utf-8"), prompt, args.model, args.effort, args.max_tokens)
    if args.dry_run:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit("[ERR] Set the ANTHROPIC_API_KEY environment variable first")
    data = call_api(payload, api_key, args.timeout)
    text = "\n\n".join(b["text"] for b in data.get("content", []) if b.get("type") == "text")
    if data.get("stop_reason") == "max_tokens":
        print("[WARN] Output hit --max-tokens and is incomplete", file=sys.stderr)
    if args.output:
        args.output.write_text(text, encoding="utf-8")
        print(f"[OK] {args.output}")
    else:
        print(text)


if __name__ == "__main__":
    main()
