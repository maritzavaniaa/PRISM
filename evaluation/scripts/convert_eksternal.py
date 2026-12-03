"""Ubah keluaran mentah LLM (repo prism-data-uji) menjadi berkas uji dan label (langkah 13).

Pakai (dari akar repo PRISM, HANYA setelah tag beku `v1.0.0`, lihat evaluate.TAG_BEKU):
    PYTHONPATH=src .venv/bin/python evaluation/scripts/convert_eksternal.py --mentah ../prism-data-uji/mentah

Format masukan: prompt v1 (docs/planning/prompt-data-uji-eksternal-v1.md bagian 4).
Aturan konversi (ditetapkan 3 Des. 2026, sebelum data dibaca):
- Satu berkas `mentah/*.md` = satu batch. Berkas yang namanya memuat `fail` dilewati.
- Blok berkas dimulai baris `=== BERKAS: path ===` (boleh bertanda **, backtick, atau `\` di depan). Isinya baris di
  antara pagar ``` PERTAMA dan pagar ``` TERAKHIR sebelum judul berikutnya, baris `SELESAI:`, atau akhir
  berkas, sehingga pagar bersarang di Markdown ikut sebagai isi. Blok tanpa dua pagar dikeluarkan.
- Penanda `[[jenis|asal|NILAI]]` (positif) dan `[[!jenis|asal|NILAI]]` (pengecoh), jenis nik/hp/email,
  diganti NILAI. Penanda lain diganti `[penanda_rusak]` dan tidak berlabel.
- Positif yang melanggar aturan keamanan (NIK tidak berakhiran 0000, HP tanpa 555, email tanpa `.uji`
  sebelum @) diganti X sepanjang nilainya dan tidak berlabel. Pengecoh tidak dicek.
- Satu kunci (berkas, baris, jenis) satu label. Bila positif dan pengecoh sejenis ada di baris yang sama,
  label positif dan konfliknya dihitung.
- Batch yang jumlah penandanya kurang dari 50 % klaim baris `SELESAI` diberi split `tidak_berlabel` dan
  tidak dinilai (keputusan B, 3 Des. 2026). Selain itu, batch yang lebih dari 20 % penandanya dikeluarkan
  (rusak + melanggar) diberi split `eksternal_terpisah`, selainnya `eksternal`.
- `berkas_eksternal.csv` mendaftar SEMUA berkas hasil konversi beserta split-nya, termasuk yang tanpa label.
- Kolom tambahan `kelompok`: nik, hp_berawalan (+, 0, atau 62 di depan), hp_tanpa_awalan, email, pengecoh.

Keluaran ditulis di repo data, bukan di repo PRISM (keputusan 3 Des. 2026), bawaan `<repo data>/konversi/`:
    data/eksternal/<batch>/...        berkas uji
    ground_truth_eksternal.csv        label
    berkas_eksternal.csv              semua berkas dan split-nya (termasuk berkas tanpa label)
    ringkasan.json                   commit repo data, SHA-256 tiap berkas mentah, statistik per batch
Evaluasi: evaluate.py --split eksternal --akar-data <repo data>/konversi
"""

import argparse
import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import evaluate  # noqa: E402  (periksa_beku dipakai bersama)

KOLOM = ["berkas", "baris", "jenis", "label", "level_diharapkan", "asal_sampel", "kata_konteks", "jenis_berkas", "split", "kelompok"]
AWALAN = "data/eksternal"
BATAS_DIKELUARKAN = 0.20

# `\` opsional di depan ===: tombol Copy ChatGPT menulis "\=== BERKAS: ... ===" (perbaikan 3 Des. 2026,
# ditemukan setelah konversi pertama; hanya pengurai yang berubah, bukan aturan PRISM).
POLA_JUDUL = re.compile(r"^\s*(?:\*\*)?\s*\\?===\s*BERKAS:\s*(.*?)\s*===\s*(?:\*\*)?\s*$")
POLA_SELESAI = re.compile(r"^\s*(?:\*\*)?\s*SELESAI\s*:")
POLA_KLAIM = re.compile(r"SELESAI\W*(\d+)\s*berkas\W*(\d+)\s*positif\W*(\d+)\s*pengecoh", re.IGNORECASE)
BATAS_KLAIM = 0.50  # keputusan B (3 Des. 2026): penanda < 50 % klaim SELESAI -> batch tidak_berlabel
POLA_PENANDA = re.compile(r"\[\[(.*?)\]\]")
POLA_PENANDA_SAH = re.compile(r"^(!?)(nik|hp|email)\|([^|]*)\|(.+)$")


# ---------- murni ----------


