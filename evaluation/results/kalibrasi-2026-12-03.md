# Hasil evaluasi: split `kalibrasi` (2026-12-03)

Berkas: 12, label: 188 (142 positif, 46 pengecoh). Waktu pindai (median 3 kali, `--min-level medium`): 0.053 detik.

## Metrik per ambang (semua jenis)

| min-level | positif | pengecoh | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 142 | 46 | 142 | 0 | 22 | 0 | 0.866 | 1.000 | 0.928 | 0.478 |
| medium | 142 | 46 | 142 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |
| high | 142 | 46 | 105 | 37 | 0 | 0 | 1.000 | 0.739 | 0.850 | 0.000 |

## Per jenis

| min-level | jenis | positif | pengecoh | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|
| low | nik | 66 | 16 | 0.835 | 1.000 | 0.910 | 0.812 |
| low | hp | 47 | 21 | 1.000 | 1.000 | 1.000 | 0.000 |
| low | email | 29 | 9 | 0.763 | 1.000 | 0.866 | 1.000 |
| medium | nik | 66 | 16 | 1.000 | 1.000 | 1.000 | 0.000 |
| medium | hp | 47 | 21 | 1.000 | 1.000 | 1.000 | 0.000 |
| medium | email | 29 | 9 | 1.000 | 1.000 | 1.000 | 0.000 |
| high | nik | 66 | 16 | 1.000 | 0.909 | 0.952 | 0.000 |
| high | hp | 47 | 21 | 1.000 | 0.638 | 0.779 | 0.000 |
| high | email | 29 | 9 | 1.000 | 0.517 | 0.682 | 0.000 |

## Precision per tingkat bukti (dari pindai `--min-level low`)

| tingkat | kunci | TP | FP pengecoh | FP tak berlabel | precision |
|---|---|---|---|---|---|
| low | 22 | 0 | 22 | 0 | 0.000 |
| medium | 37 | 37 | 0 | 0 | 1.000 |
| high | 105 | 105 | 0 | 0 | 1.000 |

Kesesuaian tingkat dengan `level_diharapkan`: 66 dari 66 (1.000).

## Recall per jenis berkas (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| csv | 70 | 70 | 1.000 |
| kode | 26 | 26 | 1.000 |
| log | 16 | 16 | 1.000 |
| md | 24 | 24 | 1.000 |
| yaml | 6 | 6 | 1.000 |

## Recall per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| email | 29 | 29 | 1.000 |
| hp | 27 | 27 | 1.000 |
| hp_tanpa_awalan | 20 | 20 | 1.000 |
| kk | 7 | 7 | 1.000 |
| nik | 54 | 54 | 1.000 |
| nik_bulan_salah_berkonteks | 2 | 2 | 1.000 |
| npwp_op | 3 | 3 | 1.000 |

## Pengecoh terdeteksi per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| acak16 | 8 | 0 | 0.000 |
| bulan_salah | 1 | 0 | 0.000 |
| email_perusahaan | 9 | 0 | 0.000 |
| id_transaksi | 5 | 0 | 0.000 |
| rekening | 7 | 0 | 0.000 |
| timestamp | 13 | 0 | 0.000 |
| uuid | 3 | 0 | 0.000 |

## Baseline `\d{16}` polos (jenis nik) dibanding PRISM `medium` (jenis nik)

| metode | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| baseline | 66 | 0 | 13 | 0 | 0.835 | 1.000 | 0.910 | 0.812 |
| PRISM medium | 66 | 0 | 0 | 0 | 1.000 | 1.000 | 1.000 | 0.000 |

## python-stdnum dibanding `assess_nik` (kandidat 16 digit di baris berlabel nik)

| | PRISM terima (>= medium) | PRISM tolak |
|---|---|---|
| stdnum valid | 60 | 0 |
| stdnum tidak valid | 4 | 15 |

Selisih: 4 kandidat (nilai disamarkan).

| berkas | baris | label | asal sampel | nilai | stdnum | tingkat PRISM |
|---|---|---|---|---|---|---|
| data/synthetic/layanan_publik/csv_03.csv | 5 | positif | nik | ************0000 | tidak valid | medium |
| data/synthetic/layanan_publik/csv_07.csv | 2 | positif | nik | ************0000 | tidak valid | high |
| data/synthetic/layanan_publik/csv_07.csv | 8 | positif | nik | ************0000 | tidak valid | medium |
| data/synthetic/layanan_publik/md_02.md | 6 | positif | nik | ************0000 | tidak valid | medium |

## Kriteria "hasil kurang" (ambang medium; disetujui 3 Des. 2026)

| kriteria | uraian | n | nilai | lolos |
|---|---|---|---|---|
| K1 | recall NIK valid menurut python-stdnum >= 0,90 | 60 | 1.000 | ya |
| K2 | recall HP berawalan (+, 0, 62) >= 0,85 | 27 | 1.000 | ya |
| K3 | recall email >= 0,90 | 29 | 1.000 | ya |
| K4 | precision gabungan >= 0,90 | 142 | 1.000 | ya |
| K5 | FPR pengecoh <= 0,15 | 46 | 0.000 | ya |
| K6 | precision NIK PRISM > baseline \d{16} | 66 | 1.000 | ya |

Baseline precision NIK: 0.835. Recall semua NIK: 1.000. Recall HP tanpa awalan (dilaporkan, tidak dinilai): 1.000.

Kesimpulan: tidak kurang (semua kriteria lolos).

