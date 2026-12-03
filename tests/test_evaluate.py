"""Tes evaluate.py (langkah 13, KF-26): metrik dihitung tangan pada contoh kecil.

Contoh murni (tanpa berkas):
  label : A:1 nik positif | A:2 nik positif | A:3 nik negatif | A:4 nik negatif | A:5 hp positif
  temuan: A:1 nik, A:3 nik (pengecoh), A:9 nik (tanpa label), A:5 hp
  TP = A:1 dan A:5 = 2          FN = A:2 = 1
  FP pengecoh = A:3 = 1         TN = A:4 = 1          FP tak berlabel = A:9 = 1
  precision = 2 / (2 + 1 + 1) = 0,5      recall = 2 / 3
  F1 = 2 * 0,5 * (2/3) / (0,5 + 2/3) = 4/7      FPR = 1 / 2
"""

import importlib.util
import json
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("evaluate", ROOT / "evaluation" / "scripts" / "evaluate.py")
ev = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ev)


def label(berkas, baris, jenis, jenis_label, level="", asal="x", jenis_berkas="md", split="kalibrasi"):
    return {"berkas": berkas, "baris": str(baris), "jenis": jenis, "label": jenis_label,
            "level_diharapkan": level, "asal_sampel": asal, "kata_konteks": "", "jenis_berkas": jenis_berkas, "split": split}  # fmt: skip


LABELS = [
    label("A", 1, "nik", "positif", "high"),
    label("A", 2, "nik", "positif", "medium"),
    label("A", 3, "nik", "negatif"),
    label("A", 4, "nik", "negatif"),
    label("A", 5, "hp", "positif"),
]
TEMUAN = [("A", 1, "nik", "high"), ("A", 3, "nik", "low"), ("A", 9, "nik", "medium"), ("A", 5, "hp", "high")]


def test_hitung_dengan_tangan():
    m = ev.hitung(LABELS, ev.tingkat_maks(TEMUAN, "low"))
    assert (m["tp"], m["fn"], m["fp_pengecoh"], m["tn"], m["fp_tak_berlabel"]) == (2, 1, 1, 1, 1)
    assert (m["positif"], m["pengecoh"]) == (3, 2)
    assert m["precision"] == pytest.approx(0.5)
    assert m["recall"] == pytest.approx(2 / 3)
    assert m["f1"] == pytest.approx(4 / 7)
    assert m["fpr"] == pytest.approx(0.5)


def test_ambang_medium_membuang_temuan_low():
    # A:3 bertingkat low jadi tidak terhitung: FP pengecoh 0, TN 2. Precision = 2 / (2 + 0 + 1).
    m = ev.hitung(LABELS, ev.tingkat_maks(TEMUAN, "medium"))
    assert (m["tp"], m["fp_pengecoh"], m["tn"]) == (2, 0, 2)
    assert m["precision"] == pytest.approx(2 / 3)
    assert m["fpr"] == 0


def test_ambang_high_hanya_temuan_high():
    m = ev.hitung(LABELS, ev.tingkat_maks(TEMUAN, "high"))
    assert (m["tp"], m["fp_tak_berlabel"]) == (2, 0)  # A:9 bertingkat medium tidak lagi terhitung


def test_satu_kunci_dihitung_sekali_dengan_tingkat_tertinggi():
    temuan = [("A", 1, "nik", "low"), ("A", 1, "nik", "high"), ("A", 1, "nik", "medium")]
    assert ev.tingkat_maks(temuan, "low") == {("A", 1, "nik"): "high"}


def test_pembagian_nol_memberi_none_bukan_error():
    m = ev.hitung([label("A", 1, "nik", "positif")], {})
    assert m["precision"] is None and m["f1"] is None
    assert m["recall"] == 0
    assert ev.hitung([label("A", 1, "nik", "positif")], {("A", 1, "nik"): "high"})["fpr"] is None


def test_precision_per_tingkat_dengan_tangan():
    # Tingkat tertinggi per kunci: A:1 high (TP), A:3 low (pengecoh), A:9 medium (tak berlabel), A:5 high (TP).
    h = ev.precision_per_tingkat(LABELS, ev.tingkat_maks(TEMUAN, "low"))
    assert h["high"] == {"n": 2, "tp": 2, "fp_pengecoh": 0, "fp_tak_berlabel": 0, "precision": 1.0}
    assert (h["medium"]["n"], h["medium"]["fp_tak_berlabel"], h["medium"]["precision"]) == (1, 1, 0.0)
    assert (h["low"]["n"], h["low"]["fp_pengecoh"], h["low"]["precision"]) == (1, 1, 0.0)


