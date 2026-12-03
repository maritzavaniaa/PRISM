"""Tes convert_eksternal.py (langkah 13): keluaran mentah LLM -> berkas uji + label.

Semua masukan di sini contoh tiruan yang ditulis dari spesifikasi prompt v1
(docs/planning/prompt-data-uji-eksternal-v1.md bagian 4), bukan isi repo prism-data-uji.
"""

import csv
import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("convert_eksternal", ROOT / "evaluation" / "scripts" / "convert_eksternal.py")
kv = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(kv)

F = "```"

CONTOH = f"""=== BERKAS: config/app.env ===
{F}env
DB_HOST=localhost
ADMIN_NIK=[[nik|nik_polos|3171012501900000]]
ADMIN_HP=[[hp|hp_awalan_62|+62 812 555 1234]]
REF=[[!nik|rekening|1234567890123456]]
{F}

=== BERKAS: data/kontak.csv ===
{F}csv
nama,hp,email
budi,[[hp|hp_tanpa_awalan|81255512345]],[[email|email_gmail|budi.uji@gmail.com]]
{F}

SELESAI: 2 berkas, 4 positif, 1 pengecoh
"""


def ubah(teks=CONTOH, nama="x_batch1"):
    return kv.ubah_batch(nama, teks)


def label_dari(hasil):
    return {(r["berkas"].split("/", 3)[3], int(r["baris"]), r["jenis"]): r for r in hasil["label"]}


# --- pemecahan blok ---


def test_pecah_blok_dan_nomor_baris_dihitung_setelah_penanda_dihapus():
    h = ubah()
    berkas = dict(h["berkas"])
    assert berkas["data/eksternal/x_batch1/config/app.env"] == [
        "DB_HOST=localhost", "ADMIN_NIK=3171012501900000", "ADMIN_HP=+62 812 555 1234", "REF=1234567890123456",
    ]  # fmt: skip
    lab = label_dari(h)
    assert set(lab) == {("config/app.env", 2, "nik"), ("config/app.env", 3, "hp"), ("config/app.env", 4, "nik"),
                        ("data/kontak.csv", 2, "hp"), ("data/kontak.csv", 2, "email")}  # fmt: skip
    assert lab[("config/app.env", 4, "nik")]["label"] == "negatif"
    assert lab[("config/app.env", 2, "nik")]["asal_sampel"] == "nik_polos"
    assert lab[("data/kontak.csv", 2, "email")]["jenis_berkas"] == "csv"


def test_pagar_bersarang_di_markdown_diambil_sampai_pagar_terakhir():
    teks = f"""=== BERKAS: README.md ===
{F}markdown
# Contoh
{F}bash
export HP=[[hp|hp_awalan_0|0812-555-1234]]
{F}
Selesai.
{F}
=== BERKAS: b.txt ===
{F}
kosong
{F}
"""
    berkas = dict(ubah(teks)["berkas"])
    assert berkas["data/eksternal/x_batch1/README.md"] == ["# Contoh", f"{F}bash", "export HP=0812-555-1234", F, "Selesai."]
    assert berkas["data/eksternal/x_batch1/b.txt"] == ["kosong"]


def test_judul_tebal_atau_berbacktick_tetap_dikenali():
    teks = f"**=== BERKAS: `src/a.py` ===**\n{F}python\nx = 1\n{F}\n"
    assert [p for p, _ in ubah(teks)["berkas"]] == ["data/eksternal/x_batch1/src/a.py"]


def test_judul_berawalan_garis_miring_dari_tombol_copy_tetap_dikenali():
    # Tombol Copy ChatGPT menulis "\=== BERKAS: ... ===" (escape Markdown). Ditemukan 3 Des. 2026.
    teks = f"\\=== BERKAS: config/app.yaml ===\n\n{F}\nhp: [[hp|x|0812-555-1234]]\n{F}\n"
    h = ubah(teks)
    assert [p for p, _ in h["berkas"]] == ["data/eksternal/x_batch1/config/app.yaml"]
    assert len(h["label"]) == 1


