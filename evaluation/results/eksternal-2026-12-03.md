# Hasil evaluasi: split `eksternal` (2026-12-03)

Berkas: 106, label: 860 (680 positif, 180 pengecoh). Waktu pindai (median 3 kali, `--min-level medium`): 0.078 detik.

## Metrik per ambang (semua jenis)

| min-level | positif | pengecoh | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|---|---|
| low | 680 | 180 | 680 | 0 | 91 | 495 | 0.537 | 1.000 | 0.699 | 0.506 |
| medium | 680 | 180 | 665 | 15 | 4 | 465 | 0.586 | 0.978 | 0.733 | 0.022 |
| high | 680 | 180 | 560 | 120 | 0 | 456 | 0.551 | 0.824 | 0.660 | 0.000 |

## Per jenis

| min-level | jenis | positif | pengecoh | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|
| low | nik | 225 | 77 | 0.705 | 1.000 | 0.827 | 0.636 |
| low | hp | 242 | 61 | 0.535 | 1.000 | 0.697 | 0.000 |
| low | email | 213 | 42 | 0.430 | 1.000 | 0.602 | 1.000 |
| medium | nik | 225 | 77 | 0.814 | 0.956 | 0.879 | 0.052 |
| medium | hp | 242 | 61 | 0.532 | 0.988 | 0.692 | 0.000 |
| medium | email | 213 | 42 | 0.501 | 0.991 | 0.666 | 0.000 |
| high | nik | 225 | 77 | 0.836 | 0.818 | 0.827 | 0.000 |
| high | hp | 242 | 61 | 0.505 | 0.884 | 0.643 | 0.000 |
| high | email | 213 | 42 | 0.435 | 0.761 | 0.554 | 0.000 |

## Precision per tingkat bukti (dari pindai `--min-level low`)

| tingkat | kunci | TP | FP pengecoh | FP tak berlabel | precision |
|---|---|---|---|---|---|
| low | 132 | 15 | 87 | 30 | 0.114 |
| medium | 118 | 105 | 4 | 9 | 0.890 |
| high | 1016 | 560 | 0 | 456 | 0.551 |

Kesesuaian tingkat dengan `level_diharapkan`: 0 dari 0 (-).

## Recall per jenis berkas (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| csv | 142 | 141 | 0.993 |
| env | 3 | 3 | 1.000 |
| go | 3 | 3 | 1.000 |
| html | 3 | 3 | 1.000 |
| ini | 3 | 3 | 1.000 |
| java | 3 | 3 | 1.000 |
| js | 6 | 6 | 1.000 |
| json | 54 | 54 | 1.000 |
| log | 37 | 36 | 0.973 |
| md | 63 | 57 | 0.905 |
| py | 3 | 3 | 1.000 |
| sh | 3 | 3 | 1.000 |
| sql | 108 | 106 | 0.981 |
| toml | 3 | 3 | 1.000 |
| ts | 3 | 3 | 1.000 |
| tsv | 152 | 148 | 0.974 |
| txt | 34 | 33 | 0.971 |
| xml | 3 | 3 | 1.000 |
| yaml | 54 | 54 | 1.000 |