def test_kesesuaian_level():
    # A:1 diharapkan high dan memang high (sesuai). A:2 diharapkan medium tetapi tidak ada temuan. A:5 tanpa harapan.
    assert ev.kesesuaian_level(LABELS, ev.tingkat_maks(TEMUAN, "low")) == {"n": 2, "sesuai": 1, "rasio": 0.5}


@pytest.mark.parametrize(
    "level, kata, jenis, diharapkan",
    [
        ("medium", "", "nik", "medium"),
        ("medium", "nik", "nik", "high"),  # konteks menaikkan satu tingkat (KF-14)
        ("medium", "header:ktp", "nik", "high"),  # judul kolom CSV juga konteks
        ("high", "ktp", "nik", "high"),  # high tidak bisa naik lagi
        ("low", "nik", "nik", "medium"),
        ("high", "kk", "nik", "high"),  # kk dan npwp dicatat, tetapi bukan kata konteks PRISM
        ("medium", "npwp", "nik", "medium"),
        ("", "nik", "nik", ""),  # tanpa harapan tetap tanpa harapan
    ],
)
def test_tingkat_harapan_akhir_memperhitungkan_konteks(level, kata, jenis, diharapkan):
    r = {**label("A", 1, jenis, "positif", level), "kata_konteks": kata}
    assert ev.tingkat_harapan_akhir(r) == diharapkan


def test_kesesuaian_level_memakai_tingkat_setelah_konteks():
    # level_diharapkan = tingkat bukti sebelum konteks. Dengan kata "nik", medium menjadi high.
    labels = [{**label("A", 1, "nik", "positif", "medium"), "kata_konteks": "nik"}]
    assert ev.kesesuaian_level(labels, {("A", 1, "nik"): "high"}) == {"n": 1, "sesuai": 1, "rasio": 1.0}
    assert ev.kesesuaian_level(labels, {("A", 1, "nik"): "medium"}) == {"n": 1, "sesuai": 0, "rasio": 0.0}


def test_label_bawaan_eksternal_di_akar_data_dan_internal_di_repo_prism(tmp_path):
    assert ev.label_bawaan("eksternal", tmp_path) == tmp_path / "ground_truth_eksternal.csv"
    assert ev.label_bawaan("eksternal_terpisah", tmp_path) == tmp_path / "ground_truth_eksternal.csv"
    assert ev.label_bawaan("indopii", tmp_path) == tmp_path / "ground_truth_eksternal.csv"
    assert ev.label_bawaan("kalibrasi", None) == ROOT / "data" / "labels" / "ground_truth.csv"
    assert ev.label_bawaan("eksternal", None) is None


def test_split_eksternal_tanpa_akar_data_ditolak(monkeypatch, capsys):
    monkeypatch.setattr(ev, "periksa_beku", lambda: None)
    monkeypatch.setattr(ev, "jalankan_prism", lambda *a, **k: pytest.fail("PRISM tidak boleh jalan"))
    assert ev.main(["--split", "eksternal"]) == 2
    assert "--akar-data" in capsys.readouterr().err


def test_daftar_berkas_eksternal_memuat_berkas_tanpa_label(tmp_path):
    # Berkas tanpa label tetap dipindai, supaya salah lapor di dalamnya terhitung sebagai FP tak berlabel.
    (tmp_path / "berkas_eksternal.csv").write_text(
        "berkas,split\nd/a.txt,eksternal\nd/kosong.txt,eksternal\nd/z.txt,tidak_berlabel\n", encoding="utf-8")  # fmt: skip
    labels = [label("d/a.txt", 1, "nik", "positif", split="eksternal")]
    assert ev.daftar_berkas(labels, tmp_path, "eksternal") == ["d/a.txt", "d/kosong.txt"]
    # Tanpa berkas daftar (data internal): hanya berkas berlabel.
    assert ev.daftar_berkas(labels, tmp_path / "tidak-ada", "kalibrasi") == ["d/a.txt"]


def test_buat_salinan_membaca_dari_akar_data(tmp_path):
    akar = tmp_path / "konversi"
    (akar / "data" / "eksternal" / "b").mkdir(parents=True)
    (akar / "data" / "eksternal" / "b" / "a.txt").write_text("isi\n", encoding="utf-8")
    tujuan = tmp_path / "salinan"
    tujuan.mkdir()
    ev.buat_salinan([label("data/eksternal/b/a.txt", 1, "nik", "positif")], tujuan, akar)
    assert (tujuan / "data" / "eksternal" / "b" / "a.txt").read_text(encoding="utf-8") == "isi\n"