def test_blok_tanpa_pagar_dikeluarkan_dan_dihitung():
    teks = f"=== BERKAS: a.txt ===\ntanpa pagar\n=== BERKAS: b.txt ===\n{F}\nok\n{F}\n"
    h = ubah(teks)
    assert [p for p, _ in h["berkas"]] == ["data/eksternal/x_batch1/b.txt"]
    assert h["statistik"]["blok"] == 2 and h["statistik"]["blok_rusak"] == 1


def test_teks_setelah_selesai_tidak_masuk_berkas():
    teks = f"=== BERKAS: a.txt ===\n{F}\nisi\n{F}\nSELESAI: 1 berkas\n{F}\nsampah\n{F}\n"
    assert dict(ubah(teks)["berkas"])["data/eksternal/x_batch1/a.txt"] == ["isi"]


# --- penanda ---


def test_penanda_rusak_diganti_dan_tidak_berlabel():
    teks = f"=== BERKAS: a.txt ===\n{F}\nx [[npwp|asal|123]] y\n{F}\n"
    h = ubah(teks)
    assert dict(h["berkas"])["data/eksternal/x_batch1/a.txt"] == ["x [penanda_rusak] y"]
    assert h["label"] == [] and h["statistik"]["penanda_rusak"] == 1


@pytest.mark.parametrize(
    "penanda, nilai",
    [
        ("[[nik|nik_polos|3171012501901234]]", "3171012501901234"),  # tidak berakhiran 0000
        ("[[hp|hp_awalan_0|081234561234]]", "081234561234"),  # tanpa 555
        ("[[email|email_gmail|budi@gmail.com]]", "budi@gmail.com"),  # tanpa .uji
    ],
)
def test_positif_yang_melanggar_aturan_keamanan_disamarkan_dan_tidak_berlabel(penanda, nilai):
    teks = f"=== BERKAS: a.txt ===\n{F}\nv={penanda}\n{F}\n"
    h = ubah(teks)
    assert dict(h["berkas"])["data/eksternal/x_batch1/a.txt"] == ["v=" + "X" * len(nilai)]
    assert h["label"] == [] and h["statistik"]["melanggar_keamanan"] == 1


def test_pengecoh_tidak_dicek_aturan_keamanan():
    teks = f"=== BERKAS: a.txt ===\n{F}\nv=[[!email|email_kantor|admin@pt-abc.co.id]]\n{F}\n"
    h = ubah(teks)
    assert len(h["label"]) == 1 and h["statistik"]["melanggar_keamanan"] == 0


def test_positif_dan_pengecoh_sejenis_di_satu_baris_dihitung_positif_dan_konflik_dicatat():
    teks = f"=== BERKAS: a.txt ===\n{F}\n[[!nik|rekening|1234567890123456]] [[nik|nik_polos|3171012501900000]]\n{F}\n"
    h = ubah(teks)
    assert [r["label"] for r in h["label"]] == ["positif"]
    assert h["statistik"]["konflik_sekunci"] == 1


@pytest.mark.parametrize(
    "nilai, kelompok",
    [
        ("+62 812 555 1234", "hp_berawalan"),
        ("6281255512345", "hp_berawalan"),
        ("0812-555-1234", "hp_berawalan"),
        ("812 555 1234", "hp_tanpa_awalan"),
    ],
)
def test_kelompok_hp(nilai, kelompok):
    teks = f"=== BERKAS: a.txt ===\n{F}\n[[hp|x|{nilai}]]\n{F}\n"
    assert ubah(teks)["label"][0]["kelompok"] == kelompok


def test_asal_dinormalkan():
    teks = f"=== BERKAS: a.txt ===\n{F}\n[[!nik|Nomor Rekening|1234567890123456]]\n{F}\n"
    assert ubah(teks)["label"][0]["asal_sampel"] == "nomor_rekening"


# --- path ---


