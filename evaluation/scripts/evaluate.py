"""Evaluasi PRISM (langkah 13, KF-26).

Pakai (dari akar repo):
    PYTHONPATH=src .venv-eval/bin/python evaluation/scripts/evaluate.py --split kalibrasi

Pustaka standar saja, kecuali python-stdnum (opsional, hanya untuk pembanding NIK).

Aturan beku (skema-evaluasi.md bagian 3):
- `--split kalibrasi` dipakai untuk membandingkan ambang dan aturan konteks.
- `--split uji`, `semua`, `eksternal`, dan `eksternal_terpisah` DITOLAK kecuali git tag `v1.0.0` (TAG_BEKU) ada dan `src/` sama persis
  dengan tag itu (tidak ada perubahan, termasuk yang belum di-commit).
- PRISM hanya dijalankan pada salinan berkas milik split yang diminta, jadi tidak pernah membaca
  berkas split lain.

Pencocokan: per kunci (berkas, baris, jenis). Satu kunci dihitung satu kali, berapa pun temuannya.
- positif ada temuan -> TP, tidak ada -> FN
- negatif (pengecoh) ada temuan -> FP pengecoh, tidak ada -> TN
- temuan pada kunci yang tidak punya label -> FP tak berlabel
Precision = TP / (TP + FP pengecoh + FP tak berlabel). Recall = TP / (TP + FN).
FPR = FP pengecoh / jumlah pengecoh.  ⚠️ Definisi belum dikutip dari sumber (skema-evaluasi 4.1).
"""

import argparse
import csv
import json
import os
import re
import shutil
import statistics
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

TINGKAT = ("low", "medium", "high")
POLA_16 = re.compile(r"(?<!\d)\d{16}(?!\d)", re.ASCII)
TAG_BEKU = "v1.0.0"  # tag versi = aturan dibekukan (keputusan pengguna 3 Des. 2026, menggantikan nama `aturan-beku`)
SPLIT_EKSTERNAL = ("eksternal", "eksternal_terpisah", "indopii")  # dari convert_eksternal.py dan convert_indopii.py
SPLIT_TERLARANG_SEBELUM_BEKU = ("uji", "semua") + SPLIT_EKSTERNAL

# Kriteria "hasil kurang" (mvp-t5 Langkah 13, disetujui 3 Des. 2026, ditulis sebelum data eksternal dibaca).
BATAS_K = {"K1": 0.90, "K2": 0.85, "K3": 0.90, "K4": 0.90, "K5": 0.15}


# ---------- murni: tanpa berkas, tanpa subprocess (diuji dengan hitungan tangan) ----------


def bagi(a, b):
    return None if b == 0 else a / b


def kunci_dari(baris: dict) -> tuple:
    return (baris["berkas"], int(baris["baris"]), baris["jenis"])


def tingkat_maks(temuan, min_level: str, jenis=None) -> dict:
    """{(berkas, baris, jenis): tingkat tertinggi} untuk temuan >= min_level. `temuan`: (berkas, baris, rule, tingkat)."""
    batas = TINGKAT.index(min_level)
    hasil = {}
    for berkas, baris, rule, tingkat in temuan:
        if jenis and rule != jenis:
            continue
        if TINGKAT.index(tingkat) < batas:
            continue
        k = (berkas, baris, rule)
        if k not in hasil or TINGKAT.index(tingkat) > TINGKAT.index(hasil[k]):
            hasil[k] = tingkat
    return hasil


