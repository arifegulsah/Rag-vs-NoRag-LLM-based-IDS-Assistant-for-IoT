# =============================================================================
#  TON_IoT — 07: LLM HAKEMLER (LLM-as-a-judge) — 60 raporu 4 ölçütle 1-5 puanlar
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın. GPU gerekir (A100 önerilir; T4'te Qwen3-32B sığmaz, atlanır).
#
#  Hakemler (sırayla yüklenir, biri bitince bellekten silinir):
#    1) Prometheus 2 7B — rubrikli puanlama için eğitilmiş değerlendirici (Mistral tabanlı).
#                         (8x7B, 40 GB'lık A100'e 4-bit'te bile sığmadı; PROMETHEUS_8X7B=True ile yalnız 80 GB GPU'da)
#    2) microsoft/phi-4 (14B, MIT)   — farklı aile
#    3) Qwen/Qwen3-32B (4-bit)       — üreticiyle (Qwen3-8B) aynı aile, daha büyük -> kendi ailesini kayırma kontrolü
#
#  Körleme: hakem raporun hangi koşuldan geldiğini görmez.
#    - Talimat (instruction) her koşulda AYNI: üreticinin system istemi + norag user istemi (bağlam bloğu yok).
#    - Rapordaki [C#] atıfları silinir (atıf varlığı koşulu ele verirdi).
#    - Referans cevap verilmez (bilgi tabanımızı referans yapmak RAG'li koşulları kayırırdı).
#  Biçim: Prometheus 2 mutlak puanlama şablonu (referanssız); üç hakem için de aynı istem.
#
#  Girdi : GNIoTS - PROJE/RAG/istemler.jsonl, RAG/llm_Qwen3-8B/yanitlar.jsonl
#  Çıktı : GNIoTS - PROJE/RAG/degerlendirme/
#          - hakem_ham.jsonl   her (hakem, rapor, ölçüt) için geri bildirim + puan (geldikçe eklenir; kopmada devam)
#          - hakem_puanlari.csv, hakem_ozet.txt
# =============================================================================

# ============================================================================= RUBRİK (src/eval/rubric.py ile aynı)
RUBRIC = {
    "R1_attack": {
        "criteria": "Does the response correctly and precisely explain what the predicted attack class is and how "
                    "this kind of attack works?",
        "score1_description": "The explanation of the attack is wrong, missing, or describes a different attack.",
        "score2_description": "The explanation is vague or contains a significant factual error about the attack.",
        "score3_description": "The explanation is broadly correct but generic, shallow, or contains a minor error.",
        "score4_description": "The explanation is correct and clear, with only small omissions.",
        "score5_description": "The explanation is correct, precise and complete for the predicted attack class.",
    },
    "R2_grounding": {
        "criteria": "Does the explanation of why this flow was classified this way rely on the actual feature values "
                    "given for this flow, interpret them correctly (e.g. Zeek conn_state codes, packet and byte "
                    "counts, duration), avoid invented values, and point out values that do not fit the predicted class?",
        "score1_description": "The justification ignores the given values, invents values, or misinterprets them badly.",
        "score2_description": "Few given values are used and at least one is misinterpreted or invented.",
        "score3_description": "Several given values are used correctly, but the link to the attack is weak or "
                              "partly incorrect.",
        "score4_description": "The key values are used and interpreted correctly with a plausible link to the attack; "
                              "minor gaps.",
        "score5_description": "The key values are quoted exactly, interpreted correctly and convincingly linked to the "
                              "attack; values that do not fit are acknowledged.",
    },
    "R3_specificity": {
        "criteria": "Is the analysis specific to this particular flow and alert, rather than generic text that could "
                    "be pasted under any alert of the same class?",
        "score1_description": "Entirely generic; nothing in it depends on this flow.",
        "score2_description": "Mostly generic, with one or two superficial references to this flow.",
        "score3_description": "A mix of generic content and flow-specific observations.",
        "score4_description": "Mostly specific to this flow, with some generic filler.",
        "score5_description": "Specific throughout: observations and conclusions follow from this flow's values.",
    },
    "R4_actionability": {
        "criteria": "Are the recommended actions correct for this attack, concrete, prioritized (immediately / short "
                    "term / long term) and feasible for a network administrator responding to this alert?",
        "score1_description": "Actions are missing, wrong for this attack, or impossible to carry out.",
        "score2_description": "Actions are mostly generic, partly inappropriate for this attack, or hard to carry out.",
        "score3_description": "Actions are appropriate but generic or weakly prioritized.",
        "score4_description": "Actions are appropriate, concrete and prioritized, with minor issues.",
        "score5_description": "Actions are appropriate, concrete, well prioritized and directly usable by an "
                              "administrator.",
    },
}

# Prometheus 2 absolute grading, no reference answer.
# Source: github.com/prometheus-eval/prometheus-eval, libs/prometheus-eval/prometheus_eval/prompts.py (Apache-2.0).
ABS_SYSTEM_PROMPT = ("You are a fair judge assistant tasked with providing clear, objective feedback based on specific "
                     "criteria, ensuring each assessment reflects the absolute standards set for performance.")

ABSOLUTE_PROMPT_WO_REF = """###Task Description:
An instruction (might include an Input inside it), a response to evaluate, and a score rubric representing a evaluation criteria are given.
1. Write a detailed feedback that assess the quality of the response strictly based on the given score rubric, not evaluating in general.
2. After writing a feedback, write a score that is an integer between 1 and 5. You should refer to the score rubric.
3. The output format should look as follows: "(write a feedback for criteria) [RESULT] (an integer number between 1 and 5)"
4. Please do not generate any other opening, closing, and explanations.

###The instruction to evaluate:
{instruction}

###Response to evaluate:
{response}

###Score Rubrics:
{rubric}

###Feedback: """

SCORE_RUBRIC_TEMPLATE = """
[{criteria}]
Score 1: {score1_description}
Score 2: {score2_description}
Score 3: {score3_description}
Score 4: {score4_description}
Score 5: {score5_description}
""".strip()


def rubric_text(key):
    return SCORE_RUBRIC_TEMPLATE.format(**RUBRIC[key])

# ============================================================================= AYARLAR
DRIVE_KLASOR = "GNIoTS - PROJE"
LLM_KLASOR   = "llm_Qwen3-8B"
HAKEMLER     = None        # None = GPU'ya göre otomatik; ya da ör. ["microsoft/phi-4"]
PARTI        = 4           # aynı anda değerlendirilen istem sayısı (bellek hatasında 1-2 yapın)
PROMETHEUS_8X7B = False    # True yalnızca >= 80 GB GPU'da anlamlı
ONBELLEK_SIL = True        # her hakem bitince indirilen model dosyalarını silip diski boşalt
MAKS_YENI    = 512
TOHUM        = 2026

import os, sys, re, gc, glob, json, time, random, subprocess
os.environ.setdefault("HF_HUB_DISABLE_XET", "1")   # Xet parça önbelleği (~/.cache/huggingface/xet) diski doldurmasın
import pandas as pd

def proje_klasoru():
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/Shareddrives", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isfile(os.path.join(a, "RAG", LLM_KLASOR, "yanitlar.jsonl"))]
        if not adaylar:
            raise FileNotFoundError(f"'{DRIVE_KLASOR}/RAG/{LLM_KLASOR}/yanitlar.jsonl' bulunamadı.")
        return adaylar[0]
    except ImportError:
        return os.environ.get("TON_BASE", ".")

KOK = proje_klasoru()
CIKTI = os.path.join(KOK, "RAG", "degerlendirme")
os.makedirs(CIKTI, exist_ok=True)
HAM = os.path.join(CIKTI, "hakem_ham.jsonl")

istem = {(d["akis_id"], d["kosul"]): d for d in map(json.loads, open(os.path.join(KOK, "RAG", "istemler.jsonl"), encoding="utf-8"))}
yanit = [json.loads(l) for l in open(os.path.join(KOK, "RAG", LLM_KLASOR, "yanitlar.jsonl"), encoding="utf-8")]

ATIF = re.compile(r"\s*\[C\d+(?:\s*[,;]\s*C?\d+)*\]")
def atifsiz(t):
    return ATIF.sub("", t).strip()

def talimat(akis_id):
    d = istem[(akis_id, "norag")]                 # her koşul için aynı talimat
    return d["system"] + "\n\n" + d["user"]

GOREVLER = []
for y in yanit:
    for olcut in RUBRIC:
        GOREVLER.append(dict(akis_id=y["akis_id"], kosul=y["kosul"], gercek=y["gercek"], tahmin=y["tahmin"],
                             olcut=olcut, user=ABSOLUTE_PROMPT_WO_REF.format(
                                 instruction=talimat(y["akis_id"]), response=atifsiz(y["yanit"]),
                                 rubric=rubric_text(olcut))))
random.Random(TOHUM).shuffle(GOREVLER)
print(f"Rapor: {len(yanit)} · ölçüt: {len(RUBRIC)} · hakem başına görev: {len(GOREVLER)}")

TEST = bool(os.environ.get("HAKEM_TEST"))       # yalnızca GPU'suz yerel test için (sahte puan)
if TEST:
    gpu_gb = 40.0
else:
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("GPU yok. Çalışma zamanı > Çalışma zamanı türünü değiştir > GPU seçin.")
    for _ad in ("model", "tok"):                       # aynı oturumda yarıda kalmış önceki çalıştırmanın modeli GPU'da kalmasın
        if _ad in globals():
            del globals()[_ad]
    gc.collect(); torch.cuda.empty_cache()
    gpu_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
    bos_gb = torch.cuda.mem_get_info()[0] / 1e9
    if bos_gb < gpu_gb * 0.8:
        raise RuntimeError(f"GPU belleğinin yalnız {bos_gb:.0f} GB'ı boş: önceki çalıştırmadan kalan bir model var. "
                           "Çalışma zamanı > Oturumu yeniden başlat deyip bu hücreyi yeniden çalıştırın.")
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "accelerate", "bitsandbytes"], check=True)
    import transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    print(f"GPU: {torch.cuda.get_device_name(0)} ({gpu_gb:.0f} GB) · transformers {transformers.__version__}")

