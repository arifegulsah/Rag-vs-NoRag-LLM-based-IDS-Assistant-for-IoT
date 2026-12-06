# =============================================================================
#  TON_IoT — LLM ADIMI: istemler.jsonl'daki 60 istemi açık bir modelle çalıştırır
#  Colab'da TEK HÜCREYE yapıştırıp çalıştırın.
#  ÖNCE: Çalışma zamanı > Çalışma zamanı türünü değiştir > T4 GPU (ya da daha iyisi)
#
#  Girdi : GNIoTS - PROJE/RAG/istemler.jsonl   (04_build_rag_prompts.py çıktısı)
#  Çıktı : GNIoTS - PROJE/RAG/llm_<model>/
#          - yanitlar.jsonl   her istem için yanıt (+ süre, token sayısı) — her yanıt geldikçe eklenir
#          - yanitlar.csv     aynı bilgi tablo halinde
#          - metin/<akis>__<kosul>.txt   okunabilir yanıtlar
#          - ozet.txt
#  Colab bağlantısı koparsa hücreyi yeniden çalıştırın: biten istemler atlanır, kaldığı yerden devam eder.
#  Ayarlar: sıcaklık 0 (açgözlü kod çözme, do_sample=False) -> aynı istem her seferinde aynı yanıtı verir.
# =============================================================================
DRIVE_KLASOR = "GNIoTS - PROJE"
MODEL_ADI    = "Qwen/Qwen3-8B"     # Apache 2.0, Hugging Face'te izin istemeden indirilebilir
DORT_BIT     = None                # None = otomatik (GPU belleği < 24 GB ise 4-bit), True/False = zorla
MAKS_YENI    = 800                 # en fazla üretilecek token (istem <350 kelime istiyor; pay bırakıldı)
PARTI        = 4                   # aynı anda üretilecek istem sayısı (bellek hatası olursa 1 yapın)

import os, sys, re, glob, json, time, subprocess
import pandas as pd

# ----------------------------------------------------------------- klasör
def proje_klasoru():
    try:
        from google.colab import drive  # noqa
        drive.mount("/content/drive")
        adaylar = [os.path.join("/content/drive/MyDrive", DRIVE_KLASOR)]
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/MyDrive", "*", "*", DRIVE_KLASOR))
        adaylar += glob.glob(os.path.join("/content/drive/Shareddrives", "*", DRIVE_KLASOR))
        adaylar = [a for a in adaylar if os.path.isfile(os.path.join(a, "RAG", "istemler.jsonl"))]
        if not adaylar:
            raise FileNotFoundError(f"'{DRIVE_KLASOR}/RAG/istemler.jsonl' bulunamadı; önce RAG kodunu çalıştırın.")
        return adaylar[0]
    except ImportError:
        return os.environ.get("TON_BASE", ".")

KOK = proje_klasoru()
ISTEM = os.path.join(KOK, "RAG", "istemler.jsonl")
kisa = MODEL_ADI.split("/")[-1].replace(".", "_")
CIKTI = os.path.join(KOK, "RAG", f"llm_{kisa}")
os.makedirs(os.path.join(CIKTI, "metin"), exist_ok=True)
YANIT = os.path.join(CIKTI, "yanitlar.jsonl")

istemler = [json.loads(l) for l in open(ISTEM, encoding="utf-8")]
bitti = set()
if os.path.isfile(YANIT):
    bitti = {(d["akis_id"], d["kosul"]) for d in map(json.loads, open(YANIT, encoding="utf-8"))}
kalan = [d for d in istemler if (d["akis_id"], d["kosul"]) not in bitti]
print(f"İstem: {len(istemler)} · biten: {len(bitti)} · kalan: {len(kalan)}")
print("Çıktı:", CIKTI)

TEST = bool(os.environ.get("LLM_TEST"))   # yalnızca GPU'suz yerel test için (sahte yanıt)

# ----------------------------------------------------------------- model
if kalan and not TEST:
    import torch
    if not torch.cuda.is_available():
        raise RuntimeError("GPU yok. Çalışma zamanı > Çalışma zamanı türünü değiştir > T4 GPU seçip yeniden çalıştırın.")
    gpu_gb = torch.cuda.get_device_properties(0).total_memory / 1e9
    dort_bit = (gpu_gb < 24) if DORT_BIT is None else DORT_BIT
    gerekli = ["accelerate"] + (["bitsandbytes"] if dort_bit else [])
    subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + gerekli, check=True)
    import transformers
    from transformers import AutoTokenizer, AutoModelForCausalLM, BitsAndBytesConfig
    if tuple(int(x) for x in transformers.__version__.split(".")[:2]) < (4, 51):   # Qwen3 için gerekli
        raise RuntimeError(f"transformers {transformers.__version__} eski. Önce şunu çalıştırın: "
                           "!pip install -U transformers  ve Çalışma zamanını yeniden başlatın.")
    print(f"GPU: {torch.cuda.get_device_name(0)} ({gpu_gb:.0f} GB) · 4-bit: {dort_bit}")
    tok = AutoTokenizer.from_pretrained(MODEL_ADI)
    tok.padding_side = "left"                      # toplu üretimde dolgu sola
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    yukle = dict(device_map="auto")
    if dort_bit:
        yukle["quantization_config"] = BitsAndBytesConfig(load_in_4bit=True, bnb_4bit_quant_type="nf4",
                                                          bnb_4bit_compute_dtype=torch.float16)
    else:
        yukle["torch_dtype"] = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    model = AutoModelForCausalLM.from_pretrained(MODEL_ADI, **yukle).eval()
    NICEMLEME = "4-bit NF4" if dort_bit else str(yukle["torch_dtype"])