def hitung(labels, per_kunci: dict) -> dict:
    """TP, FN, FP, TN dan metrik untuk satu himpunan label dan satu himpunan kunci-terdeteksi."""
    peta = {kunci_dari(r): r for r in labels}
    tp = fn = fp_pengecoh = tn = 0
    for k, r in peta.items():
        ada = k in per_kunci
        if r["label"] == "positif":
            tp += ada
            fn += not ada
        else:
            fp_pengecoh += ada
            tn += not ada
    fp_tak_berlabel = sum(1 for k in per_kunci if k not in peta)
    precision = bagi(tp, tp + fp_pengecoh + fp_tak_berlabel)
    recall = bagi(tp, tp + fn)
    f1 = None if precision is None or recall is None or precision + recall == 0 else 2 * precision * recall / (precision + recall)
    return {
        "positif": tp + fn, "pengecoh": fp_pengecoh + tn,
        "tp": tp, "fn": fn, "fp_pengecoh": fp_pengecoh, "fp_tak_berlabel": fp_tak_berlabel, "tn": tn,
        "precision": precision, "recall": recall, "f1": f1, "fpr": bagi(fp_pengecoh, fp_pengecoh + tn),
    }  # fmt: skip


def precision_per_tingkat(labels, per_kunci_low: dict) -> dict:
    """Precision tiap tingkat bukti: kunci dikelompokkan menurut tingkat tertingginya (dari pindai --min-level low)."""
    peta = {kunci_dari(r): r for r in labels}
    hasil = {}
    for tingkat in TINGKAT:
        tp = fp_p = fp_t = 0
        for k, t in per_kunci_low.items():
            if t != tingkat:
                continue
            if k not in peta:
                fp_t += 1
            elif peta[k]["label"] == "positif":
                tp += 1
            else:
                fp_p += 1
        hasil[tingkat] = {"n": tp + fp_p + fp_t, "tp": tp, "fp_pengecoh": fp_p, "fp_tak_berlabel": fp_t,
                          "precision": bagi(tp, tp + fp_p + fp_t)}  # fmt: skip
    return hasil


KATA_BUKAN_KONTEKS = {"kk", "npwp"}  # dicatat di kata_konteks untuk asal sampel, tetapi tidak menaikkan tingkat


def tingkat_harapan_akhir(r: dict) -> str:
    """`level_diharapkan` adalah tingkat bukti sebelum konteks (= assess_*). Tingkat akhir naik satu
    bila kata_konteks memuat kata konteks PRISM (termasuk `header:` judul kolom CSV), maksimal high."""
    level = r["level_diharapkan"]
    if not level:
        return ""
    kata = {k.removeprefix("header:") for k in r["kata_konteks"].split(",") if k}
    if kata - KATA_BUKAN_KONTEKS:
        return TINGKAT[min(TINGKAT.index(level) + 1, len(TINGKAT) - 1)]
    return level


def kesesuaian_level(labels, per_kunci_low: dict) -> dict:
    """Dari positif yang punya `level_diharapkan`: berapa yang tingkat akhirnya sama persis
    dengan tingkat harapan setelah konteks."""
    n = sesuai = 0
    for r in labels:
        if r["label"] != "positif" or not r["level_diharapkan"]:
            continue
        n += 1
        sesuai += per_kunci_low.get(kunci_dari(r)) == tingkat_harapan_akhir(r)
    return {"n": n, "sesuai": sesuai, "rasio": bagi(sesuai, n)}


def deteksi_per(labels, per_kunci: dict, kolom: str, label: str) -> dict:
    """{nilai kolom: {n, terdeteksi, rasio}} untuk label `positif` (= recall) atau `negatif` (= tingkat FP)."""
    n, ada = {}, {}
    for r in labels:
        if r["label"] != label:
            continue
        v = r[kolom] or "(kosong)"
        n[v] = n.get(v, 0) + 1
        ada[v] = ada.get(v, 0) + (kunci_dari(r) in per_kunci)
    return {v: {"n": n[v], "terdeteksi": ada[v], "rasio": bagi(ada[v], n[v])} for v in sorted(n)}


def kelompok_hp(r: dict) -> str:
    """Kolom `kelompok` (data eksternal) bila ada; data internal memakai asal_sampel."""
    if r.get("kelompok"):
        return r["kelompok"]
    return "hp_tanpa_awalan" if r["asal_sampel"] == "hp_tanpa_awalan" else "hp_berawalan"


