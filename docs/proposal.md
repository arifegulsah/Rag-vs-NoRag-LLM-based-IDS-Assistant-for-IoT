# Proposal (summary)

**Title:** LLM-Assisted Network Troubleshooting Assistant for Multi-Class Attack Analysis in IoT Networks:
A Comparison of RAG-Based and Non-RAG Approaches
(*IoT Ağlarında Çok Sınıflı Saldırı Analizi için LLM Destekli Ağ Sorun Giderme Asistanı: RAG Tabanlı ve RAG'siz
Yaklaşımların Karşılaştırılması*)

**Goal.** The aim is not to build a better IDS but to make IDS decisions understandable and actionable. A tree-based
classifier labels each network flow; an LLM then explains (1) what the predicted attack is, (2) why this particular
flow was classified that way, with reference to its feature values, and (3) what a network administrator should do.

**Comparison.** (I) the LLM answers from its own knowledge; (II) the LLM receives passages retrieved from a curated
knowledge base of attack symptoms and mitigations (RAG). A third condition, the full class card without retrieval,
was added to separate the contribution of the knowledge itself from that of the retrieval step.

**Scope decisions.** Dataset: TON_IoT network data, multi-class (10 classes). Classifier: Random Forest (tree-based
models only). Language of prompts and outputs: English.
