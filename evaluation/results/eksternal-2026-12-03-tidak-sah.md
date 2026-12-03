# Hasil evaluasi: split `eksternal` (2026-12-03)

Berkas: 62, label: 698 (529 positif, 169 pengecoh). Waktu pindai (median 3 kali, `--min-level medium`): 0.068 detik.

## Metrik per ambang (semua jenis)

| min-level | positif | pengecoh | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 529 | 169 | 529 | 0 | 83 | 1 | 0.863 | 1.000 | 0.926 | 0.491 |
| medium | 529 | 169 | 523 | 6 | 3 | 0 | 0.994 | 0.989 | 0.991 | 0.018 |
| high | 529 | 169 | 430 | 99 | 0 | 0 | 1.000 | 0.813 | 0.897 | 0.000 |

## Per jenis

| min-level | jenis | positif | pengecoh | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|
| low | nik | 174 | 73 | 0.798 | 1.000 | 0.888 | 0.603 |
| low | hp | 177 | 57 | 1.000 | 1.000 | 1.000 | 0.000 |
| low | email | 178 | 39 | 0.817 | 1.000 | 0.899 | 1.000 |
| medium | nik | 174 | 73 | 0.983 | 1.000 | 0.991 | 0.041 |
| medium | hp | 177 | 57 | 1.000 | 0.977 | 0.989 | 0.000 |
| medium | email | 178 | 39 | 1.000 | 0.989 | 0.994 | 0.000 |
| high | nik | 174 | 73 | 1.000 | 0.856 | 0.923 | 0.000 |
| high | hp | 177 | 57 | 1.000 | 0.864 | 0.927 | 0.000 |
| high | email | 178 | 39 | 1.000 | 0.719 | 0.837 | 0.000 |

## Precision per tingkat bukti (dari pindai `--min-level low`)

| tingkat | kunci | TP | FP pengecoh | FP tak berlabel | precision |
|---|---|---|---|---|---|
| low | 87 | 6 | 80 | 1 | 0.069 |
| medium | 96 | 93 | 3 | 0 | 0.969 |
| high | 430 | 430 | 0 | 0 | 1.000 |

Kesesuaian tingkat dengan `level_diharapkan`: 0 dari 0 (-).

## Recall per jenis berkas (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| csv | 94 | 93 | 0.989 |
| env | 3 | 3 | 1.000 |
| go | 3 | 3 | 1.000 |
| html | 3 | 3 | 1.000 |
| ini | 3 | 3 | 1.000 |
| java | 3 | 3 | 1.000 |
| js | 6 | 6 | 1.000 |
| json | 51 | 51 | 1.000 |
| log | 37 | 36 | 0.973 |
| md | 18 | 18 | 1.000 |
| py | 6 | 5 | 0.833 |
| sh | 3 | 3 | 1.000 |
| sql | 108 | 106 | 0.981 |
| toml | 3 | 3 | 1.000 |
| ts | 3 | 3 | 1.000 |
| tsv | 104 | 103 | 0.990 |
| txt | 25 | 25 | 1.000 |
| xml | 3 | 3 | 1.000 |
| yaml | 53 | 53 | 1.000 |

## Recall per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| email_gmail | 63 | 63 | 1.000 |
| email_hotmail | 12 | 12 | 1.000 |
| email_icloud | 26 | 26 | 1.000 |
| email_outlook | 29 | 27 | 0.931 |
| email_proton | 19 | 19 | 1.000 |
| email_yahoo | 29 | 29 | 1.000 |
| hp_0_polos | 2 | 2 | 1.000 |
| hp_62 | 9 | 9 | 1.000 |
| hp_62_polos | 2 | 2 | 1.000 |
| hp_62_spasi | 3 | 3 | 1.000 |
| hp_awalan_0 | 16 | 16 | 1.000 |
| hp_awalan_62 | 5 | 5 | 1.000 |
| hp_json | 15 | 15 | 1.000 |
| hp_plus62 | 17 | 17 | 1.000 |
| hp_polos | 1 | 1 | 1.000 |
| hp_spasi | 16 | 16 | 1.000 |
| hp_spasi_08 | 5 | 5 | 1.000 |
| hp_sql | 28 | 27 | 0.964 |
| hp_strip | 20 | 20 | 1.000 |
| hp_tanpa_awalan | 9 | 6 | 0.667 |
| hp_titik | 14 | 14 | 1.000 |
| hp_yaml | 15 | 15 | 1.000 |
| nik_dalam_kalimat | 1 | 1 | 1.000 |
| nik_dalam_kutip | 10 | 10 | 1.000 |
| nik_json | 17 | 17 | 1.000 |
| nik_label | 1 | 1 | 1.000 |
| nik_menempel | 2 | 2 | 1.000 |
| nik_polos | 96 | 96 | 1.000 |
| nik_sql | 28 | 28 | 1.000 |
| nik_tertanam | 4 | 4 | 1.000 |
| nik_yaml | 15 | 15 | 1.000 |