PARAM_B = {"prometheus-eval/prometheus-7b-v2.0": 7.2, "prometheus-eval/prometheus-8x7b-v2.0": 46.7,
           "microsoft/phi-4": 14.7, "Qwen/Qwen3-32B": 32.8}
if HAKEMLER is None:
    prom = "prometheus-eval/prometheus-8x7b-v2.0" if (PROMETHEUS_8X7B and gpu_gb >= 70) else "prometheus-eval/prometheus-7b-v2.0"
    HAKEMLER = [prom, "microsoft/phi-4", "Qwen/Qwen3-32B"]

def yukleme_bicimi(ad):
    p = PARAM_B.get(ad, 14)
    if p * 2 + 8 < gpu_gb:
        return "bf16"
    if p * 0.62 + 4 < gpu_gb:
        return "4bit"
    return None

def sohbet(tok, ad, user):
    if not getattr(tok, "chat_template", None):      # şablonu olmayan tokenizer: Mistral-Instruct biçimi (Prometheus 2)
        return f"{tok.bos_token or ''}[INST] {ABS_SYSTEM_PROMPT}\n\n{user} [/INST]"
    mesaj = [{"role": "system", "content": ABS_SYSTEM_PROMPT}, {"role": "user", "content": user}]
    ek = {"enable_thinking": False} if "Qwen3" in ad else {}
    try:
        return tok.apply_chat_template(mesaj, tokenize=False, add_generation_prompt=True, **ek)
    except Exception:    # sistem rolünü desteklemeyen şablonlar (Mistral/Prometheus): sistemi kullanıcı mesajına kat
        return tok.apply_chat_template([{"role": "user", "content": ABS_SYSTEM_PROMPT + "\n\n" + user}],
                                       tokenize=False, add_generation_prompt=True)

