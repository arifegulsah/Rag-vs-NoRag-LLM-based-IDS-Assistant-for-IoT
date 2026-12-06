# LLM-Assisted Network Troubleshooting for Multi-Class IoT Attack Analysis

**RAG-based vs. non-RAG explanations on TON_IoT**

A machine-learning IDS tells an administrator *that* a flow looks like `ddos` — but not *what* that means, *why* the
model thinks so, or *what to do next*. This project puts a large language model (LLM) after a Random Forest classifier
and asks it to explain each alert. The research question is whether a curated, source-grounded knowledge base
retrieved at inference time (RAG) makes those explanations more accurate and more faithful to the data than the
LLM's own background knowledge.

> Course project (graduate level). Status: classifier, knowledge base, retrieval, prompts and LLM outputs are done;
> evaluation is in progress. See [Status](#status).

```
 TON_IoT flow ──► Random Forest ──► predicted class + confidence + 33 feature values
                                              │
                        ┌─────────────────────┼──────────────────────┐
                        ▼                     ▼                      ▼
                     norag                  card                    rag
               (no context)      (full class card of        (top-6 chunks retrieved
                                  the predicted class)        from the predicted class's
                                                              documents, MiniLM + FAISS)
                        └─────────────────────┼──────────────────────┘
                                              ▼
                     LLM (Qwen3-8B, temperature 0) ──► report: what it is · why this flow · what to do
```

## Contents

| Path | What it is |
|---|---|
| [`src/`](src) | Five scripts, run in order in Google Colab (each is a single cell) |
| [`bilgi_tabani/`](bilgi_tabani) | Knowledge base: authoritative sources (A layer), dataset-specific facts (B layer), 10 class cards, feature dictionary |
| [`data/`](data) | The 20 evaluation flows; how to obtain TON_IoT |
| [`results/`](results) | Classifier metrics, retrieval logs, generated prompts, LLM outputs |
| [`docs/`](docs) | Proposal, design decisions, findings, evaluation design |
| [`eval_page/`](eval_page) | Blinded human-scoring page |

Folder and file names inside `bilgi_tabani/` and some outputs are in Turkish because the scripts look them up by
name; the knowledge-base content, prompts and class cards are in English.

## Pipeline

| Step | Script | Output |
|---|---|---|
| 1 | [`01_train_rf.py`](src/01_train_rf.py) — preprocessing, Random Forest, full metric set | `results/rf/` |
| 2 | [`02_select_flows.py`](src/02_select_flows.py) — 2 correctly classified test flows per class (seed 42) | `data/secilmis_2ser_flowlar.csv` |
| 3 | [`03_class_profiles_B3.py`](src/03_class_profiles_B3.py) — per-class feature profiles from the **training split only** | `bilgi_tabani/B_katmani/B3_sinif_profilleri/` |
| 4 | [`04_build_rag_prompts.py`](src/04_build_rag_prompts.py) — chunking, MiniLM embeddings, FAISS, prompts for 3 conditions | `results/rag/` |
| 5 | [`05_run_llm.py`](src/05_run_llm.py) — runs all prompts with an open model on a Colab GPU | `results/llm_Qwen3-8B/` |
| 6 | [`06_auto_metrics.py`](src/06_auto_metrics.py) — automatic, judge-free measures | `results/eval/` |
| 7 | [`07_llm_judges.py`](src/07_llm_judges.py) — three LLM judges (Prometheus 2, Phi-4, Qwen3-32B), blinded rubric | `results/eval/` |
| 8 | [`08_analysis.py`](src/08_analysis.py) — Friedman, Wilcoxon + Holm, rank-biserial, Krippendorff's α; human scores from the blinded page ([`eval_page/`](eval_page)) | `results/eval/analiz.txt` |

The scripts expect a Google Drive folder named `GNIoTS - PROJE` containing `ton_iot.csv` and `bilgi_tabani/`.
Outside Colab, set `TON_BASE` to a local folder with the same layout.

## Data and preprocessing

**TON_IoT network dataset** (Zeek connection records; 211,043 rows, 10 classes). Multi-class target: `type`.

- Removed network identifiers (`src_ip`, `src_port`, `dst_ip`, `dst_port`; also recommended by the dataset authors),
  free-text fields (`dns_query`, `ssl_subject`, `ssl_issuer`, `http_uri`, `http_user_agent`) and the binary `label`.
  33 features remain (17 numeric, 16 categorical).
- **55.6% of rows are exact duplicates** after this step (117,367 rows); they were removed, together with 377
  contradictory rows (same feature vector, different class). 93,299 rows remain. Ransomware shrinks from 20,000 to
  248 rows and backdoor to 1,966 — a property of the dataset worth knowing before trusting published scores.
- Stratified 80/20 split, seed 42 → 74,639 training / 18,660 test flows.

## Classifier results (test set, 18,660 flows)

Random Forest: 200 trees, `max_features=sqrt`, `class_weight=balanced_subsample`, OOB enabled.

| Metric | Value |
|---|---|
| Accuracy | 0.9739 |
| Macro F1 | 0.9461 |
| Weighted F1 | 0.9741 |
| MCC | 0.9686 |
| Macro FPR | 0.0030 |
| OOB macro F1 | 0.9501 |

Weakest class: **mitm** (F1 0.74, recall 0.79). Most important features (permutation, macro F1):
`conn_state`, `src_ip_bytes`, `src_pkts`, `src_bytes`, `duration`.

![Confusion matrix](results/rf/confusion_matrix.png)

## Knowledge base

Two layers, all sources versioned and cited in [`bilgi_tabani/MANIFEST.csv`](bilgi_tabani/MANIFEST.csv):

- **A layer — general, authoritative.** Each class is mapped (following the attack scenarios in the dataset paper) to
  MITRE ATT&CK v20.1 techniques, MITRE CAPEC patterns, MITRE D3FEND countermeasures and OWASP Cheat Sheets, plus shared
  documents: CISA DDoS guide, CISA #StopRansomware guide, NIST SP 800-61r3, NIST SP 800-115, RFC 4987, RFC 2827.
- **B layer — dataset-specific.** B1: how each attack was produced in the TON_IoT testbed (tools, attacker hosts,
  targets), paraphrased with page references. B3: per-class feature profiles computed from the training split.
- **Class cards** ([`bilgi_tabani/class_cards/`](bilgi_tabani/class_cards)): one ~550–800-word card per class with
  five sections — *What it is · How it appears on the network · How it was produced in TON_IoT · Profile in the
  training data · What the administrator should do*. Every sentence carries a bracketed source tag.
- **Feature dictionary** ([`bilgi_tabani/ortak_istem/`](bilgi_tabani/ortak_istem)): definitions of the 33 features and
  Zeek `conn_state` codes. It is given to the LLM in **all** conditions so that the RAG comparison is not confounded
  with simply explaining the column names.

## Retrieval and prompts

- ~1,400 chunks (cards by section, A-layer files by heading, shared PDFs by page, RFCs by section; ≤150 words,
  30-word overlap; bibliography / table-of-contents / link-only chunks dropped).
- Embeddings: `sentence-transformers/all-MiniLM-L6-v2`; index: FAISS inner product on normalized vectors (cosine).
- Search is restricted to the **predicted class's** documents with a per-pool quota (2 card + 2 A-layer + 2 shared
  chunks), so that large generic documents cannot crowd out the class card.