# ---------- kriteria "hasil kurang" (mvp-t5 Langkah 13, disetujui 3 Des. 2026) ----------


def lab(baris, jenis, jenis_label, kelompok=""):
    return {**label("K", baris, jenis, jenis_label), "kelompok": kelompok}


def test_kriteria_dengan_hitungan_tangan(tmp_path):
    # Baris 1-2 NIK positif: baris 1 valid menurut stdnum dan terdeteksi, baris 2 tidak valid dan terlewat.
    # Baris 3-4 HP berawalan (3 terdeteksi, 4 terlewat), baris 5 HP tanpa awalan (terlewat, tidak masuk K2).
    # Baris 6 email terdeteksi. Baris 7 pengecoh nik terdeteksi (FP), baris 8 pengecoh hp tidak (TN).
    (tmp_path / "K").write_text("\n".join(["1111111111111111", "2222222222222222"] + ["x"] * 6) + "\n", encoding="utf-8")
    labels = [lab(1, "nik", "positif", "nik"), lab(2, "nik", "positif", "nik"), lab(3, "hp", "positif", "hp_berawalan"),
              lab(4, "hp", "positif", "hp_berawalan"), lab(5, "hp", "positif", "hp_tanpa_awalan"),
              lab(6, "email", "positif", "email"), lab(7, "nik", "negatif", "pengecoh"), lab(8, "hp", "negatif", "pengecoh")]  # fmt: skip
    pk = {("K", 1, "nik"): "high", ("K", 3, "hp"): "medium", ("K", 6, "email"): "medium", ("K", 7, "nik"): "medium"}
    k = ev.kriteria(labels, pk, tmp_path, lambda v: v.startswith("1"), baseline_precision=0.4)
    nilai = {x["id"]: x["nilai"] for x in k["butir"]}
    lolos = {x["id"]: x["lolos"] for x in k["butir"]}
    assert nilai["K1"] == 1.0 and lolos["K1"] is True  # 1 dari 1 NIK valid stdnum
    assert nilai["K2"] == 0.5 and lolos["K2"] is False  # 1 dari 2 HP berawalan
    assert nilai["K3"] == 1.0 and lolos["K3"] is True
    assert nilai["K4"] == pytest.approx(3 / 4) and lolos["K4"] is False  # TP 3, FP 1
    assert nilai["K5"] == 0.5 and lolos["K5"] is False  # 1 dari 2 pengecoh
    assert nilai["K6"] == 0.5 and lolos["K6"] is True  # precision NIK PRISM 1/2 > baseline 0,4
    assert k["recall_nik_semua"] == 0.5
    assert k["recall_hp_tanpa_awalan"] == 0.0
    assert k["hasil_kurang"] is True


def test_kriteria_tanpa_stdnum_k1_tidak_dinilai_dan_kesimpulan_belum_lengkap(tmp_path):
    (tmp_path / "K").write_text("1111111111111111\n", encoding="utf-8")
    labels = [lab(1, "nik", "positif", "nik")]
    k = ev.kriteria(labels, {("K", 1, "nik"): "high"}, tmp_path, None, baseline_precision=0.5)
    k1 = next(x for x in k["butir"] if x["id"] == "K1")
    assert k1["nilai"] is None and k1["lolos"] is None
    assert k["hasil_kurang"] is None


def test_kelompok_hp_tanpa_kolom_memakai_asal_sampel():
    assert ev.kelompok_hp(label("A", 1, "hp", "positif", asal="hp_tanpa_awalan")) == "hp_tanpa_awalan"
    assert ev.kelompok_hp(label("A", 1, "hp", "positif", asal="hp")) == "hp_berawalan"
    assert ev.kelompok_hp(lab(1, "hp", "positif", "hp_tanpa_awalan")) == "hp_tanpa_awalan"


def test_deteksi_per_kolom():
    labels = [label("A", 1, "nik", "positif", asal="p"), label("A", 2, "nik", "positif", asal="p"), label("A", 3, "nik", "positif", asal="q")]
    h = ev.deteksi_per(labels, {("A", 1, "nik"): "high", ("A", 3, "nik"): "high"}, "asal_sampel", "positif")
    assert h == {"p": {"n": 2, "terdeteksi": 1, "rasio": 0.5}, "q": {"n": 1, "terdeteksi": 1, "rasio": 1.0}}


