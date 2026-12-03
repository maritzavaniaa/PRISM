"""Ubah IndoPII-Bench `data/test.jsonl` menjadi berkas uji dan label PRISM (langkah 13, D5).

Pakai (dari akar repo PRISM, HANYA setelah tag beku `v1.0.0`):
    PYTHONPATH=src .venv/bin/python evaluation/scripts/convert_indopii.py --masukan ~/prism-data-uji/indopii/test.jsonl

Aturan pemetaan ditetapkan 3 Des. 2026 sebelum data diunduh (mvp-t5.md status Langkah 13, "Data uji D5"):
- NIK, KK, dan NPWP tepat 16 digit -> `nik` positif. EMAIL (semua domain) -> `email` positif.
- PHONE seluler (setelah awalan +62/62/0 diawali 8, atau langsung diawali 8) -> `hp` positif.
  PHONE lain (telepon tetap) di luar cakupan PRISM: tidak berlabel, hanya dihitung.
- Pengecoh: BANK_ACCOUNT, CARD_NUMBER, NIP, BPJS, PASSPORT, SIM, PLATE, dan NPWP bentuk lain yang
  memuat >= 8 digit. Jenis `nik` bila >= 14 digit, `hp` bila 8-13 digit. Kurang dari 8 digit tidak dihitung.
- Label lain (NAME, ADDRESS, ...) tidak dipetakan, hanya dihitung.
- Satu dokumen = satu berkas `data/indopii/<genre>/<id>.<ext>` (.csv/.json/.log bila nama genre memuatnya,
  selain itu .txt), teks ditulis apa adanya. Baris dihitung dari offset (\\r\\n, \\r, \\n = satu pemisah).
- Satu kunci (berkas, baris, jenis) satu label; positif menang atas pengecoh sejenis di baris yang sama.

Keluaran (bawaan `<folder masukan>/konversi/`), dibaca evaluate.py --split indopii --akar-data <folder itu>:
    data/indopii/...             berkas uji
    ground_truth_eksternal.csv   label (split `indopii`)
    berkas_eksternal.csv         semua berkas, termasuk dokumen tanpa label
    ringkasan.json               SHA-256 masukan, revisi dataset, hitungan
"""

import argparse
import csv
import hashlib
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import convert_eksternal as kv  # noqa: E402  (KOLOM dan kelompok dipakai bersama)
import evaluate  # noqa: E402  (periksa_beku)

SPLIT = "indopii"
AWALAN = "data/indopii"
REVISI = "f7602967ff3f3eccece235e633cf2d43c22ad6ff"
LABEL_PENGECOH = {"BANK_ACCOUNT", "CARD_NUMBER", "NIP", "BPJS", "PASSPORT", "SIM", "PLATE"}
MIN_DIGIT_PENGECOH = 8
DIGIT_PENGECOH_NIK = 14
POLA_PEMISAH = re.compile(r"\r\n|\r|\n")


def angka(s: str) -> str:
    return re.sub(r"\D", "", s)


def bersihkan(s: str) -> str:
    return re.sub(r"[^A-Za-z0-9._-]", "_", s).strip("._") or "x"


def ekstensi(genre: str) -> str:
    g = genre.lower()
    for kunci, eks in (("csv", ".csv"), ("json", ".json"), ("log", ".log")):
        if kunci in g:
            return eks
    return ".txt"


def seluler(nilai: str) -> bool:
    d = angka(nilai)
    if nilai.strip().startswith("+") or d.startswith("62"):
        d = d[2:] if d.startswith("62") else d
    elif d.startswith("0"):
        d = d[1:]
    return d.startswith("8")


def petakan(label: str, nilai: str):
    """(jenis, label_prism, alasan) atau (None, None, alasan)."""
    if label in ("NIK", "KK"):
        return "nik", "positif", None
    if label == "NPWP" and re.fullmatch(r"\d{16}", nilai.strip()):
        return "nik", "positif", None
    if label == "EMAIL":
        return "email", "positif", None
    if label == "PHONE":
        return ("hp", "positif", None) if seluler(nilai) else (None, None, "telepon_tetap")
    if label in LABEL_PENGECOH or label == "NPWP":
        n = len(angka(nilai))
        if n < MIN_DIGIT_PENGECOH:
            return None, None, "pengecoh_pendek"
        return ("nik" if n >= DIGIT_PENGECOH_NIK else "hp"), "negatif", None
    return None, None, "diabaikan"


