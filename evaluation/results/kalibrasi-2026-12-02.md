# Hasil evaluasi: split `kalibrasi` (2026-12-02)

Berkas: 12, label: 188 (140 positif, 48 pengecoh). Waktu pindai (median 3 kali, `--min-level medium`): 0.056 detik.

## Metrik per ambang (semua jenis)

| min-level | positif | pengecoh | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 140 | 48 | 140 | 0 | 24 | 0 | 0.854 | 1.000 | 0.921 | 0.500 |
| medium | 140 | 48 | 138 | 2 | 2 | 0 | 0.986 | 0.986 | 0.986 | 0.042 |
| high | 140 | 48 | 102 | 38 | 0 | 0 | 1.000 | 0.729 | 0.843 | 0.000 |

## Per jenis

| min-level | jenis | positif | pengecoh | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|
| low | nik | 64 | 18 | 0.810 | 1.000 | 0.895 | 0.833 |
| low | hp | 47 | 21 | 1.000 | 1.000 | 1.000 | 0.000 |
| low | email | 29 | 9 | 0.763 | 1.000 | 0.866 | 1.000 |
| medium | nik | 64 | 18 | 0.970 | 1.000 | 0.985 | 0.111 |
| medium | hp | 47 | 21 | 1.000 | 0.957 | 0.978 | 0.000 |
| medium | email | 29 | 9 | 1.000 | 1.000 | 1.000 | 0.000 |
| high | nik | 64 | 18 | 1.000 | 0.938 | 0.968 | 0.000 |
| high | hp | 47 | 21 | 1.000 | 0.574 | 0.730 | 0.000 |
| high | email | 29 | 9 | 1.000 | 0.517 | 0.682 | 0.000 |

## Precision per tingkat bukti (dari pindai `--min-level low`)

| tingkat | kunci | TP | FP pengecoh | FP tak berlabel | precision |
|---|---|---|---|---|---|
| low | 24 | 2 | 22 | 0 | 0.083 |
| medium | 38 | 36 | 2 | 0 | 0.947 |
| high | 102 | 102 | 0 | 0 | 1.000 |

Kesesuaian tingkat dengan `level_diharapkan`: 51 dari 64 (0.797).

## Recall per jenis berkas (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| csv | 70 | 70 | 1.000 |
| kode | 26 | 25 | 0.962 |
| log | 15 | 15 | 1.000 |
| md | 23 | 22 | 0.957 |
| yaml | 6 | 6 | 1.000 |

## Recall per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| email | 29 | 29 | 1.000 |
| hp | 27 | 27 | 1.000 |
| hp_tanpa_awalan | 20 | 18 | 0.900 |
| kk | 7 | 7 | 1.000 |
| nik | 54 | 54 | 1.000 |
| npwp_op | 3 | 3 | 1.000 |

## Pengecoh terdeteksi per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| acak16 | 8 | 0 | 0.000 |
| bulan_salah | 3 | 2 | 0.667 |
| email_perusahaan | 9 | 0 | 0.000 |
| id_transaksi | 5 | 0 | 0.000 |
| rekening | 7 | 0 | 0.000 |
| timestamp | 13 | 0 | 0.000 |
| uuid | 3 | 0 | 0.000 |

## Baseline `\d{16}` polos (jenis nik) dibanding PRISM `medium` (jenis nik)

| metode | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| baseline | 64 | 0 | 15 | 0 | 0.810 | 1.000 | 0.895 | 0.833 |
| PRISM medium | 64 | 0 | 2 | 0 | 0.970 | 1.000 | 0.985 | 0.111 |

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

