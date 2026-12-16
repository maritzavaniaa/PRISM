"""Tes kredensial berpola (v1.1.0). Contoh dirakit dari potongan supaya bukan literal kredensial."""

import pytest

from prism.cli import main

TOKEN = "gh" + "p_" + "abCD" * 9
PAT = "github" + "_pat_" + "a" * 82
AWS = "AK" + "IA" + "ABCDEFGHIJKLMNOP"
KUNCI = "-----BEGIN " + "RSA PRIVATE KEY-----"


def jalankan(tmp_path, capsys, isi):
    (tmp_path / "a.env").write_text(isi + "\n", encoding="utf-8")
    kode = main(["scan", str(tmp_path)])
    return kode, capsys.readouterr().out


@pytest.mark.parametrize(
    "nilai, jenis",
    [(TOKEN, "github_token"), (PAT, "github_token"), (AWS, "aws_key"), (KUNCI, "private_key")],
)
def test_terdeteksi_dan_disamarkan(tmp_path, capsys, nilai, jenis):
    kode, keluaran = jalankan(tmp_path, capsys, f"X={nilai}")
    assert kode == 1
    assert f"{jenis}  high" in keluaran
    assert nilai not in keluaran


@pytest.mark.parametrize(
    "nilai",
    [TOKEN[:-1], TOKEN + "x", AWS[:-1], AWS.lower(), "-----BEGIN PUBLIC KEY-----", 'password = "Rahasia123!"'],
)
def test_bentuk_lain_tidak_dilaporkan(tmp_path, capsys, nilai):
    kode, _ = jalankan(tmp_path, capsys, f"X={nilai}")
    assert kode == 0


def test_nama_berkas_berisi_token_disamarkan(tmp_path, capsys):
    (tmp_path / f"{TOKEN}.txt").write_text("kosong\n", encoding="utf-8")
    assert main(["scan", str(tmp_path)]) == 1
    assert TOKEN not in capsys.readouterr().out