## Recall per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| email_csv_campuran | 1 | 1 | 1.000 |
| email_dokumentasi | 1 | 1 | 1.000 |
| email_edge_case | 1 | 1 | 1.000 |
| email_export | 1 | 1 | 1.000 |
| email_fixture_readme | 1 | 1 | 1.000 |
| email_gmail | 68 | 68 | 1.000 |
| email_hotmail | 14 | 14 | 1.000 |
| email_icloud | 30 | 30 | 1.000 |
| email_json_campuran | 1 | 1 | 1.000 |
| email_outlook | 34 | 32 | 0.941 |
| email_parser | 1 | 1 | 1.000 |
| email_proton | 23 | 23 | 1.000 |
| email_release | 1 | 1 | 1.000 |
| email_validasi | 1 | 1 | 1.000 |
| email_yahoo | 35 | 35 | 1.000 |
| hp_0_polos | 2 | 2 | 1.000 |
| hp_62 | 9 | 9 | 1.000 |
| hp_62_polos | 2 | 2 | 1.000 |
| hp_62_spasi | 3 | 3 | 1.000 |
| hp_awalan_0 | 36 | 36 | 1.000 |
| hp_awalan_62 | 42 | 42 | 1.000 |
| hp_csv_campuran | 1 | 1 | 1.000 |
| hp_dokumentasi | 1 | 1 | 1.000 |
| hp_edge_case | 1 | 1 | 1.000 |
| hp_export | 1 | 1 | 1.000 |
| hp_fixture_readme | 1 | 1 | 1.000 |
| hp_json | 15 | 15 | 1.000 |
| hp_json_campuran | 1 | 1 | 1.000 |
| hp_parser | 1 | 1 | 1.000 |
| hp_plus62 | 17 | 17 | 1.000 |
| hp_polos | 1 | 1 | 1.000 |
| hp_release | 1 | 1 | 1.000 |
| hp_spasi | 16 | 16 | 1.000 |
| hp_spasi_08 | 5 | 5 | 1.000 |
| hp_sql | 28 | 27 | 0.964 |
| hp_strip | 20 | 20 | 1.000 |
| hp_tanpa_awalan | 8 | 6 | 0.750 |
| hp_titik | 14 | 14 | 1.000 |
| hp_validasi | 1 | 1 | 1.000 |
| hp_yaml | 15 | 15 | 1.000 |
| nik_chat | 1 | 1 | 1.000 |
| nik_contoh | 1 | 1 | 1.000 |
| nik_csv | 1 | 1 | 1.000 |
| nik_csv_campuran | 1 | 0 | 0.000 |
| nik_dalam_kalimat | 1 | 1 | 1.000 |
| nik_dalam_kutip | 10 | 10 | 1.000 |
| nik_dokumentasi | 1 | 0 | 0.000 |
| nik_edge_case | 1 | 0 | 0.000 |
| nik_export | 1 | 0 | 0.000 |
| nik_fixture_readme | 1 | 1 | 1.000 |
| nik_formulir | 1 | 1 | 1.000 |
| nik_inline | 1 | 0 | 0.000 |
| nik_json | 18 | 18 | 1.000 |
| nik_json_campuran | 1 | 1 | 1.000 |
| nik_label | 17 | 17 | 1.000 |
| nik_menempel | 2 | 2 | 1.000 |
| nik_parser | 1 | 0 | 0.000 |
| nik_polos | 112 | 109 | 0.973 |
| nik_release | 1 | 0 | 0.000 |
| nik_sql | 28 | 28 | 1.000 |
| nik_tanpa_pemisah | 1 | 1 | 1.000 |
| nik_tertanam | 5 | 5 | 1.000 |
| nik_tsv | 1 | 1 | 1.000 |
| nik_validasi | 1 | 1 | 1.000 |
| nik_yaml | 16 | 16 | 1.000 |

## Pengecoh terdeteksi per asal sampel (medium)

