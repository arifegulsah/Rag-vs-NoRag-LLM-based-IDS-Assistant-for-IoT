"""Builds the blinded human-scoring page data (eval_page/veri.json) and the key that links anonymous report IDs
to flows and conditions. Reports are shuffled with a fixed seed, [C#] citations are removed and section headings are
normalised so that formatting does not reveal the condition.

The key (insan_anahtar.csv) is written next to veri.json and is NOT committed until human scoring is finished.
Run from the repository root:  python src/eval/build_scoring_page.py
"""
import json, os, random, re, sys
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rubric import RUBRIC  # noqa: E402

SEED = 2026
OZN = ["proto", "service", "duration", "src_bytes", "dst_bytes", "conn_state", "missed_bytes", "src_pkts",
       "src_ip_bytes", "dst_pkts", "dst_ip_bytes", "dns_qclass", "dns_qtype", "dns_rcode", "dns_AA", "dns_RD",
       "dns_RA", "dns_rejected", "ssl_version", "ssl_cipher", "ssl_resumed", "ssl_established", "http_trans_depth",
       "http_method", "http_version", "http_request_body_len", "http_response_body_len", "http_status_code",
       "http_orig_mime_types", "http_resp_mime_types", "weird_name", "weird_addl", "weird_notice"]


def normalise(t):
    t = re.sub(r"\s*\[C\d+(?:\s*[,;]\s*C?\d+)*\]", "", t)
    out = []
    for line in t.splitlines():
        line = re.sub(r"^\s*#{1,6}\s*", "", line)
        m = re.match(r"^\s*\**\s*([123])\.\s*\**\s*(What this attack is|Why this flow was classified[^:*]*|"
                     r"What the administrator should do)\s*\**:?\**\s*$", line, re.I)
        if m:
            line = f"{m.group(1)}. {m.group(2).strip()}"
        out.append(line.rstrip())
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def main(out_dir="eval_page"):
    reports = [json.loads(l) for l in open("results/llm_Qwen3-8B/yanitlar.jsonl", encoding="utf-8")]
    flows = pd.read_csv("data/secilmis_2ser_flowlar.csv", encoding="utf-8-sig", low_memory=False).set_index("orijinal_satir")
    order = list(range(len(reports)))
    random.Random(SEED).shuffle(order)
    items, key = [], []
    for n, i in enumerate(order, 1):
        y, r, rid = reports[i], flows.loc[reports[i]["orijinal_satir"]], f"R{n:02d}"
        items.append(dict(id=rid, cls=y["tahmin"], conf=round(y["p_tahmin"], 2),
                          feats=[[f, str(r[f]).strip()] for f in OZN if str(r[f]).strip() != "-"],
                          na=[f for f in OZN if str(r[f]).strip() == "-"], text=normalise(y["yanit"])))
        key.append(dict(rapor_id=rid, akis_id=y["akis_id"], kosul=y["kosul"]))
    os.makedirs(out_dir, exist_ok=True)
    json.dump(dict(items=items, rubric=RUBRIC), open(os.path.join(out_dir, "veri.json"), "w", encoding="utf-8"),
              ensure_ascii=False)
    pd.DataFrame(key).to_csv(os.path.join(out_dir, "insan_anahtar.csv"), index=False)


if __name__ == "__main__":
    main()
