# PRISM

Pemindai data pribadi (PII) Indonesia di repositori kode. PRISM mencari **NIK**, **nomor HP**, dan **email pribadi**. Mulai v1.1.0 juga mencari kredensial berpola: token GitHub, access key AWS, dan *private key*. Bila dipasang di GitHub Actions, job menjadi merah saat ada temuan, sehingga data pribadi bisa dicegah masuk ke cabang utama.

- Hanya memakai pustaka standar Python. Tidak perlu memasang paket apa pun.
- Tidak mengirim apa pun lewat internet.
- Nilai yang ditemukan selalu disamarkan di log dan laporan.

## Cara pakai

Butuh Python 3.13 (versi yang diuji).

```bash
git clone https://github.com/maritzavaniaa/PRISM.git
cd PRISM
PYTHONPATH=src python3 -m prism scan /path/ke/folder
```

| Opsi | Kegunaan |
|---|---|
| `--exclude FOLDER` | Melewati satu folder (boleh diulang). Hanya folder, bukan berkas |
| `--min-level low\|medium\|high` | Tingkat keyakinan terendah yang dilaporkan. Bawaan: `medium` |
| `--json --output laporan.json` | Menulis laporan JSON (keduanya harus dipakai bersama) |

| Kode keluar | Arti |
|---|---|
| 0 | Bersih |
| 1 | Ada temuan |
| 2 | Gagal memindai |

Contoh keluaran (format: `berkas:baris:kolom`, jenis, tingkat, nilai tersamar):

```text
Memindai: .
Berkas: 1 diperiksa, 0 dilewati, 0 error

./contoh.csv:2:3  nik  medium  ************0123
./contoh.csv:2:20  hp  high  ********7890

2 temuan (nik 1, hp 1). Tidak dilaporkan: 0 kandidat low.
```

## Pasang di GitHub Actions

Simpan sebagai `.github/workflows/gerbang-pii.yml` di repositori yang ingin dijaga:

```yaml
name: gerbang-pii

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  gerbang-pii:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      - uses: actions/checkout@v7
        with:
          repository: maritzavaniaa/PRISM
          ref: v1.1.0
          path: .prism
      - uses: actions/setup-python@v7
        with:
          python-version: "3.13"
      - name: Pindai PII
        run: PYTHONPATH=.prism/src python -m prism scan . --exclude .prism
```

Job merah belum otomatis mengunci tombol merge. Untuk menguncinya, buka **Settings → Branches**, buat aturan perlindungan untuk `main`, lalu jadikan `gerbang-pii` sebagai *required status check*. Admin repositori masih bisa melewatinya kecuali opsi **Do not allow bypassing the above settings** dicentang.

## Apa yang dideteksi

| Jenis | Yang dicari | Dilaporkan pada ambang bawaan |
|---|---|---|
| NIK | Tepat 16 angka berurutan. Tanggal lahir, kode provinsi, dan kode kecamatan diperiksa. Nomor KK dan NPWP 16 digit ikut terbaca sebagai NIK | Tanggal dan provinsi sah, atau ada kata `NIK`/`KTP` di dekatnya |
| Nomor HP | Awalan `+62`, `62`, `0`, atau tanpa awalan, dengan atau tanpa spasi, titik, dan strip | Berawalan, berpola 3-4-4, atau ada kata petunjuk seperti `telp` |
| Email | Alamat email | Hanya domain penyedia pribadi ([daftarnya](src/prism/data/domain-email-pribadi.txt)) |
| Token GitHub | Awalan `ghp_`, `gho_`, `ghu_`, `ghs_`, `ghr_`, atau `github_pat_` dengan panjang tetap | Selalu `high` (v1.1.0) |
| Access key AWS | `AKIA` atau `ASIA` diikuti 16 huruf besar/angka | Selalu `high` (v1.1.0) |
| Private key | Baris `-----BEGIN ... PRIVATE KEY-----` | Selalu `high` (v1.1.0) |