def ubah_dokumen(d: dict, berkas: str | None = None) -> dict:
    teks = d["text"]
    rel = berkas or f"{AWALAN}/{bersihkan(d['genre'])}/{bersihkan(d['id'])}{ekstensi(d['genre'])}"
    st = {"telepon_tetap": 0, "pengecoh_pendek": 0, "offset_salah": 0, "konflik_sekunci": 0, "melintasi_baris": 0, "diabaikan": {}}
    peta = {}
    for e in d.get("entities", []):
        if teks[e["start"] : e["end"]] != e["text"]:
            st["offset_salah"] += 1
            continue
        jenis, lab, alasan = petakan(e["label"], e["text"])
        if alasan == "diabaikan":
            st["diabaikan"][e["label"]] = st["diabaikan"].get(e["label"], 0) + 1
            continue
        if alasan:
            st[alasan] += 1
            continue
        st["melintasi_baris"] += bool(POLA_PEMISAH.search(e["text"]))
        baris = len(POLA_PEMISAH.findall(teks, 0, e["start"])) + 1
        r = {"berkas": rel, "baris": str(baris), "jenis": jenis, "label": lab, "level_diharapkan": "",
             "asal_sampel": e["label"].lower(), "kata_konteks": "", "jenis_berkas": ekstensi(d["genre"])[1:],
             "split": SPLIT, "kelompok": kv.kelompok(jenis, lab == "positif", e["text"])}  # fmt: skip
        k = (baris, jenis)
        if k not in peta:
            peta[k] = r
        elif peta[k]["label"] != lab:
            st["konflik_sekunci"] += 1
            if lab == "positif":
                peta[k] = r
    st["diabaikan"] = dict(sorted(st["diabaikan"].items()))
    label = [peta[k] for k in sorted(peta)]
    st["positif"] = sum(r["label"] == "positif" for r in label)
    st["pengecoh"] = sum(r["label"] == "negatif" for r in label)
    return {"berkas": rel, "teks": teks, "label": label, "statistik": st}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ubah IndoPII-Bench test.jsonl menjadi berkas uji dan label PRISM")
    ap.add_argument("--masukan", required=True, help="data/test.jsonl dari IndoPII-Bench")
    ap.add_argument("--keluar", default=None, help="bawaan: folder konversi/ di sebelah berkas masukan")
    a = ap.parse_args(argv)

    alasan = evaluate.periksa_beku()
    if alasan:
        print(f"DITOLAK: data IndoPII hanya boleh dibaca setelah aturan beku: {alasan}", file=sys.stderr)
        return 2
    masukan = Path(a.masukan).expanduser().resolve()
    data = masukan.read_bytes()
    keluar = Path(a.keluar).expanduser().resolve() if a.keluar else masukan.parent / "konversi"

    hasil, dipakai = [], set()
    for baris in data.decode("utf-8").splitlines():
        if not baris.strip():
            continue
        d = json.loads(baris)
        h = ubah_dokumen(d)
        rel, n = h["berkas"], 1
        while rel in dipakai:  # id kembar: beri akhiran, label ikut berkas baru
            n += 1
            dasar, titik, eks = h["berkas"].rpartition(".")
            rel = f"{dasar}_{n}.{eks}"
        if rel != h["berkas"]:
            h = ubah_dokumen(d, rel)
        dipakai.add(rel)
        hasil.append(h)

    if (keluar / AWALAN).exists():
        shutil.rmtree(keluar / AWALAN)
    for h in hasil:
        tujuan = keluar / h["berkas"]
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        with open(tujuan, "w", encoding="utf-8", newline="") as f:  # newline="": pemisah asli dipertahankan
            f.write(h["teks"])

    with open(keluar / "ground_truth_eksternal.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=kv.KOLOM, lineterminator="\n")
        w.writeheader()
        w.writerows(sorted((r for h in hasil for r in h["label"]), key=lambda r: (r["berkas"], int(r["baris"]), r["jenis"])))
    with open(keluar / "berkas_eksternal.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["berkas", "split"], lineterminator="\n")
        w.writeheader()
        w.writerows({"berkas": h["berkas"], "split": SPLIT} for h in sorted(hasil, key=lambda h: h["berkas"]))

    total = {"dokumen": len(hasil), "dokumen_tanpa_label": sum(not h["label"] for h in hasil)}
    for k in ("positif", "pengecoh", "telepon_tetap", "pengecoh_pendek", "offset_salah", "konflik_sekunci", "melintasi_baris"):
        total[k] = sum(h["statistik"][k] for h in hasil)
    diabaikan = {}
    for h in hasil:
        for k, v in h["statistik"]["diabaikan"].items():
            diabaikan[k] = diabaikan.get(k, 0) + v
    total["diabaikan"] = dict(sorted(diabaikan.items()))
    per_asal = {}
    for h in hasil:
        for r in h["label"]:
            k = f"{r['jenis']}/{r['label']}/{r['asal_sampel']}"
            per_asal[k] = per_asal.get(k, 0) + 1
    total["per_jenis_label_asal"] = dict(sorted(per_asal.items()))
    ringkasan = {"sumber": "AIbnuHibban/indopii-bench data/test.jsonl", "revisi": REVISI,
                 "sha256_masukan": hashlib.sha256(data).hexdigest(), "total": total}  # fmt: skip
    (keluar / "ringkasan.json").write_text(json.dumps(ringkasan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"keluar": str(keluar), **ringkasan}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
