# Detecting Scientific Conflicts with Prompting

Course project for **Engineering with Generative AI** (Winter Semester 2026/27).  
This repository tracks the same three conflicting scientific paper pairs across all three course assignments:

| Assignment | Focus | Status |
|---|---|---|
| **1. Prompting** | Detect and explain scientific conflicts from abstracts using prompting strategies | In progress (gold labels & inputs ready) |
| **2. RAG** | Retrieve supporting evidence directly from the full-text PDFs | Planned |
| **3. Agentic AI** | Use agents to analyze and verify proposed conflicts | Planned |

---

## Repository Structure

```text
.
├── README.md
├── .gitignore
├── gold_labels/              # Human-verified reference answers (1 JSON per pair)
│   ├── karwasra-pair1.json
│   ├── karwasra-pair2.json
│   └── karwasra-pair3.json
├── inputs/                   # Clean Paper A / Paper B abstracts used for prompting
│   ├── karwasra-pair1.json
│   ├── karwasra-pair2.json
│   └── karwasra-pair3.json
└── papers/                   # Open-access full-text PDFs from arXiv (used in Assignment 2)
    ├── 1708.05031.pdf
    ├── 2005.09683.pdf
    ├── 1902.10186.pdf
    ├── 1908.04626.pdf
    ├── 2206.07682.pdf
    └── 2304.15004.pdf
```

---

## Selected Paper Pairs

All six papers are openly available as full-text PDFs on arXiv and represent three distinct disagreement types.

| Pair ID | Domain | Conflict Type | Paper A | Paper B |
|---|---|---|---|---|
| `karwasra-pair1` | Recommender Systems | `replication_failure` | He et al. (2017), [*Neural Collaborative Filtering*](https://arxiv.org/abs/1708.05031) (`papers/1708.05031.pdf`) | Rendle et al. (2020), [*Neural Collaborative Filtering vs. Matrix Factorization Revisited*](https://arxiv.org/abs/2005.09683) (`papers/2005.09683.pdf`) |
| `karwasra-pair2` | NLP Interpretability | `definition_scope_mismatch` | Jain & Wallace (2019), [*Attention is not Explanation*](https://arxiv.org/abs/1902.10186) (`papers/1902.10186.pdf`) | Wiegreffe & Pinter (2019), [*Attention is not not Explanation*](https://arxiv.org/abs/1908.04626) (`papers/1908.04626.pdf`) |
| `karwasra-pair3` | Large Language Models | `methodological_disagreement` | Wei et al. (2022), [*Emergent Abilities of Large Language Models*](https://arxiv.org/abs/2206.07682) (`papers/2206.07682.pdf`) | Schaeffer, Miranda & Koyejo (2023), [*Are Emergent Abilities of Large Language Models a Mirage?*](https://arxiv.org/abs/2304.15004) (`papers/2304.15004.pdf`) |

### Summary of Conflicts

1. **`karwasra-pair1` (`replication_failure`)** — He et al. report that a neural MLP (NeuMF) outperforms standard matrix factorization on MovieLens 1M and Pinterest; Rendle et al. repeat the evaluation on the exact same splits and loss with a properly tuned dot-product baseline and find that simple dot-product MF performs better.
2. **`karwasra-pair2` (`definition_scope_mismatch`)** — Jain & Wallace define explanation strictly as a unique, faithful attribution tested via post-hoc perturbations and conclude attention fails; Wiegreffe & Pinter distinguish plausible from unique faithful explanations, exclude tasks where attention is unnecessary, and show trained attention weights still carry meaningful signal.
3. **`karwasra-pair3` (`methodological_disagreement`)** — Wei et al. argue that LLMs exhibit sharp, unpredictable emergent jumps at scale even on classification tasks; Schaeffer et al. show that over 92% of claimed BIG-Bench emergent abilities stem from nonlinear or discontinuous evaluation metrics and disappear under continuous metrics.

---

## Conflict Taxonomy

Each pair is labeled with one of the six course categories:

- `contradictory_results` — Opposing findings on the same research question.
- `methodological_disagreement` — Different methods, metrics, data, or setups drive different conclusions.
- `replication_failure` — A later study fails to reproduce an earlier reported result.
- `definition_scope_mismatch` — Disagreement arises from differing definitions, populations, or experimental scope.
- `effect_size_disagreement` — Same direction of effect, substantially different magnitudes.
- `outdated_information` — An earlier claim is overturned by newer evidence.

---

## Data Schemas

### Gold Labels (`gold_labels/<pair_id>.json`)

Each reference file follows the assignment schema and cites specific sections, tables, and figures verified against the full PDFs:

```json
{
  "pair_id": "karwasra-pair1",
  "domain": "...",
  "paper_a": { "title": "...", "authors": "...", "year": 2017, "doi_or_url": "..." },
  "paper_b": { "title": "...", "authors": "...", "year": 2020, "doi_or_url": "..." },
  "conflicting_claim": "...",
  "conflict_type": "replication_failure",
  "evidence_a": "Section ..., Table ...: ...",
  "evidence_b": "Section ..., Figure ...: ...",
  "explanation": "..."
}
```

### Prompting Inputs (`inputs/<pair_id>.json`)

Each input file stores the exact titles, authors, years, and verbatim abstracts extracted from the PDFs so that all prompting strategies are evaluated on identical text.

---

## Reproducing Prompting Experiments (Assignment 1 — Next Step)

Prompting scripts and generated JSON outputs (`src/`, `outputs/`) will be added in the next step, along with exact reproduction commands here.
