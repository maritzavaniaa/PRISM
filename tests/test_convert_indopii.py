"""Tes convert_indopii.py (langkah 13, D5): IndoPII-Bench JSONL -> berkas uji + label.

Semua masukan di sini contoh tiruan yang ditulis dari format di README IndoPII-Bench
(`{"id", "genre", "text", "entities": [{"label", "start", "end", "text"}]}`), bukan isi dataset.
Aturan pemetaan: mvp-t5.md status Langkah 13, "Data uji D5".
"""

import csv
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("convert_indopii", ROOT / "evaluation" / "scripts" / "convert_indopii.py")
ki = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ki)


def dok(teks, entitas, id_="d-000", genre="chat_cs"):
    ent = []
    for label, nilai in entitas:
        awal = teks.index(nilai)
        ent.append({"label": label, "start": awal, "end": awal + len(nilai), "text": nilai})
    return {"id": id_, "genre": genre, "text": teks, "entities": ent}


def labels(hasil):
    return {(r["baris"], r["jenis"], r["label"], r["asal_sampel"]) for r in hasil["label"]}


# --- pemetaan positif ---


def test_nik_kk_dan_npwp_16_digit_menjadi_nik_positif():
    d = dok("NIK 3171012501900000\nKK 3171010101090000\nNPWP 3171012501900001",
            [("NIK", "3171012501900000"), ("KK", "3171010101090000"), ("NPWP", "3171012501900001")])  # fmt: skip
    assert labels(ki.ubah_dokumen(d)) == {("1", "nik", "positif", "nik"), ("2", "nik", "positif", "kk"),
                                         ("3", "nik", "positif", "npwp")}  # fmt: skip


@pytest.mark.parametrize("nilai", ["+62 812-3456-7890", "6281234567890", "081234567890", "812 3456 7890"])
def test_phone_seluler_menjadi_hp_positif(nilai):
    h = ki.ubah_dokumen(dok(f"hubungi {nilai}", [("PHONE", nilai)]))
    assert labels(h) == {("1", "hp", "positif", "phone")}


@pytest.mark.parametrize("nilai", ["(021) 5551234", "021-5551234", "+62 21 5551234"])
def test_telepon_tetap_tidak_berlabel_dan_dihitung(nilai):
    h = ki.ubah_dokumen(dok(f"kantor {nilai}", [("PHONE", nilai)]))
    assert h["label"] == [] and h["statistik"]["telepon_tetap"] == 1


def test_email_semua_domain_positif():
    d = dok("a rina@gmail.com b budi.s@perusahaan.co.id", [("EMAIL", "rina@gmail.com"), ("EMAIL", "budi.s@perusahaan.co.id")])
    h = ki.ubah_dokumen(d)
    assert labels(h) == {("1", "email", "positif", "email")}
    assert {r["kelompok"] for r in h["label"]} == {"email"}


def test_kelompok_hp_dari_nilai():
    d = dok("x 081234567890\ny 812 3456 7890", [("PHONE", "081234567890"), ("PHONE", "812 3456 7890")])
    assert {(r["baris"], r["kelompok"]) for r in ki.ubah_dokumen(d)["label"]} == {("1", "hp_berawalan"), ("2", "hp_tanpa_awalan")}


# --- pengecoh ---


def test_nomor_lain_menjadi_pengecoh_nik_atau_hp_menurut_jumlah_digit():
    d = dok("kartu 4111 1111 1111 1111\nrek 1234567890\nnip 198501012010011001\nnpwp 01.234.567.8-901.000",
            [("CARD_NUMBER", "4111 1111 1111 1111"), ("BANK_ACCOUNT", "1234567890"),
             ("NIP", "198501012010011001"), ("NPWP", "01.234.567.8-901.000")])  # fmt: skip
    assert labels(ki.ubah_dokumen(d)) == {("1", "nik", "negatif", "card_number"), ("2", "hp", "negatif", "bank_account"),
                                         ("3", "nik", "negatif", "nip"), ("4", "nik", "negatif", "npwp")}  # fmt: skip


def test_pengecoh_kurang_dari_8_digit_tidak_dihitung():
    d = dok("plat B 1234 ABC paspor A1234567", [("PLATE", "B 1234 ABC"), ("PASSPORT", "A1234567")])
    h = ki.ubah_dokumen(d)
    assert h["label"] == [] and h["statistik"]["pengecoh_pendek"] == 2


def test_label_lain_diabaikan_dan_dihitung():
    h = ki.ubah_dokumen(dok("Rina Wulandari tinggal di Jl. Mawar 5", [("NAME", "Rina Wulandari"), ("ADDRESS", "Jl. Mawar 5")]))
    assert h["label"] == [] and h["statistik"]["diabaikan"] == {"ADDRESS": 1, "NAME": 1}


