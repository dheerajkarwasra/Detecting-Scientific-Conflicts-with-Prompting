"""Run prompting strategies to detect scientific conflicts from paper abstracts.

Zero third-party dependencies (Python 3.10+ stdlib only).
Reads inputs from inputs/*.json, queries the Gemini API with two prompting
strategies, saves JSON outputs to outputs/<strategy>/<pair_id>.json, and
prints a comparison against gold_labels/*.json.
"""

from __future__ import annotations

import argparse
import json
import os
import ssl
import sys
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INPUTS_DIR = ROOT / "inputs"
GOLD_DIR = ROOT / "gold_labels"
OUTPUTS_DIR = ROOT / "outputs"

DEFAULT_MODEL = "gemini-3.5-flash-lite"
VALID_CONFLICT_TYPES = (
    "contradictory_results",
    "methodological_disagreement",
    "replication_failure",
    "definition_scope_mismatch",
    "effect_size_disagreement",
    "outdated_information",
)


def load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE lines from .env into os.environ if unset."""
    if not path.exists():
        return
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def format_papers(pair: dict) -> str:
    """Format Paper A and Paper B identically across all prompting strategies."""
    a = pair["paper_a"]
    b = pair["paper_b"]
    return (
        f"Paper A:\n"
        f"Title: {a['title']} ({a['year']})\n"
        f"Authors: {a['authors']}\n"
        f"Abstract: {a['abstract']}\n\n"
        f"Paper B:\n"
        f"Title: {b['title']} ({b['year']})\n"
        f"Authors: {b['authors']}\n"
        f"Abstract: {b['abstract']}"
    )


def build_zero_shot_prompt(pair: dict) -> str:
    """Strategy 1: Direct zero-shot prompt with category names only."""
    categories = ", ".join(VALID_CONFLICT_TYPES)
    return (
        "You are given the titles and abstracts of two scientific papers (Paper A and Paper B) "
        "that address the same research question.\n\n"
        "Identify the scientific conflict between them and return ONLY a JSON object with these keys:\n"
        '- "conflicting_claim": the main claim on which the two papers disagree\n'
        f'- "conflict_type": one of [{categories}]\n'
        '- "explanation": 2 to 4 sentences explaining the disagreement\n\n'
        f"{format_papers(pair)}"
    )


def build_structured_few_shot_prompt(pair: dict) -> str:
    """Strategy 2: Taxonomy definitions, structured comparison rules, and one worked example."""
    return (
        "You are an expert scientific reviewer analyzing disagreements between two papers.\n\n"
        "### Conflict Categories\n"
        "- contradictory_results: Both studies use comparable setups and definitions on the same question but report opposing empirical outcomes.\n"
        "- methodological_disagreement: Differences in evaluation metrics, experimental design, data handling, or analysis methods drive the different conclusions.\n"
        "- replication_failure: A later study revisits or repeats an earlier study's experiments/benchmarks and fails to reproduce its claimed advantage.\n"
        "- definition_scope_mismatch: The apparent disagreement arises because the papers define a key concept differently or test different populations/conditions.\n"
        "- effect_size_disagreement: Both studies find an effect in the same direction but estimate substantially different magnitudes.\n"
        "- outdated_information: An earlier claim is superseded by newer evidence or updated data.\n\n"
        "### Analysis Rules\n"
        "1. Rely only on the provided abstracts.\n"
        "2. Check whether the disagreement is best explained by a specific root cause "
        "(replication_failure, methodological_disagreement, definition_scope_mismatch, "
        "effect_size_disagreement, or outdated_information) before choosing contradictory_results.\n"
        "3. State the core disputed claim neutrally, pick the single most specific conflict_type, "
        "and write a concise 2 to 4 sentence explanation grounded in both abstracts.\n\n"
        "### Worked Example\n"
        "Paper A: Title: Daily Vitamin D Supplementation Reduces Respiratory Infections (2018)\n"
        "Abstract: In a randomized trial of 400 elderly patients with severe vitamin D deficiency, "
        "daily supplementation significantly reduced acute respiratory infections over 12 months.\n"
        "Paper B: Title: Vitamin D Supplementation Does Not Prevent Respiratory Infections (2021)\n"
        "Abstract: In a trial of 2,000 healthy young adults with normal baseline vitamin D levels, "
        "daily supplementation showed no reduction in respiratory infections compared to placebo.\n"
        "Output JSON:\n"
        "{\n"
        '  "conflicting_claim": "Daily vitamin D supplementation reduces the incidence of acute respiratory infections.",\n'
        '  "conflict_type": "definition_scope_mismatch",\n'
        '  "explanation": "Paper A reports a protective effect of vitamin D, whereas Paper B finds no benefit. '
        "However, the two trials study different populations: Paper A evaluates elderly patients with severe deficiency, "
        'while Paper B evaluates healthy young adults with normal baseline levels. The apparent conflict reflects a scope mismatch in target populations rather than a direct contradiction under identical conditions."\n'
        "}\n\n"
        "### Target Pair\n"
        f"{format_papers(pair)}\n\n"
        "Return ONLY a JSON object with keys: conflicting_claim, conflict_type, explanation."
    )


STRATEGIES = {
    "zero_shot": build_zero_shot_prompt,
    "structured_few_shot": build_structured_few_shot_prompt,
}


def build_ssl_context() -> ssl.SSLContext:
    """Build an SSL context that works on macOS Python.org installs too."""
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except ImportError:
        ca_bundle = Path("/etc/ssl/cert.pem")
        if ca_bundle.exists():
            return ssl.create_default_context(cafile=str(ca_bundle))
        return ssl.create_default_context()


def call_gemini(prompt: str, api_key: str, model: str) -> dict:
    """Call Gemini generateContent REST API and parse the JSON response."""
    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{model}:generateContent?key={api_key}"
    )
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.0,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=90, context=build_ssl_context()) as resp:
            body = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Gemini API error {exc.code}: {detail}") from exc

    text = body["candidates"][0]["content"]["parts"][0]["text"]
    result = json.loads(text)

    required = {"conflicting_claim", "conflict_type", "explanation"}
    missing = required - set(result.keys())
    if missing:
        raise ValueError(f"Model output missing keys {missing}: {result}")
    return {
        "conflicting_claim": result["conflicting_claim"],
        "conflict_type": result["conflict_type"],
        "explanation": result["explanation"],
    }


def main() -> int:
    load_dotenv(ROOT / ".env")

    parser = argparse.ArgumentParser(description="Run scientific conflict prompting strategies.")
    parser.add_argument(
        "--model",
        default=os.environ.get("GEMINI_MODEL", DEFAULT_MODEL),
        help=f"Gemini model name (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--strategies",
        nargs="+",
        choices=list(STRATEGIES.keys()),
        default=list(STRATEGIES.keys()),
        help="Prompting strategies to run.",
    )
    args = parser.parse_args()

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Error: GEMINI_API_KEY is not set (add it to .env or your environment).", file=sys.stderr)
        return 1

    input_files = sorted(INPUTS_DIR.glob("*.json"))
    if not input_files:
        print(f"Error: No input JSON files found in {INPUTS_DIR}.", file=sys.stderr)
        return 1

    print(f"Model: {args.model}\n")
    print(f"{'Pair':<16} {'Strategy':<21} {'Predicted':<28} {'Gold':<28} {'Match'}")
    print("-" * 102)

    for input_path in input_files:
        pair = json.loads(input_path.read_text(encoding="utf-8"))
        pair_id = pair["pair_id"]
        gold = json.loads((GOLD_DIR / f"{pair_id}.json").read_text(encoding="utf-8"))

        for strategy in args.strategies:
            prompt = STRATEGIES[strategy](pair)
            output = call_gemini(prompt, api_key=api_key, model=args.model)

            out_dir = OUTPUTS_DIR / strategy
            out_dir.mkdir(parents=True, exist_ok=True)
            out_path = out_dir / f"{pair_id}.json"
            out_path.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

            match = "YES" if output["conflict_type"] == gold["conflict_type"] else "NO"
            print(
                f"{pair_id:<16} {strategy:<21} {output['conflict_type']:<28} "
                f"{gold['conflict_type']:<28} {match}"
            )

    print(f"\nSaved JSON outputs under {OUTPUTS_DIR.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