def sablon(d):
    mesaj = [{"role": "system", "content": d["system"]}, {"role": "user", "content": d["user"]}]
    try:   # Qwen3'ün "düşünme" modu kapalı: doğrudan rapor yazsın
        return tok.apply_chat_template(mesaj, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(mesaj, tokenize=False, add_generation_prompt=True)

def temizle(t):
    return re.sub(r"<think>.*?</think>", "", t, flags=re.S).strip()

def uret(parti):
    if TEST:
        return [("1. What this attack is\n...\n2. Why\n... [C1]\n3. What the administrator should do\n...", 10, 2000, 0.1)
                for _ in parti]
    metinler = [sablon(d) for d in parti]
    girdi = tok(metinler, return_tensors="pt", padding=True).to(model.device)
    t0 = time.time()
    with torch.no_grad():
        cikti = model.generate(**girdi, max_new_tokens=MAKS_YENI, do_sample=False,
                               temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
    sure = (time.time() - t0) / len(parti)
    yeni = cikti[:, girdi["input_ids"].shape[1]:]
    out = []
    for i in range(len(parti)):
        ids = yeni[i][yeni[i] != tok.pad_token_id]
        out.append((temizle(tok.decode(ids, skip_special_tokens=True)), len(ids),
                    int(girdi["attention_mask"][i].sum()), sure))
    return out

# ----------------------------------------------------------------- çalıştır (benzer uzunluktakiler birlikte)
kalan.sort(key=lambda d: len(d["user"]))
t_bas = time.time()
for b in range(0, len(kalan), PARTI):
    parti = kalan[b:b + PARTI]
    for d, (yanit, n_cikti, n_girdi, sure) in zip(parti, uret(parti)):
        kayit = dict(akis_id=d["akis_id"], orijinal_satir=d["orijinal_satir"], gercek=d["gercek"],
                     tahmin=d["tahmin"], p_tahmin=d["p_tahmin"], kosul=d["kosul"], getirilen=d["getirilen"],
                     model=MODEL_ADI, nicemleme=("TEST" if TEST else NICEMLEME), sicaklik=0,
                     girdi_token=n_girdi, cikti_token=n_cikti, sure_sn=round(sure, 1),
                     yari_kesik=(n_cikti >= MAKS_YENI), yanit=yanit)
        with open(YANIT, "a", encoding="utf-8") as f:             # her yanıt hemen diske
            f.write(json.dumps(kayit, ensure_ascii=False) + "\n")
        with open(os.path.join(CIKTI, "metin", f"{d['akis_id']}__{d['kosul']}.txt"), "w", encoding="utf-8") as f:
            f.write(f"{d['akis_id']} · koşul: {d['kosul']} · model: {MODEL_ADI}\n\n{yanit}\n")
    n = min(b + PARTI, len(kalan))
    gecen = time.time() - t_bas
    print(f"  {n}/{len(kalan)} bitti · {gecen/60:.1f} dk · tahmini kalan {gecen/n*(len(kalan)-n)/60:.1f} dk", flush=True)

# ----------------------------------------------------------------- özet
df = pd.DataFrame([json.loads(l) for l in open(YANIT, encoding="utf-8")])
df["kelime"] = df["yanit"].str.split().str.len()
df["atif_sayisi"] = df["yanit"].str.count(r"\[C\d+\]")
df["uc_bolum"] = df["yanit"].apply(lambda t: all(re.search(rf"(^|\n)\W*{i}\W", t) for i in (1, 2, 3)))
df.drop(columns=["getirilen"]).to_csv(os.path.join(CIKTI, "yanitlar.csv"), index=False, encoding="utf-8-sig")
OZET = [f"LLM yanıtları — {time.strftime('%Y-%m-%d %H:%M')} · {MODEL_ADI} · {df['nicemleme'].iloc[0]} · sıcaklık 0",
        f"Yanıt: {len(df)} / {len(istemler)}", ""]
g = df.groupby("kosul").agg(n=("kelime", "size"), kelime_ort=("kelime", "mean"), atif_ort=("atif_sayisi", "mean"),
                            uc_bolum_pay=("uc_bolum", "mean"), kesik=("yari_kesik", "sum"),
                            girdi_token_ort=("girdi_token", "mean"), sure_ort=("sure_sn", "mean")).round(2)
OZET += ["Koşul bazında:", g.to_string(), "",
         "Not: norag koşulunda [C#] atfı beklenmez; varsa model uydurmuş demektir.",
         f"norag'da atıf yapan yanıt: {int((df[df.kosul == 'norag'].atif_sayisi > 0).sum())}"]
open(os.path.join(CIKTI, "ozet.txt"), "w", encoding="utf-8").write("\n".join(OZET) + "\n")
print("\n" + "\n".join(OZET))
print("\nBitti. Çıktılar:", CIKTI)