def test_positif_menang_atas_pengecoh_sejenis_di_baris_yang_sama():
    d = dok("nik 3171012501900000 rek 1234567890123456", [("NIK", "3171012501900000"), ("BANK_ACCOUNT", "1234567890123456")])
    h = ki.ubah_dokumen(d)
    assert labels(h) == {("1", "nik", "positif", "nik")} and h["statistik"]["konflik_sekunci"] == 1


# --- baris dan berkas ---


@pytest.mark.parametrize("pemisah", ["\n", "\r\n", "\r"])
def test_nomor_baris_dari_offset_untuk_tiap_jenis_pemisah(pemisah):
    teks = pemisah.join(["baris satu", "baris dua", "nik 3171012501900000"])
    assert labels(ki.ubah_dokumen(dok(teks, [("NIK", "3171012501900000")]))) == {("3", "nik", "positif", "nik")}


def test_offset_yang_tidak_cocok_dengan_teks_dilewati_dan_dihitung():
    d = {"id": "x", "genre": "chat", "text": "nik 3171012501900000",
         "entities": [{"label": "NIK", "start": 0, "end": 3, "text": "3171012501900000"}]}  # fmt: skip
    h = ki.ubah_dokumen(d)
    assert h["label"] == [] and h["statistik"]["offset_salah"] == 1


@pytest.mark.parametrize(
    "genre, ekstensi",
    [("csv", ".csv"), ("structured_csv", ".csv"), ("json", ".json"), ("logs", ".log"), ("chat_cs", ".txt"), ("form", ".txt")],
)
def test_ekstensi_menurut_genre(genre, ekstensi):
    h = ki.ubah_dokumen(dok("isi", [], id_="b1/x-001", genre=genre))
    assert h["berkas"] == f"data/indopii/{ki.bersihkan(genre)}/b1_x-001{ekstensi}"


def test_teks_ditulis_apa_adanya():
    teks = "a\r\nb\rc\n"
    assert ki.ubah_dokumen(dok(teks, []))["teks"] == teks


# --- main ---


def siapkan(tmp_path):
    masukan = tmp_path / "indopii" / "test.jsonl"
    masukan.parent.mkdir(parents=True)
    baris = [dok("nik 3171012501900000", [("NIK", "3171012501900000")], id_="a-1"),
             dok("tidak ada data pribadi di sini", [], id_="a-2", genre="news")]  # fmt: skip
    masukan.write_text("\n".join(json.dumps(b) for b in baris) + "\n", encoding="utf-8")
    return masukan


def test_main_ditolak_sebelum_aturan_beku(tmp_path, monkeypatch):
    monkeypatch.setattr(ki.evaluate, "periksa_beku", lambda: "tag belum ada")
    masukan = siapkan(tmp_path)
    assert ki.main(["--masukan", str(masukan)]) == 2
    assert not (masukan.parent / "konversi").exists()


def test_main_menulis_label_daftar_berkas_termasuk_tanpa_label_dan_ringkasan(tmp_path, monkeypatch):
    monkeypatch.setattr(ki.evaluate, "periksa_beku", lambda: None)
    masukan = siapkan(tmp_path)
    assert ki.main(["--masukan", str(masukan)]) == 0
    k = masukan.parent / "konversi"
    with open(k / "ground_truth_eksternal.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert [(r["berkas"], r["jenis"], r["split"]) for r in rows] == [("data/indopii/chat_cs/a-1.txt", "nik", "indopii")]
    with open(k / "berkas_eksternal.csv", encoding="utf-8", newline="") as f:
        daftar = sorted((d["berkas"], d["split"]) for d in csv.DictReader(f))
    assert daftar == [("data/indopii/chat_cs/a-1.txt", "indopii"), ("data/indopii/news/a-2.txt", "indopii")]
    assert (k / "data/indopii/news/a-2.txt").read_text(encoding="utf-8") == "tidak ada data pribadi di sini"
    r = json.loads((k / "ringkasan.json").read_text(encoding="utf-8"))
    assert len(r["sha256_masukan"]) == 64 and r["total"]["dokumen"] == 2 and r["total"]["dokumen_tanpa_label"] == 1


def test_dua_kali_jalan_hasilnya_sama(tmp_path, monkeypatch):
    monkeypatch.setattr(ki.evaluate, "periksa_beku", lambda: None)
    masukan = siapkan(tmp_path)
    ki.main(["--masukan", str(masukan)])
    pertama = (masukan.parent / "konversi" / "ground_truth_eksternal.csv").read_bytes()
    ki.main(["--masukan", str(masukan)])
    assert (masukan.parent / "konversi" / "ground_truth_eksternal.csv").read_bytes() == pertama
