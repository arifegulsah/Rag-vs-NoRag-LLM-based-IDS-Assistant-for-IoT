# Evaluation design

Three conditions (`norag`, `kart` = full class card, `rag` = retrieved chunks) × 20 flows = 60 reports from Qwen3-8B.
Every flow appears in all three conditions, so all comparisons are **paired by flow**.

## 1. Automatic measures — `src/06_auto_metrics.py`

Computed with code, no judge involved:

| Measure | What it captures |
|---|---|
| `deger_atif`, `deger_yanlis` | feature values the report states ("conn_state is S1", "src_pkts = 2") and how many differ from the flow's real value |
| `uydurma_atif` | citations to passages that were not provided (any `[C#]` in `norag`, or an index beyond the context) |
| `veri_farkindaligi` | use of dataset-specific knowledge: testbed tools (Scapy, Ettercap, …), "TON_IoT", "training data" |
| `yuzde_istatistik` | percentages quoted (indicator of using the B3 class profile) |
| `ip_port_atif` | references to identifiers the model never saw (source IP, port numbers, host names). Not counted as an error — an administrator does see IPs — but shows how generic the advice is |
| `syn_flood` | for DDoS reports, whether the "why" section falls back on the textbook SYN-flood explanation (see `findings.md`) |

First results (`results/eval/otomatik_ozet.txt`):

| | norag | card | rag |
|---|---:|---:|---:|
| stated feature values per report | 4.3 | 5.4 | 4.5 |
| wrong stated values | 0 | 0 | 0 |
| reports citing non-existent passages | 2 / 20 | 0 / 20 | 0 / 20 |
| reports using dataset-specific knowledge | 0 / 20 | 8 / 20 | 4 / 20 |
| reports referring to unseen IPs / ports | 13 / 20 | 9 / 20 | 12 / 20 |
| DDoS "why" section invoking SYN floods | 0 / 2 | 0 / 2 | 1 / 2 |

Observations so far: the model copies feature values faithfully in every condition, so value hallucination does not
separate the conditions. Dataset-specific knowledge appears only when the class card is in the prompt (more with the
full card than with retrieval). Retrieval can also pull the model **towards** the textbook: in one RAG DDoS report a
retrieved A-layer chunk led it to call the flow typical of SYN floods, a framing the B3 profile contradicts.

## 2. Rubric scoring — `src/eval/rubric.py`

Four criteria, 1–5 each, with a description for every score level (Prometheus 2 rubric format):

- **R1 attack** — correct and precise explanation of the predicted attack class
- **R2 grounding** — the "why" uses the flow's actual values, interprets them correctly, invents nothing, and flags
  values that do not fit
- **R3 specificity** — specific to this flow rather than boilerplate for the class
- **R4 actionability** — actions correct for the attack, concrete, prioritised and feasible

### Blinding (identical for humans and LLM judges)
- The instruction shown with each report is the same for all three conditions (the generator's system prompt and the
  `norag` user prompt, without any context block).
- `[C#]` citations are removed from the reports; for the human page, headings are normalised as well.
- No reference answer is given: using our own knowledge base as the reference would favour the conditions that saw it.
- Reports are shuffled with a fixed seed (2026) and shown under anonymous IDs (`R01`–`R60`).

### LLM judges — `src/07_llm_judges.py`
| Judge | Why |
|---|---|
| Prometheus 2 7B (8x7B did not fit a 40 GB A100 even in 4-bit) | open evaluator trained for rubric-based absolute grading; Mistral-based |
| microsoft/phi-4 (14B) | a general model from a different family |
| Qwen/Qwen3-32B (4-bit) | same family as the generator, larger; lets us check for same-family preference |

All three get the same Prometheus absolute-grading prompt without reference answer, greedy decoding.

### Human judge
The author scores the same 60 reports on a blinded web page (`eval_page/`, built by
`src/eval/build_scoring_page.py`). The key linking anonymous IDs to conditions is kept out of the repository until
scoring is finished.

### LLM-judge results (`results/eval/analiz.txt`, `src/08_analysis.py`)

Mean scores (1–5) per condition, n = 20 flows:

| Judge | Criterion | norag | card | rag | Friedman p |
|---|---|---:|---:|---:|---:|
| Prometheus 2 7B | R1 attack | 4.50 | 4.75 | 4.45 | 0.18 |
| | R2 grounding | 4.00 | 4.35 | **4.65** | **0.003** |
| | R3 specificity | 4.65 | 4.35 | 4.50 | 0.54 |
| | R4 actionability | 4.30 | **4.95** | **4.90** | **<0.001** |
| Phi-4 | R1–R4 | 4.70–5.00 | 4.75–5.00 | 4.65–5.00 | all > 0.13 |
| Qwen3-32B | R1 attack | 3.05 | 3.20 | 3.00 | 0.06 |
| | R2 grounding | 3.65 | 3.55 | 3.60 | 0.74 |
| | R3 specificity | 3.10 | 3.00 | 3.00 | 0.61 |
| | R4 actionability | 4.55 | 4.65 | 4.30 | 0.12 |

- Only Prometheus 2 separates the conditions. After Holm correction: R2 grounding `rag` > `norag` (+0.65,
  r_rb = 0.77, p = 0.021); R4 actionability `card` > `norag` (+0.65, r_rb = 1.0, p < 0.001) and `rag` > `norag`
  (+0.60, r_rb = 0.86, p = 0.003).
- Phi-4 gives a 5 in 85% of its scores (R4: 100%) — a ceiling that leaves nothing to compare. 16 of its R1 outputs
  were cut off before the score, so R1 has only 8 complete flows.
- Qwen3-32B, from the generator's own family, is the **strictest** judge (54% of scores are 3) and shows no
  preference for any condition: no sign of same-family favouritism.
- The judges barely agree: Krippendorff's α (ordinal) = −0.13 over all three; pairwise Spearman 0.01–0.18. Each
  judge uses the scale differently, and they also rank reports differently.

Interpretation so far: reference-free LLM judging does not give a consistent verdict on this task. Whether
Prometheus's preference for the knowledge-based conditions reflects real quality is decided by the human scores.

## 3. Analysis
Implemented in `src/08_analysis.py` (judge part done; the human part runs once `results/eval/insan_puanlari.csv`
and the key exist):
- Friedman test across the three conditions per criterion; Wilcoxon signed-rank for pairs (`rag` vs `norag`,
  `kart` vs `norag`, `rag` vs `kart`) with Holm correction; matched-pairs rank-biserial effect sizes.
- Agreement: Krippendorff's α (ordinal) among the four raters; Spearman correlation of each LLM judge with the human.
- Same-family check: whether Qwen3-32B favours reports more than the other judges do.
- Caveat: n = 20 flows (2 per class, all correctly classified) gives limited power; results are reported as effect
  sizes with confidence intervals rather than as significance alone.