def test_baseline_16_digit_hanya_menghitung_16_digit_berurutan(tmp_path):
    (tmp_path / "a.txt").write_text("kosong\n1234567890123456\n12345678901234567\nx 1234567890123456 y\n", encoding="utf-8")
    assert sorted(ev.baseline_16_digit(tmp_path, ["a.txt"])) == [("a.txt", 2, "nik"), ("a.txt", 4, "nik")]


def test_bandingkan_stdnum_tabel_silang_dan_selisih_disamarkan(tmp_path):
    (tmp_path / "a.txt").write_text("nik 1111111111111111\nnik 2222222222222222\nnik 3333333333333333\n", encoding="utf-8")
    labels = [label("a.txt", i, "nik", "positif") for i in (1, 2, 3)]
    hasil = ev.bandingkan_stdnum(
        tmp_path, labels,
        valid_stdnum=lambda v: v.startswith(("1", "2")),
        tingkat_prism=lambda v: {"1": "high", "2": "low", "3": "low"}[v[0]],
        samarkan=lambda v: "*" * 12 + v[-4:],
    )  # fmt: skip
    # baris 1: stdnum valid, PRISM terima. Baris 2: stdnum valid, PRISM tolak (selisih). Baris 3: keduanya tolak.
    assert hasil["tabel_silang"] == {"stdnum_valid_prism_terima": 1, "stdnum_valid_prism_tolak": 1,
                                     "stdnum_tidak_valid_prism_terima": 0, "stdnum_tidak_valid_prism_tolak": 1}  # fmt: skip
    assert [d["baris"] for d in hasil["selisih"]] == [2]
    assert hasil["selisih"][0]["nilai"] == "************2222"


def test_muat_label_menyaring_split(tmp_path):
    p = tmp_path / "gt.csv"
    p.write_text("berkas,baris,jenis,label,level_diharapkan,asal_sampel,kata_konteks,jenis_berkas,split\n"
                 "a,1,nik,positif,high,nik,,md,kalibrasi\nb,1,nik,positif,high,nik,,md,uji\n", encoding="utf-8")  # fmt: skip
    assert [r["berkas"] for r in ev.muat_label(p, "kalibrasi")] == ["a"]
    assert [r["berkas"] for r in ev.muat_label(p, "uji")] == ["b"]
    assert len(ev.muat_label(p, "semua")) == 2


# ---------- aturan beku ----------


def repo_git_kosong(path: Path):
    for perintah in (["git", "init", "-q"], ["git", "config", "user.email", "t@example.org"], ["git", "config", "user.name", "t"]):
        subprocess.run(perintah, cwd=path, check=True)
    (path / "src").mkdir()
    (path / "src" / "a.py").write_text("x = 1\n", encoding="utf-8")
    subprocess.run(["git", "add", "."], cwd=path, check=True)
    subprocess.run(["git", "commit", "-q", "-m", "awal"], cwd=path, check=True)


def test_periksa_beku_menolak_bila_tag_belum_ada(tmp_path, monkeypatch):
    repo_git_kosong(tmp_path)
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    assert "belum ada" in ev.periksa_beku()


def test_periksa_beku_menerima_bila_src_sama_dengan_tag(tmp_path, monkeypatch):
    repo_git_kosong(tmp_path)
    subprocess.run(["git", "tag", ev.TAG_BEKU], cwd=tmp_path, check=True)
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    assert ev.periksa_beku() is None


def test_periksa_beku_menolak_bila_src_berubah_walau_belum_di_commit(tmp_path, monkeypatch):
    repo_git_kosong(tmp_path)
    subprocess.run(["git", "tag", ev.TAG_BEKU], cwd=tmp_path, check=True)
    (tmp_path / "src" / "a.py").write_text("x = 2\n", encoding="utf-8")
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    assert "berbeda" in ev.periksa_beku()


def test_tag_beku_adalah_versi_v1_0_0():
    # Keputusan pengguna 3 Des. 2026: tag versi menandai aturan yang dibekukan.
    assert ev.TAG_BEKU == "v1.0.0"


