# Detecting Scientific Conflicts with Prompting

Course Assignment for **Engineering with Generative AI** (Winter Semester 2026/27).

---

## Repository Structure

```text
.
├── README.md
├── .env.example              # Environment variable template (GEMINI_API_KEY)
├── .gitignore
├── gold_labels/              # Human-verified reference answers (1 JSON per pair)
│   ├── karwasra-pair1.json
│   ├── karwasra-pair2.json
│   └── karwasra-pair3.json
├── inputs/                   # Identical Paper A / Paper B abstracts used across strategies
│   ├── karwasra-pair1.json
│   ├── karwasra-pair2.json
│   └── karwasra-pair3.json
├── outputs/                  # Model JSON outputs per strategy and pair
│   ├── zero_shot/
│   └── structured_few_shot/
├── papers/                   # Open-access full-text PDFs from arXiv (used in Assignment 2)
│   ├── 1708.05031.pdf
│   ├── 2005.09683.pdf
│   ├── 1902.10186.pdf
│   ├── 1908.04626.pdf
│   ├── 2206.07682.pdf
│   └── 2304.15004.pdf
└── src/
    └── run_prompts.py        # Reproducible prompting runner (Python stdlib only)
```

---

## Selected Paper Pairs

All six papers are openly available as full-text PDFs on arXiv and represent three distinct disagreement types.

| Pair ID | Domain | Conflict Type | Paper A | Paper B |
|---|---|---|---|---|
| `karwasra-pair1` | Recommender Systems | `replication_failure` | He et al. (2017), [*Neural Collaborative Filtering*](https://arxiv.org/abs/1708.05031) (`papers/1708.05031.pdf`) | Rendle et al. (2020), [*Neural Collaborative Filtering vs. Matrix Factorization Revisited*](https://arxiv.org/abs/2005.09683) (`papers/2005.09683.pdf`) |
| `karwasra-pair2` | NLP Interpretability | `definition_scope_mismatch` | Jain & Wallace (2019), [*Attention is not Explanation*](https://arxiv.org/abs/1902.10186) (`papers/1902.10186.pdf`) | Wiegreffe & Pinter (2019), [*Attention is not not Explanation*](https://arxiv.org/abs/1908.04626) (`papers/1908.04626.pdf`) |
| `karwasra-pair3` | Large Language Models | `methodological_disagreement` | Wei et al. (2022), [*Emergent Abilities of Large Language Models*](https://arxiv.org/abs/2206.07682) (`papers/2206.07682.pdf`) | Schaeffer, Miranda & Koyejo (2023), [*Are Emergent Abilities of Large Language Models a Mirage?*](https://arxiv.org/abs/2304.15004) (`papers/2304.15004.pdf`) |

---

## Conflict Taxonomy

Each pair is labeled with one of the six course categories:

- `contradictory_results` — Opposing findings on the same research question under comparable setups.
- `methodological_disagreement` — Different methods, metrics, data, or setups drive different conclusions.
- `replication_failure` — A later study fails to reproduce an earlier reported result.
- `definition_scope_mismatch` — Disagreement arises from differing definitions, populations, or experimental scope.
- `effect_size_disagreement` — Same direction of effect, substantially different magnitudes.
- `outdated_information` — An earlier claim is overturned by newer evidence.

---

## Prompting Strategies

Both strategies receive the exact same formatted Paper A / Paper B abstracts from `inputs/*.json` and request JSON output (`conflicting_claim`, `conflict_type`, `explanation`) at `temperature=0.0`:

1. **`zero_shot`** — Direct instruction listing only the six category names (no definitions, no decision rules, no example).
2. **`structured_few_shot`** — Provides definitions for all six categories, explicit analysis rules (check specific root causes before defaulting to `contradictory_results`), and one worked example from an unrelated domain (clinical vitamin D trials).

---

## How to Run & Reproduce

No third-party Python packages are required (uses Python 3.10+ standard library only).

1. **Configure your Gemini API key:**
   ```bash
   cp .env.example .env
   # Edit .env and set GEMINI_API_KEY=<your_key>
   ```

2. **Run both prompting strategies on all three pairs:**
   ```bash
   python3 src/run_prompts.py
   ```
   Optional flags:
   ```bash
   python3 src/run_prompts.py --model gemini-3.5-flash-lite --strategies zero_shot structured_few_shot
   ```

3. **Inspect generated JSON outputs:**
   Outputs are written to `outputs/<strategy>/<pair_id>.json` and compared against `gold_labels/<pair_id>.json` in the terminal output.

---

## Results Summary (`gemini-3.5-flash-lite`, `temperature=0.0`)

| Pair | Strategy | Predicted Type | Gold Type | Type Match | Claim Correct | Explanation (1–5) |
|---|---|---|---|---|---|---|
| `karwasra-pair1` | `zero_shot` | `contradictory_results` | `replication_failure` | No | Yes | 3 |
| `karwasra-pair1` | `structured_few_shot` | `replication_failure` | `replication_failure` | **Yes** | Yes | 4 |
| `karwasra-pair2` | `zero_shot` | `contradictory_results` | `definition_scope_mismatch` | No | Yes | 2 |
| `karwasra-pair2` | `structured_few_shot` | `methodological_disagreement` | `definition_scope_mismatch` | No | Yes | 3 |
| `karwasra-pair3` | `zero_shot` | `contradictory_results` | `methodological_disagreement` | No | Yes | 4 |
| `karwasra-pair3` | `structured_few_shot` | `methodological_disagreement` | `methodological_disagreement` | **Yes** | Yes | 4 |