def pecah_blok(teks: str) -> list:
    """[(path_mentah, baris_isi atau None bila tidak bisa diurai)]."""
    baris = teks.splitlines()
    judul = [(i, m.group(1)) for i, b in enumerate(baris) if (m := POLA_JUDUL.match(b))]
    hasil = []
    for n, (i, path) in enumerate(judul):
        akhir = judul[n + 1][0] if n + 1 < len(judul) else len(baris)
        for j in range(i + 1, akhir):
            if POLA_SELESAI.match(baris[j]):
                akhir = j
                break
        pagar = [j for j in range(i + 1, akhir) if baris[j].lstrip().startswith("```")]
        hasil.append((path, baris[pagar[0] + 1 : pagar[-1]] if len(pagar) >= 2 else None))
    return hasil


def baca_klaim(teks: str):
    """(positif, pengecoh) dari baris `SELESAI: n berkas, p positif, d pengecoh`, atau None."""
    m = POLA_KLAIM.search(teks)
    return (int(m.group(2)), int(m.group(3))) if m else None


def bersihkan_path(path: str) -> str:
    path = path.strip().strip("`").replace("\\", "/")
    bagian = [re.sub(r"[^A-Za-z0-9._-]", "_", p) for p in path.split("/") if p not in ("", ".", "..")]
    return "/".join(bagian) or "berkas"


def jenis_berkas(path: str) -> str:
    nama = path.rsplit("/", 1)[-1]
    return nama.rsplit(".", 1)[1].lower() if "." in nama.strip(".") else nama.lower()


def angka(nilai: str) -> str:
    return re.sub(r"\D", "", nilai)


def aman(jenis: str, nilai: str) -> bool:
    if jenis == "nik":
        return len(angka(nilai)) == 16 and angka(nilai).endswith("0000")
    if jenis == "hp":
        return "555" in angka(nilai)
    lokal = nilai.strip().rsplit("@", 1)[0] if "@" in nilai else ""
    return lokal.lower().endswith(".uji")


def kelompok(jenis: str, positif: bool, nilai: str) -> str:
    if not positif:
        return "pengecoh"
    if jenis == "hp":
        d = angka(nilai)
        return "hp_berawalan" if nilai.strip().startswith("+") or d.startswith(("0", "62")) else "hp_tanpa_awalan"
    return jenis


def normalkan_asal(asal: str) -> str:
    return re.sub(r"[^a-z0-9_]+", "_", asal.strip().lower()).strip("_") or "tanpa_asal"


def ubah_baris(teks: str):
    """(teks tanpa penanda, [(jenis, label, asal, kelompok)], jumlah rusak, jumlah melanggar)."""
    label, hitung = [], {"rusak": 0, "melanggar": 0}

    def ganti(m):
        s = POLA_PENANDA_SAH.match(m.group(1))
        if not s:
            hitung["rusak"] += 1
            return "[penanda_rusak]"
        tanda, jenis, asal, nilai = s.groups()
        positif = tanda != "!"
        if positif and not aman(jenis, nilai):
            hitung["melanggar"] += 1
            return "X" * len(nilai)
        label.append((jenis, "positif" if positif else "negatif", normalkan_asal(asal), kelompok(jenis, positif, nilai)))
        return nilai

    baru = POLA_PENANDA.sub(ganti, teks)
    return baru, label, hitung["rusak"], hitung["melanggar"]


def ubah_batch(nama: str, teks: str) -> dict:
    """{'berkas': [(path, baris)], 'label': [dict], 'statistik': dict} untuk satu batch."""
    st = {"blok": 0, "blok_rusak": 0, "penanda": 0, "penanda_rusak": 0, "melanggar_keamanan": 0, "konflik_sekunci": 0}
    berkas, peta, dipakai = [], {}, set()
    for path_mentah, isi in pecah_blok(teks):
        st["blok"] += 1
        if isi is None:
            st["blok_rusak"] += 1
            continue
        path = bersihkan_path(path_mentah)
        dasar, n = path, 1
        while path in dipakai:
            n += 1
            kepala, titik, ekor = dasar.rpartition(".")
            path = f"{kepala}_{n}.{ekor}" if titik and "/" not in ekor else f"{dasar}_{n}"
        dipakai.add(path)
        rel = f"{AWALAN}/{nama}/{path}"
        hasil_baris = []
        for nomor, b in enumerate(isi, 1):
            baru, label, rusak, melanggar = ubah_baris(b)
            st["penanda"] += len(label) + rusak + melanggar
            st["penanda_rusak"] += rusak
            st["melanggar_keamanan"] += melanggar
            hasil_baris.append(baru)
            for jenis, lab, asal, kel in label:
                kunci = (rel, nomor, jenis)
                baris_label = {"berkas": rel, "baris": str(nomor), "jenis": jenis, "label": lab, "level_diharapkan": "",
                               "asal_sampel": asal, "kata_konteks": "", "jenis_berkas": jenis_berkas(path), "split": "",
                               "kelompok": kel}  # fmt: skip
                if kunci not in peta:
                    peta[kunci] = baris_label
                elif peta[kunci]["label"] != lab:
                    st["konflik_sekunci"] += 1
                    if lab == "positif":
                        peta[kunci] = baris_label
        berkas.append((rel, hasil_baris))
    klaim = baca_klaim(teks)
    st["klaim_positif"], st["klaim_pengecoh"] = klaim if klaim else (None, None)
    dikeluarkan = st["penanda_rusak"] + st["melanggar_keamanan"]
    if klaim and sum(klaim) and st["penanda"] < BATAS_KLAIM * sum(klaim):
        st["split"] = "tidak_berlabel"  # nilai di berkas tidak ditandai: kunci jawaban tidak bisa dipercaya
    elif st["penanda"] and dikeluarkan / st["penanda"] > BATAS_DIKELUARKAN:
        st["split"] = "eksternal_terpisah"
    else:
        st["split"] = "eksternal"
    st["berkas"] = len(berkas)
    label = sorted(peta.values(), key=lambda r: (r["berkas"], int(r["baris"]), r["jenis"]))
    for r in label:
        r["split"] = st["split"]
    st["positif"] = sum(r["label"] == "positif" for r in label)
    st["pengecoh"] = sum(r["label"] == "negatif" for r in label)
    return {"berkas": berkas, "label": label, "statistik": st}