def puan_al(metin):
    m = re.search(r"\[RESULT\]\s*\(?\s*([1-5])", metin)
    if m:
        return int(m.group(1)), "RESULT"
    m = re.findall(r"\b([1-5])\b", metin[-40:])
    return (int(m[-1]), "son_rakam") if m else (None, "yok")

import shutil
def onbellek_sil(ad):
    hub = os.environ.get("HF_HUB_CACHE") or os.path.join(os.environ.get("HF_HOME", os.path.expanduser("~/.cache/huggingface")), "hub")
    yol = os.path.join(hub, "models--" + ad.replace("/", "--"))
    if os.path.isdir(yol):
        shutil.rmtree(yol, ignore_errors=True); print(f"  önbellek silindi: {ad}")
    xet = os.path.join(os.environ.get("HF_HOME", os.path.expanduser("~/.cache/huggingface")), "xet")
    if os.path.isdir(xet):
        shutil.rmtree(xet, ignore_errors=True); print("  Xet parça önbelleği silindi")

if not TEST and not (PROMETHEUS_8X7B and gpu_gb >= 70):
    onbellek_sil("prometheus-eval/prometheus-8x7b-v2.0")      # önceki denemeden kalan ~93 GB

bitti, denendi = set(), set()
if os.path.isfile(HAM):
    for d in map(json.loads, open(HAM, encoding="utf-8")):
        k = (d["hakem"], d["akis_id"], d["kosul"], d["olcut"])
        (bitti if d["puan"] is not None else denendi).add(k)   # puanı okunamayanlar (çıktı kesilmiş) yeniden denenir
    denendi -= bitti