def recall_dari(labels, per_kunci: dict, pilih):
    sub = [r for r in labels if r["label"] == "positif" and pilih(r)]
    return bagi(sum(kunci_dari(r) in per_kunci for r in sub), len(sub)), len(sub)


def kriteria(labels, per_kunci_medium: dict, salinan: Path, valid_stdnum, baseline_precision) -> dict:
    """K1-K6 pada ambang medium. `valid_stdnum` None bila python-stdnum tidak ada (K1 tidak dinilai)."""
    if valid_stdnum is None:
        k1, n1 = None, 0
    else:
        cache = {}

        def nik_valid(r):
            if r["jenis"] != "nik":
                return False
            if r["berkas"] not in cache:
                with open(salinan / r["berkas"], encoding="utf-8", errors="replace") as f:
                    cache[r["berkas"]] = f.read().splitlines()
            return any(valid_stdnum(m.group()) for m in POLA_16.finditer(cache[r["berkas"]][int(r["baris"]) - 1]))

        k1, n1 = recall_dari(labels, per_kunci_medium, nik_valid)
    k2, n2 = recall_dari(labels, per_kunci_medium, lambda r: r["jenis"] == "hp" and kelompok_hp(r) == "hp_berawalan")
    k3, n3 = recall_dari(labels, per_kunci_medium, lambda r: r["jenis"] == "email")
    semua = hitung(labels, per_kunci_medium)
    nik = hitung([r for r in labels if r["jenis"] == "nik"], {k: v for k, v in per_kunci_medium.items() if k[2] == "nik"})

    def butir(id_, uraian, nilai, n, lolos):
        return {"id": id_, "uraian": uraian, "nilai": nilai, "n": n, "lolos": None if nilai is None else lolos(nilai)}

    b = [
        butir("K1", "recall NIK valid menurut python-stdnum >= 0,90", k1, n1, lambda v: v >= BATAS_K["K1"]),
        butir("K2", "recall HP berawalan (+, 0, 62) >= 0,85", k2, n2, lambda v: v >= BATAS_K["K2"]),
        butir("K3", "recall email >= 0,90", k3, n3, lambda v: v >= BATAS_K["K3"]),
        butir("K4", "precision gabungan >= 0,90", semua["precision"], semua["tp"] + semua["fp_pengecoh"] + semua["fp_tak_berlabel"],
              lambda v: v >= BATAS_K["K4"]),
        butir("K5", "FPR pengecoh <= 0,15", semua["fpr"], semua["pengecoh"], lambda v: v <= BATAS_K["K5"]),
        butir("K6", "precision NIK PRISM > baseline \\d{16}", nik["precision"] if baseline_precision is not None else None,
              nik["tp"] + nik["fp_pengecoh"] + nik["fp_tak_berlabel"], lambda v: v > baseline_precision),
    ]  # fmt: skip
    status = [x["lolos"] for x in b]
    kurang = True if False in status else (None if None in status else False)
    return {
        "butir": b, "hasil_kurang": kurang, "baseline_precision_nik": baseline_precision,
        "recall_nik_semua": recall_dari(labels, per_kunci_medium, lambda r: r["jenis"] == "nik")[0],
        "recall_hp_tanpa_awalan": recall_dari(labels, per_kunci_medium,
                                              lambda r: r["jenis"] == "hp" and kelompok_hp(r) == "hp_tanpa_awalan")[0],
    }  # fmt: skip


def baseline_16_digit(salinan: Path, berkas) -> dict:
    """Baseline `\\d{16}` polos: kunci (berkas, baris, 'nik') untuk tiap baris yang memuat 16 digit berurutan."""
    hasil = {}
    for b in berkas:
        with open(salinan / b, encoding="utf-8", errors="replace") as f:
            for nomor, teks in enumerate(f, 1):
                if POLA_16.search(teks):
                    hasil[(b, nomor, "nik")] = "medium"
    return hasil