| nilai | n | terdeteksi | rasio |
|---|---|---|---|
| angka_konfigurasi | 1 | 0 | 0.000 |
| api_key | 1 | 0 | 0.000 |
| batch_id | 1 | 0 | 0.000 |
| email_contoh | 6 | 0 | 0.000 |
| email_docs | 2 | 0 | 0.000 |
| email_dokumentasi | 3 | 0 | 0.000 |
| email_kampus | 1 | 0 | 0.000 |
| email_kantor | 6 | 0 | 0.000 |
| email_noreply | 4 | 0 | 0.000 |
| email_perusahaan | 6 | 0 | 0.000 |
| email_sekolah | 4 | 0 | 0.000 |
| email_sistem | 10 | 0 | 0.000 |
| fax | 2 | 0 | 0.000 |
| hash | 4 | 0 | 0.000 |
| hash_hex | 5 | 0 | 0.000 |
| hash_sha256 | 2 | 0 | 0.000 |
| id_export | 2 | 0 | 0.000 |
| id_internal | 1 | 0 | 0.000 |
| id_referensi | 1 | 0 | 0.000 |
| id_sesi | 2 | 0 | 0.000 |
| id_transaksi | 5 | 0 | 0.000 |
| kartu_debit | 1 | 0 | 0.000 |
| kartu_kredit | 1 | 0 | 0.000 |
| kartu_lama | 1 | 0 | 0.000 |
| kode_area | 2 | 0 | 0.000 |
| kode_otp | 1 | 0 | 0.000 |
| kode_pos | 6 | 0 | 0.000 |
| kode_promo | 2 | 0 | 0.000 |
| kode_tiket | 1 | 0 | 0.000 |
| kode_voucher | 2 | 0 | 0.000 |
| nominal_uang | 18 | 0 | 0.000 |
| nomor_antrean | 1 | 0 | 0.000 |
| nomor_kartu | 5 | 1 | 0.200 |
| nomor_port | 4 | 0 | 0.000 |
| nomor_rekening | 1 | 0 | 0.000 |
| nomor_resi | 4 | 0 | 0.000 |
| nomor_seri | 9 | 0 | 0.000 |
| nomor_transaksi | 1 | 1 | 1.000 |
| nomor_versi | 5 | 0 | 0.000 |
| ref_transaksi | 1 | 0 | 0.000 |
| rekening | 7 | 0 | 0.000 |
| session_id | 2 | 0 | 0.000 |
| tanggal | 1 | 0 | 0.000 |
| telepon_kantor | 2 | 0 | 0.000 |
| telepon_rumah | 7 | 0 | 0.000 |
| timestamp | 1 | 0 | 0.000 |
| timestamp_ms | 5 | 2 | 0.400 |
| uuid | 10 | 0 | 0.000 |
| uuid_atau_id | 2 | 0 | 0.000 |
| versi | 3 | 0 | 0.000 |
| versi_semver | 4 | 0 | 0.000 |
| virtual_account | 1 | 0 | 0.000 |

## Baseline `\d{16}` polos (jenis nik) dibanding PRISM `medium` (jenis nik)

| metode | TP | FN | FP pengecoh | FP tak berlabel | precision | recall | F1 | FPR |
|---|---|---|---|---|---|---|---|---|
| baseline | 225 | 0 | 49 | 45 | 0.705 | 1.000 | 0.827 | 0.636 |
| PRISM medium | 215 | 10 | 4 | 45 | 0.814 | 0.956 | 0.879 | 0.052 |

## python-stdnum dibanding `assess_nik` (kandidat 16 digit di baris berlabel nik)

| | PRISM terima (>= medium) | PRISM tolak |
|---|---|---|
| stdnum valid | 212 | 1 |
| stdnum tidak valid | 0 | 61 |

Selisih: 1 kandidat (nilai disamarkan).

| berkas | baris | label | asal sampel | nilai | stdnum | tingkat PRISM |
|---|---|---|---|---|---|---|
| data/eksternal/gemini_batch3/logs/payment_gateway_debug.log | 6 | negatif | timestamp_ms | ************0444 | valid | low |

## Kriteria "hasil kurang" (ambang medium; disetujui 3 Des. 2026)

| kriteria | uraian | n | nilai | lolos |
|---|---|---|---|---|
| K1 | recall NIK valid menurut python-stdnum >= 0,90 | 209 | 1.000 | ya |
| K2 | recall HP berawalan (+, 0, 62) >= 0,85 | 233 | 1.000 | ya |
| K3 | recall email >= 0,90 | 213 | 0.991 | ya |
| K4 | precision gabungan >= 0,90 | 1134 | 0.586 | TIDAK |
| K5 | FPR pengecoh <= 0,15 | 180 | 0.022 | ya |
| K6 | precision NIK PRISM > baseline \d{16} | 264 | 0.814 | ya |

Baseline precision NIK: 0.705. Recall semua NIK: 0.956. Recall HP tanpa awalan (dilaporkan, tidak dinilai): 0.667.

Kesimpulan: **hasil kurang**.