@pytest.mark.parametrize("split", ["uji", "semua", "eksternal", "eksternal_terpisah", "indopii"])
def test_split_uji_ditolak_sebelum_beku_dan_prism_tidak_dijalankan(split, monkeypatch, capsys):
    monkeypatch.setattr(ev, "periksa_beku", lambda: "belum beku")
    monkeypatch.setattr(ev, "jalankan_prism", lambda *a, **k: pytest.fail("PRISM tidak boleh jalan"))
    assert ev.main(["--split", split]) == 2
    assert "DITOLAK" in capsys.readouterr().err


# ---------- uji ujung ke ujung pada data kecil ----------


def test_ujung_ke_ujung_dengan_hitungan_tangan(tmp_path, monkeypatch):
    # Baris 1: NIK sintetis valid berserial 0001 -> high. Baris 2: 16 digit berprovinsi 99 tanpa kata konteks -> low.
    # Berkas kedua milik split uji TIDAK boleh disalin atau dipindai.
    (tmp_path / "src").symlink_to(ROOT / "src")
    (tmp_path / "data" / "synthetic").mkdir(parents=True)
    (tmp_path / "data" / "labels").mkdir(parents=True)
    (tmp_path / "data" / "synthetic" / "k.txt").write_text("data: 3171011503900001\nlain: 9999999999999999\n", encoding="utf-8")
    (tmp_path / "data" / "synthetic" / "u.txt").write_text("data: 3171011503900001\n", encoding="utf-8")
    gt = tmp_path / "data" / "labels" / "gt.csv"
    gt.write_text("berkas,baris,jenis,label,level_diharapkan,asal_sampel,kata_konteks,jenis_berkas,split\n"
                  "data/synthetic/k.txt,1,nik,positif,high,nik,,md,kalibrasi\n"
                  "data/synthetic/k.txt,2,nik,negatif,,acak16,,md,kalibrasi\n"
                  "data/synthetic/u.txt,1,nik,positif,high,nik,,md,uji\n", encoding="utf-8")  # fmt: skip
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    keluar = tmp_path / "hasil"
    assert ev.main(["--split", "kalibrasi", "--label", str(gt), "--keluar", str(keluar), "--tanggal", "2026-01-01"]) == 0
    h = json.loads((keluar / "kalibrasi-2026-01-01.json").read_text(encoding="utf-8"))
    assert (h["jumlah_berkas"], h["jumlah_label"], h["positif"], h["pengecoh"]) == (1, 2, 1, 1)
    low, med = h["per_ambang"]["low"]["semua"], h["per_ambang"]["medium"]["semua"]
    assert (low["tp"], low["fp_pengecoh"]) == (1, 1)  # low: pengecoh ikut terdeteksi, FPR 1
    assert low["fpr"] == 1 and low["precision"] == pytest.approx(0.5)
    assert (med["tp"], med["fp_pengecoh"]) == (1, 0)  # medium: pengecoh hilang, FPR 0
    assert med["fpr"] == 0 and med["precision"] == 1 and med["recall"] == 1
    assert h["baseline_16_digit"]["baseline"]["fp_pengecoh"] == 1  # baseline \d{16} menangkap keduanya
    assert (keluar / "kalibrasi-2026-01-01.md").read_text(encoding="utf-8").startswith("# Hasil evaluasi")


def test_dua_kali_jalan_memberi_angka_sama(tmp_path, monkeypatch):
    # KN-06: semua angka sama persis. Hanya `waktu_detik` yang boleh berbeda.
    (tmp_path / "src").symlink_to(ROOT / "src")
    (tmp_path / "data" / "synthetic").mkdir(parents=True)
    (tmp_path / "data" / "synthetic" / "k.txt").write_text("data: 3171011503900001\nlain: 9999999999999999\n", encoding="utf-8")
    gt = tmp_path / "gt.csv"
    gt.write_text("berkas,baris,jenis,label,level_diharapkan,asal_sampel,kata_konteks,jenis_berkas,split\n"
                  "data/synthetic/k.txt,1,nik,positif,high,nik,,md,kalibrasi\n"
                  "data/synthetic/k.txt,2,nik,negatif,,acak16,,md,kalibrasi\n", encoding="utf-8")  # fmt: skip
    monkeypatch.setattr(ev, "ROOT", tmp_path)
    hasil = []
    for nama in ("a", "b"):
        ev.main(["--split", "kalibrasi", "--label", str(gt), "--keluar", str(tmp_path / nama), "--tanggal", "2026-01-01"])
        h = json.loads((tmp_path / nama / "kalibrasi-2026-01-01.json").read_text(encoding="utf-8"))
        h.pop("waktu_detik")
        hasil.append(h)
    assert hasil[0] == hasil[1]