# ---------- berkas dan git ----------


def commit_data(mentah: Path):
    """(hash commit repo data, apakah folder mentah bersih dari perubahan yang belum di-commit)."""
    akar = mentah.parent
    h = subprocess.run(["git", "-C", str(akar), "rev-parse", "HEAD"], capture_output=True, text=True)
    s = subprocess.run(["git", "-C", str(akar), "status", "--porcelain", "--", str(mentah)], capture_output=True, text=True)
    if h.returncode != 0 or s.returncode != 0:
        return None, False
    return h.stdout.strip(), s.stdout.strip() == ""


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Ubah keluaran mentah LLM menjadi berkas uji dan label")
    ap.add_argument("--mentah", required=True, help="folder mentah/ di repo data")
    ap.add_argument("--keluar", default=None, help="bawaan: folder konversi/ di sebelah mentah/")
    a = ap.parse_args(argv)

    alasan = evaluate.periksa_beku()
    if alasan:
        print(f"DITOLAK: data eksternal hanya boleh dibaca setelah aturan beku: {alasan}", file=sys.stderr)
        return 2
    mentah = Path(a.mentah).expanduser().resolve()
    commit, bersih = commit_data(mentah)
    if not commit or not bersih:
        print("DITOLAK: folder mentah harus berada di repo git dan tanpa perubahan yang belum di-commit.", file=sys.stderr)
        return 2

    semua_berkas, semua_label, batch, sha, dilewati, daftar = [], [], {}, {}, [], []
    for p in sorted(mentah.glob("*.md")):
        if "fail" in p.stem.lower():
            dilewati.append(p.name)
            continue
        data = p.read_bytes()
        sha[p.name] = hashlib.sha256(data).hexdigest()
        h = ubah_batch(p.stem, data.decode("utf-8", errors="replace"))
        semua_berkas += h["berkas"]
        semua_label += h["label"]
        batch[p.stem] = h["statistik"]
        daftar += [{"berkas": rel, "split": h["statistik"]["split"]} for rel, _ in h["berkas"]]

    keluar = Path(a.keluar).expanduser().resolve() if a.keluar else mentah.parent / "konversi"
    if (keluar / AWALAN).exists():
        shutil.rmtree(keluar / AWALAN)
    for rel, isi in semua_berkas:
        tujuan = keluar / rel
        tujuan.parent.mkdir(parents=True, exist_ok=True)
        tujuan.write_text("\n".join(isi) + "\n", encoding="utf-8")

    keluar.mkdir(parents=True, exist_ok=True)
    with open(keluar / "ground_truth_eksternal.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=KOLOM, lineterminator="\n")
        w.writeheader()
        w.writerows(semua_label)

    # Semua berkas, termasuk yang tanpa label: evaluate.py memindai semuanya supaya salah lapor di
    # berkas tanpa label ikut terhitung (FP tak berlabel).
    with open(keluar / "berkas_eksternal.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["berkas", "split"], lineterminator="\n")
        w.writeheader()
        w.writerows(daftar)

    total = {k: sum(s[k] for s in batch.values()) for k in
             ("blok", "blok_rusak", "penanda", "penanda_rusak", "melanggar_keamanan", "konflik_sekunci", "positif", "pengecoh")}  # fmt: skip
    ringkasan = {"commit_data": commit, "sha256_mentah": sha, "dilewati": dilewati, "total": total, "batch": batch}
    (keluar / "ringkasan.json").write_text(json.dumps(ringkasan, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"keluar": str(keluar), "commit_data": commit, "total": total}, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
