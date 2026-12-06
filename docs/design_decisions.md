# Design decisions

## Dataset: TON_IoT rather than Edge-IIoTset
- TON_IoT network records are Zeek **flows**, which matches a flow-level troubleshooting assistant; Edge-IIoTset rows
  are packet-level.
- Prior cross-dataset work reports that Edge-IIoTset decisions concentrate on TTL, an artifact of the testbed, while
  TON_IoT transfers best across networks.
- TON_IoT's attack types (scanning, DoS/DDoS, injection, XSS, password, backdoor, ransomware, MITM) map cleanly to
  generic, well-documented attack families (ATT&CK, CAPEC), which the knowledge base needs.

## Preprocessing
- Network identifiers removed (IP addresses and ports): they identify testbed hosts, not behaviour, and the dataset
  authors recommend dropping them.
- Free-text fields removed (`dns_query`, `ssl_subject`, `ssl_issuer`, `http_uri`, `http_user_agent`): mostly empty or
  single-class, so they leak the label through testbed-specific strings (see `dropped_text_fields_TR.docx`).
- `label` removed (it is the binary version of the target).
- Exact duplicates removed **after** feature elimination (55.6% of rows), then contradictory rows (377).
  Consequence: ransomware has only 248 unique flows and backdoor 1,966.

## Classifier
Random Forest with widely used defaults for tabular IDS work: 200 trees, Gini, `max_features=sqrt`, fully grown trees,
bootstrap with OOB estimate, `class_weight=balanced_subsample` for the imbalanced classes, seed 42. Only tree-based
models are in scope; XGBoost may be added later.

## Knowledge base
- **Two layers.** The A layer holds general, authoritative knowledge that a strong LLM may already have memorized
  (ATT&CK, CAPEC, D3FEND, OWASP, CISA, NIST, RFCs). The B layer holds knowledge the LLM cannot have: how attacks were
  generated in this testbed (B1) and what each class looks like in this dataset's features (B3, training split only,
  so no test leakage).
- **Class cards** condense both layers into one document per class. Every sentence carries a source tag; no sentence
  is our own interpretation. A planned "easily confused with" section (based on the model's confusion matrix) was
  dropped to keep model-specific information out of the knowledge base.
- **Feature dictionary in every condition.** If only the RAG condition explained the feature names, any improvement
  could simply come from that. The dictionary is therefore part of the shared prompt.

## Retrieval
- Class-filtered search: only the predicted class's documents are searched, so knowledge about a different class
  never enters the prompt. Retrieval still chooses *which* passages by semantic similarity to the flow.
- Per-pool quota (2 card + 2 A-layer + 2 shared-document chunks): in an unconstrained test, long documents such as
  NIST SP 800-61r3 and the OWASP cheat sheets took ~70% of the slots and the class card was almost never retrieved.
- Small embedding model (all-MiniLM-L6-v2, 384 dimensions) and exact FAISS search: the corpus is small (~1,400 chunks).

## LLM
- No API key available → open-weight model on Colab: Qwen3-8B (Apache 2.0), thinking mode off. The script quantizes
  to 4-bit NF4 on GPUs under 24 GB (e.g. a free T4); the reported run got an A100 and used bfloat16 without quantization.
- Greedy decoding (temperature 0), one run per prompt, so outputs are reproducible and conditions differ only in the
  context block.
