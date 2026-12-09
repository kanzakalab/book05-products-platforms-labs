"""Chapter 3 on real tools: what a Bangla or Banglish question really costs in tokens, against English.

The lab's per-language token ranges are chosen numbers. Here a real tokenizer counts parallel text: the same 20
questions in English, Bangla, and Banglish (Book 4's golden set) and the same refund policy in English and Bangla
(Book 1's corpus). The measured ratios then replace the chosen ones in Chapter 3's margin calculation.

    python3 labs/real/run_token_mix.py          # needs Ollama; writes labs/real/measured_token_mix.json
"""

from __future__ import annotations

import json
import os
import statistics
import sys
import urllib.request
from pathlib import Path

LABS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(LABS))

from ch03 import deeper  # noqa: E402


def book4_topics() -> list:
    """Book 4's 20 golden questions in English, Bangla, and Banglish (copied from shared/), loaded by path."""
    import importlib.util
    spec = importlib.util.spec_from_file_location("golden4", LABS / "shared" / "policydesk" / "golden.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.TOPICS


TOPICS = book4_topics()

URL = os.environ.get("OLLAMA_URL", "http://localhost:11434")
MODEL = os.environ.get("TOKENIZER_MODEL", "qwen2.5:3b")
OUT = Path(__file__).with_name("measured_token_mix.json")
CORPUS = LABS / "shared" / "corpus"            # Book 1's refund policy, copied from shared/


def tokens(text: str) -> int:
    body = {"model": MODEL, "prompt": text, "raw": True, "stream": False, "options": {"num_predict": 1}}
    req = urllib.request.Request(f"{URL}/api/generate", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=300) as resp:
        return json.loads(resp.read())["prompt_eval_count"]


def main() -> dict:
    q = {lang: [tokens(t[i]) for t in TOPICS] for i, lang in enumerate(("english", "bangla", "banglish"))}
    ratio_q = {lang: round(statistics.mean(q[lang]) / statistics.mean(q["english"]), 2) for lang in q}
    policy = {"english": tokens((CORPUS / "refund-policy.md").read_text(encoding="utf-8")),
              "bangla": tokens((CORPUS / "refund-policy.bn.md").read_text(encoding="utf-8"))}
    lab_mid = {k: sum(v) / 2 for k, v in deeper.TOKENS.items()}
    lab_ratio = {k: round(lab_mid[k] / lab_mid["english"], 2) for k in lab_mid}
    # Measured ranges: the lab's English range, scaled by the measured ratio for each language.
    lo, hi = deeper.TOKENS["english"]
    measured_tokens = {k: (round(lo * r), round(hi * r)) for k, r in ratio_q.items()}
    lab_margins = deeper.margins()
    saved, deeper.TOKENS = deeper.TOKENS, measured_tokens
    try:
        real_margins = deeper.margins()
    finally:
        deeper.TOKENS = saved
    result = {"tokenizer": MODEL, "questions": len(TOPICS), "mean_question_tokens": {k: round(statistics.mean(v), 1) for k, v in q.items()},
              "question_ratio": ratio_q, "policy_tokens": policy,
              "policy_ratio_bangla": round(policy["bangla"] / policy["english"], 2),
              "lab_ratio": lab_ratio, "measured_token_ranges": measured_tokens,
              "margins_lab": lab_margins, "margins_measured_ratio": real_margins}
    OUT.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=1))
    return result


if __name__ == "__main__":
    main()