@pytest.mark.parametrize(
    "path, hasil",
    [
        ("/etc/app.conf", "etc/app.conf"),
        ("../../rahasia.txt", "rahasia.txt"),
        ("./a b/c.py", "a_b/c.py"),
        ("Dockerfile", "Dockerfile"),
        ("", "berkas"),
    ],
)
def test_path_dibersihkan(path, hasil):
    assert kv.bersihkan_path(path) == hasil


def test_path_kembar_dalam_satu_batch_diberi_akhiran():
    teks = f"=== BERKAS: a.txt ===\n{F}\n1\n{F}\n=== BERKAS: a.txt ===\n{F}\n2\n{F}\n"
    assert [p for p, _ in ubah(teks)["berkas"]] == ["data/eksternal/x_batch1/a.txt", "data/eksternal/x_batch1/a_2.txt"]


def test_jenis_berkas_tanpa_ekstensi_memakai_nama():
    teks = f"=== BERKAS: Dockerfile ===\n{F}\nENV HP=[[hp|x|0812-555-1234]]\n{F}\n"
    assert ubah(teks)["label"][0]["jenis_berkas"] == "dockerfile"


# --- split per batch ---


def test_batch_dengan_lebih_dari_20_persen_penanda_dikeluarkan_dipisah():
    baik = "\n".join(f"[[hp|x|0812-555-{1000 + i}]]" for i in range(4))
    teks = f"=== BERKAS: a.txt ===\n{F}\n{baik}\n[[hp|x|081234561234]]\n{F}\n"  # 1 dari 5 = 20 %: belum lebih
    assert ubah(teks)["statistik"]["split"] == "eksternal"
    teks = f"=== BERKAS: a.txt ===\n{F}\n{baik}\n[[hp|x|081234561234]]\n[[hp|x|081234561235]]\n{F}\n"  # 2 dari 6
    h = ubah(teks)
    assert h["statistik"]["split"] == "eksternal_terpisah"
    assert {r["split"] for r in h["label"]} == {"eksternal_terpisah"}


def test_klaim_selesai_dibaca():
    assert kv.baca_klaim("x\nSELESAI: 20 berkas, 41 positif, 19 pengecoh\n") == (41, 19)
    assert kv.baca_klaim("**SELESAI:** 20 berkas, 7 positif, 0 pengecoh") == (7, 0)
    assert kv.baca_klaim("tanpa baris akhir") is None


def test_batch_dengan_penanda_kurang_dari_separuh_klaim_menjadi_tidak_berlabel():
    # Keputusan B (3 Des. 2026): 2 penanda dari klaim 10 -> tidak_berlabel, tidak dinilai.
    isi = "[[hp|x|0812-555-1234]]\n[[!hp|x|021-555-0000]]"
    teks = f"=== BERKAS: a.txt ===\n{F}\n{isi}\n{F}\nSELESAI: 1 berkas, 8 positif, 2 pengecoh\n"
    h = ubah(teks)
    assert h["statistik"]["split"] == "tidak_berlabel"
    assert h["statistik"]["klaim_positif"] == 8 and h["statistik"]["klaim_pengecoh"] == 2
    assert {r["split"] for r in h["label"]} == {"tidak_berlabel"}


def test_batch_dengan_penanda_tepat_separuh_klaim_tetap_dinilai():
    isi = "\n".join(f"[[hp|x|0812-555-{1000 + i}]]" for i in range(5))
    teks = f"=== BERKAS: a.txt ===\n{F}\n{isi}\n{F}\nSELESAI: 1 berkas, 10 positif, 0 pengecoh\n"
    assert ubah(teks)["statistik"]["split"] == "eksternal"


def test_batch_tanpa_baris_selesai_tidak_dicek_klaim():
    teks = f"=== BERKAS: a.txt ===\n{F}\n[[hp|x|0812-555-1234]]\n{F}\n"
    h = ubah(teks)
    assert h["statistik"]["split"] == "eksternal" and h["statistik"]["klaim_positif"] is None


# --- main: pengaman beku dan keluaran ---


