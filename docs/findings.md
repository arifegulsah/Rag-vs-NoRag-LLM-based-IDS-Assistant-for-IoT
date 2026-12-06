# Findings so far

## 1. The dataset does not look like the textbook (dataset vs. A-layer mismatch)

The class profiles computed from the training split (B3) show that several TON_IoT classes do not look the way
general references describe the attack. An LLM answering from background knowledge is likely to give the textbook
explanation; only the dataset-specific layer can tell it what this data actually contains.

**DDoS.** A classic SYN flood would be dominated by unanswered connection attempts (`conn_state = S0`). In TON_IoT's
9,495 DDoS training flows the dominant states are instead `S1` 34% (established, not terminated), `SF` 33% and `S3`
29% (responder tried to close, no reply); across all other classes combined `S1` and `S3` make up only 1% and 4%.
28% of DDoS flows are DNS, and `dns_rejected = T` occurs in 27% of them versus 1% elsewhere.

**Ransomware.** 98% of the flows have `conn_state = OTH` (no SYN seen, midstream traffic): single packets with no
reply. References describe file encryption and backup deletion, none of which is visible in flow records.

**Normal.** 62% of normal flows are `S0` (connection attempt, no reply) versus 3% in all other classes; half of them
are DNS. An LLM that treats `S0` as a sign of attack would misread normal traffic.

**How to test it.** For DDoS flows, check whether the non-RAG explanation talks about SYN floods / half-open
connections while the RAG explanations refer to the observed `S1`/`S3`/DNS pattern — a concrete faithfulness measure.

## 2. More than half of TON_IoT is duplicated

After removing identifiers and free-text fields, 55.6% of rows are exact duplicates. Ransomware collapses from 20,000
rows to 248 unique flows. Scores reported on the raw data may therefore be inflated by identical rows appearing in both training and test sets.

## 3. Retrieval needs balancing

Without per-source quotas, long generic documents dominate retrieval and the class card — the most specific source —
is rarely retrieved. With the quota, card chunks obtain the highest similarity scores (e.g. backdoor: card 0.57,
ATT&CK 0.44, shared documents 0.35). For some classes the shared-document pool is generic (backdoor only has the
ransomware guide and NIST SP 800-61r3), which limits what retrieval can add.

## 4. First look at the LLM outputs (automatic measures, see `evaluation.md`)

- Stated feature values were correct in every report and every condition: the model copies values faithfully.
- Dataset-specific knowledge (testbed tools, TON_IoT facts) appears only with the class card in the prompt: 8/20
  reports with the full card, 4/20 with retrieval, 0/20 without.
- In 2/20 `norag` reports the model cited a passage `[C2]` that was never provided.
- The DDoS hypothesis in section 1 is not confirmed on this small sample: the `norag` reports did not describe the
  flows as SYN floods. Instead, one `rag` report did, after retrieving an A-layer chunk about SYN floods — general
  knowledge in the context can override the dataset-specific profile.