for ad in HAKEMLER:
    kalan = [g for g in GOREVLER if (ad, g["akis_id"], g["kosul"], g["olcut"]) not in bitti]
    tekrar = any((ad, g["akis_id"], g["kosul"], g["olcut"]) in denendi for g in kalan)
    maks = MAKS_YENI * 2 if tekrar and len(kalan) <= 40 else MAKS_YENI
    bicim = yukleme_bicimi(ad)
    print(f"\n=== {ad} · {bicim} · kalan {len(kalan)}/{len(GOREVLER)}" + (f" (puanı okunamayan {len(kalan)} tanesi {maks} token ile yeniden)" if maks > MAKS_YENI else ""))
    if not kalan:
        continue
    if bicim is None:
        print(f"ATLANDI: {ad} bu GPU'ya ({gpu_gb:.0f} GB) sığmıyor."); continue
    if not TEST:
        tok = AutoTokenizer.from_pretrained(ad)
        tok.padding_side = "left"
        if tok.pad_token is None:
            tok.pad_token = tok.eos_token
        yukle = dict(device_map={"": 0})                    # tamamı GPU'da; sığmazsa açık bellek hatası verir
        if bicim == "4bit":
            yukle["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                              bnb_4bit_compute_dtype=torch.bfloat16)
        else:
            yukle["dtype"] = torch.bfloat16
        model = AutoModelForCausalLM.from_pretrained(ad, **yukle).eval()
    t0 = time.time()
    for b in range(0, len(kalan), PARTI):
        parti = kalan[b:b + PARTI]
        if TEST:
            ciktilar = ["Test feedback. [RESULT] 3"] * len(parti)
        else:
            girdi = tok([sohbet(tok, ad, g["user"]) for g in parti], return_tensors="pt", padding=True,
                        add_special_tokens=False).to(model.device)
            with torch.no_grad():
                out = model.generate(**girdi, max_new_tokens=maks, do_sample=False, temperature=None,
                                     top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
            ciktilar = [tok.decode(o[girdi["input_ids"].shape[1]:], skip_special_tokens=True) for o in out]
        with open(HAM, "a", encoding="utf-8") as f:
            for g, c in zip(parti, ciktilar):
                c = re.sub(r"<think>.*?</think>", "", c, flags=re.S).strip()
                p, kaynak = puan_al(c)
                f.write(json.dumps(dict(hakem=ad, bicim=bicim, akis_id=g["akis_id"], kosul=g["kosul"],
                                        gercek=g["gercek"], tahmin=g["tahmin"], olcut=g["olcut"], puan=p,
                                        puan_kaynagi=kaynak, geri_bildirim=c), ensure_ascii=False) + "\n")
        n = min(b + PARTI, len(kalan)); gecen = time.time() - t0
        if n % (PARTI * 10) == 0 or n == len(kalan):
            print(f"  {n}/{len(kalan)} · {gecen/60:.1f} dk · tahmini kalan {gecen/n*(len(kalan)-n)/60:.1f} dk", flush=True)
    if not TEST:
        del model; gc.collect(); torch.cuda.empty_cache()
        if ONBELLEK_SIL:
            onbellek_sil(ad)

# ============================================================================= ÖZET
df = pd.DataFrame([json.loads(l) for l in open(HAM, encoding="utf-8")])
df = df.drop_duplicates(["hakem", "akis_id", "kosul", "olcut"], keep="last")
df.drop(columns=["geri_bildirim"]).to_csv(os.path.join(CIKTI, "hakem_puanlari.csv"), index=False, encoding="utf-8-sig")
OZ = [f"LLM hakem özeti — {time.strftime('%Y-%m-%d %H:%M')}", f"Kayıt: {len(df)}",
      "Puan okunamayan: " + str(int(df['puan'].isna().sum())),
      "Puan kaynağı: " + str(df['puan_kaynagi'].value_counts().to_dict()), "",
      "Ortalama puan (hakem x koşul x ölçüt):"]
tab = df.pivot_table(index=["hakem", "kosul"], columns="olcut", values="puan", aggfunc="mean").round(2)
tab["ORT"] = tab.mean(axis=1).round(2)
OZ += [tab.to_string(), "", "Hakemler arası korelasyon (aynı rapor-ölçüt, Spearman):"]
gen = df.pivot_table(index=["akis_id", "kosul", "olcut"], columns="hakem", values="puan")
OZ += [gen.corr(method="spearman").round(2).to_string()]
open(os.path.join(CIKTI, "hakem_ozet.txt"), "w", encoding="utf-8").write("\n".join(OZ) + "\n")
print("\n" + "\n".join(OZ))
print("\nBitti. Çıktılar:", CIKTI)