def bandingkan_stdnum(salinan: Path, labels, valid_stdnum, tingkat_prism, samarkan) -> dict:
    """Tabel silang stdnum x PRISM untuk tiap kandidat 16 digit di baris berlabel `nik`, dan daftar selisihnya.

    `valid_stdnum(nilai)->bool`, `tingkat_prism(nilai)->str`. PRISM dianggap "menerima" bila tingkat >= medium.
    """
    silang = {"stdnum_valid_prism_terima": 0, "stdnum_valid_prism_tolak": 0,
              "stdnum_tidak_valid_prism_terima": 0, "stdnum_tidak_valid_prism_tolak": 0}  # fmt: skip
    selisih = []
    cache = {}
    for r in labels:
        if r["jenis"] != "nik":
            continue
        b = r["berkas"]
        if b not in cache:
            with open(salinan / b, encoding="utf-8", errors="replace") as f:
                cache[b] = f.read().splitlines()
        teks = cache[b][int(r["baris"]) - 1]
        for m in POLA_16.finditer(teks):
            nilai = m.group()
            v, t = bool(valid_stdnum(nilai)), tingkat_prism(nilai)
            terima = t in ("medium", "high")
            silang[f"stdnum_{'valid' if v else 'tidak_valid'}_prism_{'terima' if terima else 'tolak'}"] += 1
            if v != terima:
                selisih.append({"berkas": b, "baris": int(r["baris"]), "label": r["label"],
                                "asal_sampel": r["asal_sampel"], "nilai": samarkan(nilai),
                                "stdnum_valid": v, "tingkat_prism": t})  # fmt: skip
    return {"tabel_silang": silang, "selisih": selisih}


# ---------- yang menyentuh berkas, git, dan subprocess ----------


def label_bawaan(split: str, akar_data):
    """Data eksternal tinggal di repo data (`<repo data>/konversi`), data internal di repo PRISM."""
    if split in SPLIT_EKSTERNAL:
        return Path(akar_data) / "ground_truth_eksternal.csv" if akar_data else None
    return ROOT / "data" / "labels" / "ground_truth.csv"