- Query: predicted class + the 10 most important non-empty feature values of the flow.
- The system prompt is **identical** across conditions; only the `REFERENCE CONTEXT` block differs.
  Example prompts: [`results/rag/istemler.jsonl`](results/rag/istemler.jsonl); retrieved chunks per flow:
  [`results/rag/getirme.csv`](results/rag/getirme.csv).

## Status

- [x] Random Forest + metrics
- [x] Knowledge base (A + B layers), 10 class cards
- [x] Retrieval index and prompts for 20 flows × 3 conditions
- [x] LLM outputs: Qwen3-8B, bf16 on an A100 (Colab), temperature 0, 60 reports
- [x] Automatic measures ([`docs/evaluation.md`](docs/evaluation.md))
- [x] LLM-judge scores (Prometheus 2 7B, Phi-4, Qwen3-32B) and first analysis — judges disagree (α = −0.13); only
  Prometheus 2 prefers the knowledge-based conditions (grounding, actionability)
- [ ] Human scores and paired statistical analysis

## First look at the LLM outputs

60 reports (20 flows × 3 conditions), all with the three requested sections and none truncated
([`results/llm_Qwen3-8B/`](results/llm_Qwen3-8B)):

| Condition | Mean words | Mean `[C#]` citations | Mean input tokens |
|---|---:|---:|---:|
| norag | 285 | 0.10 | 1,889 |
| card | 322 | 3.35 | 3,004 |
| rag | 308 | 3.20 | 2,894 |

In 2 of 20 `norag` reports the model cited a passage `[C2]` that does not exist — a fabrication signal that the
evaluation tracks. Evaluation design and the first automatic results: [`docs/evaluation.md`](docs/evaluation.md).

## Requirements

Python ≥ 3.10. See [`requirements.txt`](requirements.txt). Steps 1–4 run on CPU; step 5 needs a GPU (a free Colab T4
is enough with 4-bit quantization).

## References

- N. Moustafa, "A new distributed architecture for evaluating AI-based security systems at the edge: Network TON_IoT
  datasets," *Sustainable Cities and Society*, vol. 72, 102994, 2021.
- T. M. Booij, I. Chiscop, E. Meeuwissen, N. Moustafa, F. T. H. den Hartog, "ToN_IoT: The role of heterogeneity and
  the need for standardization of features and attack types in IoT network intrusion data sets," *IEEE Internet of
  Things Journal*, 9(1), 485–496, 2022.
- H. Ikbarieh, M. Gupta, E. Mahalal, "LLM-based Multi-class Attack Analysis and Mitigation Framework in IoT/IIoT
  Networks," arXiv:2510.26941, 2025 — closest related work (RAG always on; no RAG ablation).

## License

Code: [MIT](LICENSE). Knowledge-base documents keep their original licenses (MITRE ATT&CK/CAPEC/D3FEND terms of use,
OWASP CC BY-SA 4.0, U.S. government works for NIST/CISA, IETF/ISOC terms for RFCs); each file states its source and
license in its header, and [`bilgi_tabani/MANIFEST.csv`](bilgi_tabani/MANIFEST.csv) lists them all. The TON_IoT dataset
is not redistributed here; the 20 evaluation rows in `data/` are included for reproducibility with citation.