## Pengecoh terdeteksi per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| angka_konfigurasi | 1 | 0 | 0.000 |
| api_key | 1 | 0 | 0.000 |
| batch_id | 1 | 0 | 0.000 |
| email_contoh | 5 | 0 | 0.000 |
| email_docs | 2 | 0 | 0.000 |
| email_dokumentasi | 3 | 0 | 0.000 |
| email_kampus | 1 | 0 | 0.000 |
| email_kantor | 6 | 0 | 0.000 |
| email_noreply | 4 | 0 | 0.000 |
| email_perusahaan | 6 | 0 | 0.000 |
| email_sekolah | 4 | 0 | 0.000 |
| email_sistem | 8 | 0 | 0.000 |
| fax | 2 | 0 | 0.000 |
| hash | 4 | 0 | 0.000 |
| hash_hex | 5 | 0 | 0.000 |
| hash_sha256 | 2 | 0 | 0.000 |
| id_export | 2 | 0 | 0.000 |
| id_internal | 1 | 0 | 0.000 |
| id_sesi | 2 | 0 | 0.000 |
| id_transaksi | 4 | 0 | 0.000 |
| kartu_debit | 1 | 0 | 0.000 |
| kartu_kredit | 1 | 0 | 0.000 |
| kartu_lama | 1 | 0 | 0.000 |
| kode_area | 2 | 0 | 0.000 |
| kode_otp | 1 | 0 | 0.000 |
| kode_pos | 6 | 0 | 0.000 |
| kode_promo | 2 | 0 | 0.000 |
| kode_tiket | 1 | 0 | 0.000 |
| kode_voucher | 2 | 0 | 0.000 |
| nominal_uang | 17 | 0 | 0.000 |
| nomor_antrean | 1 | 0 | 0.000 |
| nomor_kartu | 4 | 1 | 0.250 |
| nomor_port | 4 | 0 | 0.000 |
| nomor_rekening | 1 | 0 | 0.000 |
| nomor_resi | 4 | 0 | 0.000 |
| nomor_seri | 8 | 0 | 0.000 |
| nomor_versi | 4 | 0 | 0.000 |
| ref_transaksi | 1 | 0 | 0.000 |
| rekening | 7 | 0 | 0.000 |
| session_id | 2 | 0 | 0.000 |
| telepon_kantor | 2 | 0 | 0.000 |
| telepon_rumah | 6 | 0 | 0.000 |
| timestamp | 1 | 0 | 0.000 |
| timestamp_ms | 5 | 2 | 0.400 |
| uuid | 11 | 0 | 0.000 |
| uuid_atau_id | 2 | 0 | 0.000 |
| versi | 3 | 0 | 0.000 |
| versi_semver | 4 | 0 | 0.000 |
| virtual_account | 1 | 0 | 0.000 |

## Baseline `\d{16}` polos (jenis nik) dibanding PRISM `medium` (jenis nik)

| metode | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| baseline | 174 | 0 | 44 | 0 | 0.798 | 1.000 | 0.888 | 0.603 |
| PRISM medium | 174 | 0 | 3 | 0 | 0.983 | 1.000 | 0.991 | 0.041 |

## python-stdnum dibanding `assess_nik` (kandidat 16 digit di baris berlabel nik)

| | PRISM terima (>= medium) | PRISM tolak |
|---|---|---|
| stdnum valid | 175 | 1 |
| stdnum tidak valid | 0 | 42 |

Selisih: 1 kandidat (nilai disamarkan).

| berkas | baris | label | asal sampel | nilai | stdnum | tingkat PRISM |
|---|---|---|---|---|---|---|
| data/eksternal/gemini_batch3/logs/payment_gateway_debug.log | 6 | negatif | timestamp_ms | ************0444 | valid | low |

## Kriteria "hasil kurang" (ambang medium; disetujui 3 Des. 2026)

| kriteria | uraian | n | nilai | lolos |
|---|---|---|---|---|
| K1 | recall NIK valid menurut python-stdnum >= 0,90 | 173 | 1.000 | ya |
| K2 | recall HP berawalan (+, 0, 62) >= 0,85 | 167 | 1.000 | ya |
| K3 | recall email >= 0,90 | 178 | 0.989 | ya |
| K4 | precision gabungan >= 0,90 | 526 | 0.994 | ya |
| K5 | FPR pengecoh <= 0,15 | 169 | 0.018 | ya |
| K6 | precision NIK PRISM > baseline \d{16} | 177 | 0.983 | ya |

Baseline precision NIK: 0.798. Recall semua NIK: 1.000. Recall HP tanpa awalan (dilaporkan, tidak dinilai): 0.600.

Kesimpulan: tidak kurang (semua kriteria lolos).