def siapkan_mentah(tmp_path):
    mentah = tmp_path / "data-uji" / "mentah"
    mentah.mkdir(parents=True)
    (mentah / "x_batch1.md").write_text(CONTOH, encoding="utf-8")
    (mentah / "x_batch4_fail1.md").write_text(CONTOH.replace("config", "gagal"), encoding="utf-8")
    return mentah


def jalankan(tmp_path, mentah):
    return kv.main(["--mentah", str(mentah), "--keluar", str(tmp_path / "out")])


def test_main_ditolak_sebelum_aturan_beku_dan_tidak_menulis_apa_pun(tmp_path, monkeypatch):
    monkeypatch.setattr(kv.evaluate, "periksa_beku", lambda: "tag belum ada")
    mentah = siapkan_mentah(tmp_path)
    assert jalankan(tmp_path, mentah) == 2
    assert not (tmp_path / "out").exists()


def test_main_menulis_berkas_label_dan_ringkasan_serta_melewati_berkas_gagal(tmp_path, monkeypatch):
    monkeypatch.setattr(kv.evaluate, "periksa_beku", lambda: None)
    monkeypatch.setattr(kv, "commit_data", lambda mentah: ("abc123", True))
    mentah = siapkan_mentah(tmp_path)
    assert jalankan(tmp_path, mentah) == 0
    out = tmp_path / "out"
    assert (out / "data" / "eksternal" / "x_batch1" / "config" / "app.env").exists()
    assert not (out / "data" / "eksternal" / "x_batch4_fail1").exists()
    with open(out / "ground_truth_eksternal.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert list(rows[0]) == kv.KOLOM
    assert len(rows) == 5
    with open(out / "berkas_eksternal.csv", encoding="utf-8", newline="") as f:
        daftar = list(csv.DictReader(f))
    assert {d["berkas"] for d in daftar} == {"data/eksternal/x_batch1/config/app.env", "data/eksternal/x_batch1/data/kontak.csv"}
    assert {d["split"] for d in daftar} == {"eksternal"}
    r = json.loads((out / "ringkasan.json").read_text(encoding="utf-8"))
    assert r["commit_data"] == "abc123"
    assert list(r["batch"]) == ["x_batch1"] and r["dilewati"] == ["x_batch4_fail1.md"]
    assert len(r["sha256_mentah"]["x_batch1.md"]) == 64


def test_main_ditolak_bila_repo_data_belum_bersih(tmp_path, monkeypatch):
    monkeypatch.setattr(kv.evaluate, "periksa_beku", lambda: None)
    monkeypatch.setattr(kv, "commit_data", lambda mentah: ("abc123", False))
    assert jalankan(tmp_path, siapkan_mentah(tmp_path)) == 2


def test_dua_kali_jalan_hasilnya_sama(tmp_path, monkeypatch):
    monkeypatch.setattr(kv.evaluate, "periksa_beku", lambda: None)
    monkeypatch.setattr(kv, "commit_data", lambda mentah: ("abc123", True))
    mentah = siapkan_mentah(tmp_path)
    jalankan(tmp_path, mentah)
    pertama = (tmp_path / "out" / "ground_truth_eksternal.csv").read_bytes()
    jalankan(tmp_path, mentah)
    assert (tmp_path / "out" / "ground_truth_eksternal.csv").read_bytes() == pertama


def test_bawaan_keluaran_di_folder_konversi_repo_data_bukan_repo_prism(tmp_path, monkeypatch):
    monkeypatch.setattr(kv.evaluate, "periksa_beku", lambda: None)
    monkeypatch.setattr(kv, "commit_data", lambda mentah: ("abc123", True))
    mentah = siapkan_mentah(tmp_path)
    assert kv.main(["--mentah", str(mentah)]) == 0
    konversi = tmp_path / "data-uji" / "konversi"
    assert (konversi / "ground_truth_eksternal.csv").exists() and (konversi / "ringkasan.json").exists()
    assert (konversi / "data" / "eksternal" / "x_batch1" / "config" / "app.env").exists()
    assert not (ROOT / "data" / "eksternal").exists()
