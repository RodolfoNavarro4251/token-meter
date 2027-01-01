import argparse
import math
import sys
from pathlib import Path

MODEL_PRICING_PER_1M = {
    "gpt-4o": {"input": 2.50, "output": 10.00},
    "gpt-4o-mini": {"input": 0.15, "output": 0.60},
    "o3-mini": {"input": 1.10, "output": 4.40},
    "claude-3.7-sonnet": {"input": 3.00, "output": 15.00},
    "claude-3.5-haiku": {"input": 0.80, "output": 4.00},
    "gemini-2.0-flash": {"input": 0.10, "output": 0.40},
}

IGNORED_DIRS = {".git", "__pycache__", "node_modules", ".venv", "venv", "dist", "build"}


def estimate_tokens(text: str) -> int:
    if not text:
        return 0
    # Fast BPE-approximated heuristic (~4 chars per token for English/code)
    char_est = len(text) / 4.0
    word_est = len(text.split()) * 1.33
    return max(1, math.ceil((char_est + word_est) / 2))


def collect_text(target: Path) -> tuple[str, int]:
    if target.is_file():
        return target.read_text(encoding="utf-8", errors="ignore"), 1

    if target.is_dir():
        chunks: list[str] = []
        file_count = 0
        for path in target.rglob("*"):
            if any(part in IGNORED_DIRS for part in path.parts):
                continue
            if path.is_file():
                try:
                    chunks.append(path.read_text(encoding="utf-8", errors="ignore"))
                    file_count += 1
                except OSError:
                    continue
        return "\n".join(chunks), file_count

    raise FileNotFoundError(f"Path not found: {target}")


def format_report(tokens: int, file_count: int, output_tokens: int) -> str:
    lines = [
        f"\n📊 Token Estimate: {tokens:,} input tokens ({file_count} file(s))",
        f"   Assumed Output: {output_tokens:,} output tokens\n",
        f"{'Model':<20} {'Input Cost':<14} {'Output Cost':<14} {'Total Est.'}",
        "-" * 62,
    ]
    for model, rates in MODEL_PRICING_PER_1M.items():
        in_cost = (tokens / 1_000_000) * rates["input"]
        out_cost = (output_tokens / 1_000_000) * rates["output"]
        total = in_cost + out_cost
        lines.append(
            f"{model:<20} ${in_cost:<13.5f} ${out_cost:<13.5f} ${total:.5f}"
        )
    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="token-meter",
        description="Estimate LLM tokens and API costs across major models.",
    )
    parser.add_argument(
        "target",
        nargs="?",
        help="File path, directory path, or raw prompt string",
    )
    parser.add_argument(
        "--text",
        type=str,
        help="Evaluate a raw prompt string directly",
    )
    parser.add_argument(
        "--output-tokens",
        type=int,
        default=500,
        help="Expected completion tokens for cost estimate (default: 500)",
    )

    args = parser.parse_args()

    if args.text is not None:
        content, count = args.text, 0
    elif args.target:
        target_path = Path(args.target)
        if target_path.exists():
            content, count = collect_text(target_path)
        else:
            content, count = args.target, 0
    elif not sys.stdin.isatty():
        content, count = sys.stdin.read(), 0
    else:
        parser.print_help()
        sys.exit(1)

    tokens = estimate_tokens(content)
    print(format_report(tokens, count, args.output_tokens))


if __name__ == "__main__":
    main()