Kata petunjuk dibaca dari teks di sekitar nilai pada baris yang sama dan dari judul kolom CSV/TSV. Nama berkas dan folder juga dipindai.

Yang selalu dilewati: folder `.git`, pintasan (*symlink*), berkas biner, dan berkas di atas 1 MB.

## Batasan

- NIK hasil OCR yang angkanya tertukar huruf (`0` menjadi `O`, `1` menjadi `l`) tidak terdeteksi.
- NIK yang ditulis berspasi atau berstrip tidak terdeteksi.
- Email berdomain kantor, kampus, atau instansi tidak dilaporkan.
- Nomor HP tanpa awalan dan tanpa kata petunjuk umumnya tidak dilaporkan.
- Cap waktu 16 angka dan nomor rekening berawalan `08` bisa salah dilaporkan.
- Berkas di atas 1 MB dan berkas UTF-16 dilewati tanpa membuat job merah.
- Hanya isi repositori yang diperiksa. Log CI belum dicakup.
- Kredensial terbatas pada tiga pola di atas. Kata sandi bebas dan token layanan lain tidak terdeteksi. Deteksi kredensial baru diuji secara fungsional.
- Riwayat commit tidak dipindai. Data yang sudah pernah ter-push harus dihapus dari riwayat secara terpisah.

## Hasil pengujian

Angka di bawah hanya untuk NIK, HP, dan email. Diuji pada versi `v1.0.0`, yang aturannya dibekukan sebelum data uji eksternal dibuka. Semua data berisi orang fiktif.

| Data uji | Precision | Recall | Kriteria tidak terpenuhi |
|---|---|---|---|
| Buatan empat model AI ([prism-data-uji](https://github.com/maritzavaniaa/prism-data-uji)) | 0,586 (0,996 setelah audit) | 0,978 | Precision (batas 0,90), karena sebagian nilai di kunci jawaban tidak ditandai |
| [IndoPII-Bench](https://huggingface.co/datasets/AIbnuHibban/indopii-bench) | 0,991 | 0,870 | Recall email 0,722 (batas 0,90), karena email non-pribadi sengaja tidak dilaporkan |

Rincian ada di [evaluation/results/](evaluation/results/). Berkas berakhiran `-tidak-sah` berasal dari konversi pertama yang salah membaca data dan tidak dipakai. Hasil ini bukan jaminan akurasi pada repositori nyata.

## Menjalankan tes dan evaluasi

```bash
python3 -m venv .venv
.venv/bin/pip install pytest
PYTHONPATH=src .venv/bin/python -m pytest
```

Empat tes keterlacakan kebutuhan dilewati karena membutuhkan dokumen yang tidak dipublikasikan.

Evaluasi pada data internal:

```bash
PYTHONPATH=src python3 evaluation/scripts/evaluate.py --split uji --keluar hasil-lokal
```

Evaluasi pada data eksternal buatan AI:

```bash
git clone https://github.com/maritzavaniaa/prism-data-uji.git ../prism-data-uji
PYTHONPATH=src python3 evaluation/scripts/evaluate.py --split eksternal --akar-data ../prism-data-uji/konversi --keluar hasil-lokal
```

Evaluasi eksternal hanya berjalan bila `src/` sama persis dengan tag `v1.0.0`. Pembanding NIK memakai `python-stdnum` (opsional).

## Struktur

| Folder | Isi |
|---|---|
| `src/prism/` | Pemindai |
| `tests/` | Tes otomatis |
| `data/` | Data uji rekaan dan kunci jawabannya. Sengaja berisi NIK, HP, dan email palsu |
| `evaluation/` | Skrip dan hasil evaluasi |
| `.github/workflows/` | PRISM memindai repositorinya sendiri |

## Lisensi dan sumber

Kode berlisensi [MIT](LICENSE). Daftar kode wilayah berasal dari [cahyadsn/wilayah](https://github.com/cahyadsn/wilayah) (MIT), lihat [keterangannya](src/prism/data/kode-wilayah/README.md).

Proyek skripsi. Dosen pembimbing: Warsun Najib, Dr., S.T., M.Sc.
