# Results

All files were produced in Google Colab on 2026-12-06 (Python 3.13, scikit-learn 1.6.1).

## `rf/` — Random Forest (`src/01_train_rf.py`)
- `ozet.txt` — main report (preprocessing counts, parameters, train/OOB/test loss and scores, per-class metrics)
- `metrikler.txt`, `metrikler_sinif_bazli.csv`, `metrikler_ortalamalar.csv` — precision, recall, F1, FPR, FNR, TNR;
  macro / micro / weighted averages
- `kayip_basari.csv` — log loss, accuracy, balanced accuracy, macro/weighted F1 on train, OOB and test
- `confusion_matrix.{png,csv,txt}`, `confusion_matrix_satir_yuzde.csv` (row-normalized %)
- `oznitelik_onemleri.csv` — MDI and permutation importance
- `test_tahminleri.csv` — test predictions with class probabilities (`orijinal_satir` = row in `ton_iot.csv`)
- `bolme_indeksleri.csv` — train/test assignment of every row (`egitim` = train)
- The model file (`rf_model.joblib`, 25 MB) is not committed; rerun the script to recreate it.

## `rag/` — retrieval and prompts (`src/04_build_rag_prompts.py`)
- `istemler.jsonl` — 60 prompts (20 flows × `norag` / `kart` / `rag`), each with `system` and `user` text and the IDs
  of retrieved chunks
- `getirme.csv` — for every `rag` prompt: rank, chunk ID, cosine score, layer, source file, section, query
- `ozet.txt` — chunk counts, prompt lengths, layer shares of retrieved chunks
- Not committed (reproducible): `parcalar.csv` (chunk texts), `gomme.npy` (embeddings), `ornek_istemler/`

## `llm_Qwen3-8B/` — LLM outputs (`src/05_run_llm.py`)
Run on 2026-12-06 in Colab on an NVIDIA A100 40 GB, so the model was loaded in **bfloat16 without quantization**
(the script uses 4-bit NF4 only on GPUs under 24 GB). Greedy decoding, `max_new_tokens=800`, thinking mode off.
- `yanitlar.jsonl` — one record per prompt: flow ID, true/predicted class, condition, retrieved chunk IDs, token
  counts, generation time and the report text (`yanit`)
- `yanitlar.csv` — the same plus word count, number of `[C#]` citations and a three-section check
- `ozet.txt` — per-condition summary