def muat_label(path, split: str) -> list:
    with open(path, encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    return [r for r in rows if split == "semua" or r["split"] == split]


def periksa_beku():
    """None bila aturan beku sah, selain itu alasan penolakan."""
    daftar = subprocess.run(["git", "tag", "--list", TAG_BEKU], cwd=ROOT, capture_output=True, text=True)
    if TAG_BEKU not in daftar.stdout.split():
        return f"tag git `{TAG_BEKU}` belum ada. Bekukan aturan dulu (git tag {TAG_BEKU})."
    beda = subprocess.run(["git", "diff", "--quiet", TAG_BEKU, "--", "src"], cwd=ROOT)
    if beda.returncode != 0:
        return f"`src/` berbeda dari tag `{TAG_BEKU}`. Aturan tidak lagi beku."
    return None


def daftar_berkas(labels, akar: Path, split: str) -> list:
    """Berkas yang dipindai: semua berkas berlabel, ditambah (data eksternal) semua berkas di
    `berkas_eksternal.csv` dengan split yang sama, termasuk yang tanpa label. Tanpa itu, salah lapor
    di berkas tanpa label tidak pernah terhitung (perbaikan 3 Des. 2026)."""
    berkas = {r["berkas"] for r in labels}
    path = Path(akar) / "berkas_eksternal.csv"
    if path.exists():
        with open(path, encoding="utf-8", newline="") as f:
            berkas |= {d["berkas"] for d in csv.DictReader(f) if d["split"] == split}
    return sorted(berkas)


def buat_salinan(labels, tujuan: Path, akar: Path = ROOT, berkas=None):
    berkas = sorted({r["berkas"] for r in labels}) if berkas is None else berkas
    for b in berkas:
        (tujuan / b).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(Path(akar) / b, tujuan / b)
    return berkas


def jalankan_prism(salinan: Path, min_level: str):
    """Jalankan PRISM pada salinan. Kembalikan (daftar temuan, detik)."""
    keluar = salinan / "_laporan.json"
    env = {**os.environ, "PYTHONPATH": str(ROOT / "src")}
    mulai = time.perf_counter()
    r = subprocess.run(
        [sys.executable, "-m", "prism", "scan", "data", "--min-level", min_level, "--json", "--output", str(keluar)],
        cwd=salinan, env=env, capture_output=True, text=True,
    )  # fmt: skip
    detik = time.perf_counter() - mulai
    if r.returncode not in (0, 1):
        raise RuntimeError(f"PRISM exit {r.returncode}: {r.stderr.strip()[:300]}")
    laporan = json.loads(keluar.read_text(encoding="utf-8"))
    temuan = [(f["location"]["file"], f["location"]["line"], f["rule_id"], f["level"]) for f in laporan["findings"]]
    return temuan, detik


def sel(x):
    return "-" if x is None else f"{x:.3f}"


def ke_markdown(h: dict) -> str:
    o = [f"# Hasil evaluasi: split `{h['split']}` ({h['tanggal']})", "",
         f"Berkas: {h['jumlah_berkas']}, label: {h['jumlah_label']} ({h['positif']} positif, {h['pengecoh']} pengecoh). "
         f"Waktu pindai (median 3 kali, `--min-level medium`): {h['waktu_detik']:.3f} detik.", "",
         "## Metrik per ambang (semua jenis)", "",
         "| min-level | positif | pengecoh | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for t in TINGKAT:
        m = h["per_ambang"][t]["semua"]
        o.append(f"| {t} | {m['positif']} | {m['pengecoh']} | {m['tp']} | {m['fn']} | {m['fp_pengecoh']} | {m['fp_tak_berlabel']} "
                 f"| {sel(m['precision'])} | {sel(m['recall'])} | {sel(m['f1'])} | {sel(m['fpr'])} |")  # fmt: skip
    o += ["", "## Per jenis", "", "| min-level | jenis | positif | pengecoh | precision | recall | F1 | FPR |", "|---|---|---|---|---|---|---|---|"]
    for t in TINGKAT:
        for j in ("nik", "hp", "email"):
            m = h["per_ambang"][t][j]
            o.append(f"| {t} | {j} | {m['positif']} | {m['pengecoh']} | {sel(m['precision'])} | {sel(m['recall'])} | {sel(m['f1'])} | {sel(m['fpr'])} |")  # fmt: skip
    o += ["", "## Precision per tingkat bukti (dari pindai `--min-level low`)", "", "| tingkat | kunci | TP | FP pengecoh | FP tak berlabel | precision |", "|---|---|---|---|---|---|"]
    for t in TINGKAT:
        m = h["precision_per_tingkat"][t]
        o.append(f"| {t} | {m['n']} | {m['tp']} | {m['fp_pengecoh']} | {m['fp_tak_berlabel']} | {sel(m['precision'])} |")
    k = h["kesesuaian_level"]
    o += ["", f"Kesesuaian tingkat dengan `level_diharapkan`: {k['sesuai']} dari {k['n']} ({sel(k['rasio'])}).", ""]
    for judul, kunci, label in (("Recall per jenis berkas (medium)", "recall_per_jenis_berkas", "positif"),
                                ("Recall per asal sampel (medium)", "recall_per_asal_sampel", "positif"),
                                ("Pengecoh terdeteksi per asal sampel (medium)", "fp_per_asal_sampel", "negatif")):  # fmt: skip
        o += [f"## {judul}", "", "| nilai | n | terdeteksi | rasio |", "|---|---|---|---|"]
        for v, m in h[kunci].items():
            o.append(f"| {v} | {m['n']} | {m['terdeteksi']} | {sel(m['rasio'])} |")
        o.append("")
    b = h["baseline_16_digit"]
    o += ["## Baseline `\\d{16}` polos (jenis nik) dibanding PRISM `medium` (jenis nik)", "",
          "| metode | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |", "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for nama, m in (("baseline", b["baseline"]), ("PRISM medium", b["prism_medium"])):
        o.append(f"| {nama} | {m['tp']} | {m['fn']} | {m['fp_pengecoh']} | {m['fp_tak_berlabel']} | {sel(m['precision'])} | {sel(m['recall'])} | {sel(m['f1'])} | {sel(m['fpr'])} |")  # fmt: skip
    o.append("")
    s = h["stdnum"]
    if s is None:
        o += ["## python-stdnum", "", "Tidak dijalankan (python-stdnum belum terpasang).", ""]
    else:
        o += ["## python-stdnum dibanding `assess_nik` (kandidat 16 digit di baris berlabel nik)", "", "| | PRISM terima (>= medium) | PRISM tolak |", "|---|---|---|",
              f"| stdnum valid | {s['tabel_silang']['stdnum_valid_prism_terima']} | {s['tabel_silang']['stdnum_valid_prism_tolak']} |",
              f"| stdnum tidak valid | {s['tabel_silang']['stdnum_tidak_valid_prism_terima']} | {s['tabel_silang']['stdnum_tidak_valid_prism_tolak']} |",
              "", f"Selisih: {len(s['selisih'])} kandidat (nilai disamarkan).", ""]  # fmt: skip
        if s["selisih"]:
            o += ["| berkas | baris | label | asal sampel | nilai | stdnum | tingkat PRISM |", "|---|---|---|---|---|---|---|"]
            for d in s["selisih"]:
                o.append(f"| {d['berkas']} | {d['baris']} | {d['label']} | {d['asal_sampel']} | {d['nilai']} | {'valid' if d['stdnum_valid'] else 'tidak valid'} | {d['tingkat_prism']} |")  # fmt: skip
            o.append("")
    k = h["kriteria"]
    kesimpulan = {True: "**hasil kurang**", False: "tidak kurang (semua kriteria lolos)", None: "belum lengkap (ada kriteria yang tidak bisa dinilai)"}
    o += ["## Kriteria \"hasil kurang\" (ambang medium; disetujui 3 Des. 2026)", "",
          "| kriteria | uraian | n | nilai | lolos |", "|---|---|---|---|---|"]  # fmt: skip
    for x in k["butir"]:
        o.append(f"| {x['id']} | {x['uraian']} | {x['n']} | {sel(x['nilai'])} | {'-' if x['lolos'] is None else ('ya' if x['lolos'] else 'TIDAK')} |")
    o += ["", f"Baseline precision NIK: {sel(k['baseline_precision_nik'])}. Recall semua NIK: {sel(k['recall_nik_semua'])}. "
          f"Recall HP tanpa awalan (dilaporkan, tidak dinilai): {sel(k['recall_hp_tanpa_awalan'])}.", "",
          f"Kesimpulan: {kesimpulan[k['hasil_kurang']]}.", ""]  # fmt: skip
    return "\n".join(o)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Evaluasi PRISM terhadap ground_truth.csv")
    ap.add_argument("--split", required=True, choices=("kalibrasi", "uji", "semua") + SPLIT_EKSTERNAL)
    ap.add_argument("--label", default=None, help="bawaan: data/labels/ground_truth.csv, atau <akar-data>/ground_truth_eksternal.csv")
    ap.add_argument("--akar-data", default=None, help="folder konversi/ di repo data; wajib untuk split eksternal")
    ap.add_argument("--keluar", default=str(ROOT / "evaluation" / "results"))
    ap.add_argument("--tanggal", default=date.today().isoformat())
    a = ap.parse_args(argv)

    if a.split in SPLIT_TERLARANG_SEBELUM_BEKU:
        alasan = periksa_beku()
        if alasan:
            print(f"DITOLAK: split `{a.split}` hanya boleh dijalankan setelah aturan beku: {alasan}", file=sys.stderr)
            return 2

    akar = Path(a.akar_data).expanduser().resolve() if a.akar_data else ROOT
    path_label = a.label or label_bawaan(a.split, a.akar_data and akar)
    if path_label is None:
        print(f"Split `{a.split}` butuh --akar-data (folder konversi/ di repo data).", file=sys.stderr)
        return 2
    labels = muat_label(path_label, a.split)
    if not labels:
        print(f"Tidak ada label untuk split `{a.split}`.", file=sys.stderr)
        return 2

    with tempfile.TemporaryDirectory() as tmp:
        salinan = Path(tmp)
        berkas = buat_salinan(labels, salinan, akar, daftar_berkas(labels, akar, a.split))
        temuan = {}
        for t in TINGKAT:
            temuan[t], _ = jalankan_prism(salinan, t)
        waktu = statistics.median(jalankan_prism(salinan, "medium")[1] for _ in range(3))

        per_kunci = {t: tingkat_maks(temuan[t], t) for t in TINGKAT}
        per_ambang = {t: {"semua": hitung(labels, per_kunci[t])} for t in TINGKAT}
        for t in TINGKAT:
            for j in ("nik", "hp", "email"):
                sub = [r for r in labels if r["jenis"] == j]
                per_ambang[t][j] = hitung(sub, {k: v for k, v in per_kunci[t].items() if k[2] == j})

        nik = [r for r in labels if r["jenis"] == "nik"]
        pk_med = per_kunci["medium"]
        try:
            from stdnum.id import nik as stdnum_nik

            from prism.rules import assess_nik
            from prism.report import mask

            std = bandingkan_stdnum(salinan, labels, stdnum_nik.is_valid, assess_nik, mask)
            valid_stdnum = stdnum_nik.is_valid
        except ImportError:
            std = valid_stdnum = None
        baseline = hitung(nik, baseline_16_digit(salinan, berkas))
        krit = kriteria(labels, pk_med, salinan, valid_stdnum, baseline["precision"])

        hasil = {
            "split": a.split, "tanggal": a.tanggal, "jumlah_berkas": len(berkas), "jumlah_label": len(labels),
            "positif": sum(r["label"] == "positif" for r in labels), "pengecoh": sum(r["label"] == "negatif" for r in labels),
            "waktu_detik": waktu, "per_ambang": per_ambang,
            "precision_per_tingkat": precision_per_tingkat(labels, per_kunci["low"]),
            "kesesuaian_level": kesesuaian_level(labels, per_kunci["low"]),
            "recall_per_jenis_berkas": deteksi_per(labels, pk_med, "jenis_berkas", "positif"),
            "recall_per_asal_sampel": deteksi_per(labels, pk_med, "asal_sampel", "positif"),
            "fp_per_asal_sampel": deteksi_per(labels, pk_med, "asal_sampel", "negatif"),
            "baseline_16_digit": {
                "baseline": baseline,
                "prism_medium": hitung(nik, {k: v for k, v in pk_med.items() if k[2] == "nik"}),
            },
            "stdnum": std,
            "kriteria": krit,
        }  # fmt: skip

    keluar = Path(a.keluar)
    keluar.mkdir(parents=True, exist_ok=True)
    nama = f"{a.split}-{a.tanggal}"
    (keluar / f"{nama}.json").write_text(json.dumps(hasil, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")
    (keluar / f"{nama}.md").write_text(ke_markdown(hasil) + "\n", encoding="utf-8")
    print(f"Ditulis: {keluar / (nama + '.json')} dan {keluar / (nama + '.md')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
