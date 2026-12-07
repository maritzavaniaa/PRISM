# PRISM: ringkasan implementasi dan pengujian

Diperbarui 7 Des. 2026. Versi yang diuji: **PRISM v1.0.0** (tag git `v1.0.0`, aturan dibekukan sebelum data uji eksternal dibuka).
Sumber rinci: `docs/planning/mvp-t5.md` (status Langkah 13) dan `evaluation/results/`.

## 1. Ringkasan

PRISM adalah pemindai data pribadi Indonesia (NIK, nomor HP, email) untuk repositori kode. Ia berjalan di GitHub Actions dan membuat job **merah** bila menemukan PII. Ancaman yang dituju adalah **T5** (PII ter-push ke repositori); T3 (PII di log CI) sengaja ditunda ke setelah MVP.

- **Implementasi:** Langkah 1–12 selesai. Langkah 13 (evaluasi) tinggal audit manual sampel. Langkah 14 (dokumentasi dan video) belum dikerjakan.
- **Pengujian fungsional:** baik. 512 tes otomatis lulus, CI nyata terbukti hijau-merah-hijau, dan PR berisi NIK terbukti terkunci dari merge.
- **Pengujian efektivitas:** pada dua dataset eksternal, kriteria yang ditetapkan sebelum data dibuka **tidak seluruhnya terpenuhi**. Penyebabnya masing-masing satu kriteria, dan keduanya sudah dianalisis (bagian 4).

## 2. Implementasi

| Bagian | Isi | Status |
|---|---|---|
| Mesin deteksi | CLI Python tanpa pustaka luar. Aturan NIK (16 digit, dinilai dari tanggal, provinsi, kecamatan), HP (`+62`, `62`, `0`, tanpa awalan), email (domain penyedia pribadi) | Selesai |
| Penilaian bukti | Tingkat `low`/`medium`/`high`, kata konteks (jendela 40 karakter, judul kolom CSV), ambang `--min-level`, dedup | Selesai |
| Pelaporan | Log teks, laporan JSON, nilai disamarkan di semua keluaran dan path, exit code 0/1/2 | Selesai |
| Cakupan tambahan | Nama berkas dan folder ikut dipindai (KF-28, KF-29) | Selesai |
| Pipeline CI | Workflow `privacy-scan.yml` di GitHub Actions | Selesai (27 Nov.) |
| Alat evaluasi | `evaluate.py` (metrik, baseline regex 16 digit, python-stdnum, kriteria K1–K6, pengaman tag beku), dua konverter data eksternal | Selesai |
| Dokumentasi dan video | Langkah 14 | Belum |

## 3. Pengujian fungsional

| Pengujian | Hasil |
|---|---|
| Tes otomatis | **512 tes lulus**. Setiap kebutuhan fungsional (KF) punya minimal satu tes. 55 fungsi tes bersifat *black-box* (menjalankan `python -m prism` sungguhan) |
| CI nyata (27 Nov.) | Hijau pada repo bersih, merah pada cabang berisi NIK sintetis, hijau lagi setelah dihapus |
| Blokir PR (3 Des., repo `prism-test`) | Dengan *required status check* tanpa bypass: PR berisi NIK sintetis **terkunci**, setelah dihapus **terbuka**, walau check lain yang bukan wajib tetap merah |
| Keterulangan | Evaluasi dijalankan dua kali pada tiap dataset, hasilnya identik (selain waktu) |
| Waktu pindai | 0,05–0,10 detik untuk 12–480 berkas (data kecil, belum diukur pada repo besar) |

## 4. Pengujian efektivitas deteksi

**Cara.** Kriteria "hasil kurang" **K1–K6** ditulis dan disetujui sebelum data eksternal dibaca. Aturan PRISM dibekukan (`v1.0.0`) sebelum data dibuka, lalu evaluasi dijalankan sekali pada tiap dataset. Hasil berikut pada ambang bawaan `medium`.

| Dataset | Isi | Precision | Recall | F1 | Salah lapor pada pengecoh |
|---|---|---|---|---|---|
| Kalibrasi (buatan sendiri, **sirkular**) | 12 berkas | 1,000 | 1,000 | 1,000 | 0 |
| Data LLM, 4 platform (5 batch dinilai) | 106 berkas, 680 positif, 180 pengecoh | 0,586 mentah / **0,996 setelah audit** | 0,978 | 0,733 mentah | 0,022 |
| IndoPII-Bench (test) | 480 dokumen, 484 positif, 137 pengecoh | **0,991** | **0,870** | 0,926 | 0,029 |

Angka kalibrasi tidak boleh dibaca sebagai akurasi, karena data dibuat dengan aturan yang sama dan aturan disetel dari data itu.

| Kriteria | Batas | Data LLM | IndoPII |
|---|---|---|---|
| K1 recall NIK valid | ≥ 0,90 | 1,000 ✅ | 1,000 ✅ |
| K2 recall HP berawalan | ≥ 0,85 | 1,000 ✅ | 0,991 ✅ |
| K3 recall email | ≥ 0,90 | 0,991 ✅ | **0,722 ❌** |
| K4 precision gabungan | ≥ 0,90 | **0,586 ❌** | 0,991 ✅ |
| K5 salah lapor pengecoh | ≤ 0,15 | 0,022 ✅ | 0,029 ✅ |
| K6 NIK lebih tepat dari regex 16 digit | > baseline | 0,814 > 0,705 ✅ | 0,992 > 0,942 ✅ |
| **Kesimpulan formal** | | **hasil kurang** | **hasil kurang** |

**Penyebab dua kegagalan:**
- **Data LLM, K4:** 465 temuan "tak berlabel" semuanya dari satu batch ChatGPT yang hanya menandai nilai di 6 dari 23 berkas. Seluruhnya memenuhi aturan nilai fiktif, jadi itu data yang lupa ditandai, bukan salah lapor PRISM. Kesimpulan formal tidak diubah, dan angka setelah audit dilaporkan terpisah.
- **IndoPII, K3:** PRISM sengaja hanya melaporkan email dari 13 penyedia pribadi (KF-13). 25 dari 90 email pribadi (27,8 %) berdomain kantor, rumah sakit, kampus, atau instansi, sehingga tidak dilaporkan.

## 5. Kelemahan PRISM yang terukur

| Kelemahan | Bukti | Jenis |
|---|---|---|
| NIK bercampur huruf mirip angka (`O`, `l`), umumnya hasil OCR KTP | 35 dari 167 NIK/KK di IndoPII (21 %), recall semua NIK hanya **0,784** walau K1 = 1,000 | Temuan baru |
| Email di luar daftar domain pribadi tidak dilaporkan | 25 dari 90 (27,8 %) | Keputusan rancangan yang kini terukur |
| Timestamp mikrodetik 16 digit terbaca sebagai NIK | 2 salah lapor di data LLM. Perkiraan teoretis ±7 % (belum diukur). Penting untuk T3 | Temuan baru |
| Rekening bank `08…` 10 digit sama bentuknya dengan HP, tanpa kata konteks negatif | 3 salah lapor di IndoPII | Temuan baru |
| HP tanpa awalan tanpa kata konteks, NIK berspasi | Dilaporkan terpisah, tidak dihitung di K2 | Batasan yang sudah diketahui |

`src/` **tidak diubah** setelah pembekuan. Semua kelemahan dicatat sebagai saran versi berikutnya.

## 6. Hal yang harus diungkap jujur

- **Pelanggaran protokol (2 Des.):** seluruh data sintetis internal sempat dipindai sebelum alat evaluasi ada. Karena itu data "uji" internal hanya dilaporkan sebagai uji internal.
- **Perubahan aturan sebelum beku (3 Des.):** dari kalibrasi, 5 kata konteks HP ditambahkan (`ponsel`, `handphone`, `seluler`, `selular`, `contact`) dan jendela konteks diperbaiki supaya hanya menghitung kata utuh. Data kalibrasi lalu tidak lagi independen.
- **Konversi eksternal pertama tidak sah:** pengurai tidak mengenali judul berkas hasil salin ChatGPT (`\=== BERKAS`). Diperbaiki, dijalankan ulang, dan hasil pertama disimpan sebagai `…-tidak-sah`.
- **Aturan kelayakan data ditambah setelah melihat jumlah penanda per batch** (bukan hasil PRISM): batch dengan penanda kurang dari 50 % klaim dikeluarkan (3 dari 8 batch). Akibatnya **fokus "konfigurasi dan kode" tidak terwakili**, dan data lebih dari separuhnya dari satu batch Grok.
- **Alat ukur diperbaiki setelah data eksternal ada:** berkas tanpa label kini ikut dipindai, supaya salah lapor di dalamnya terhitung.
- **Data bukan data nyata:** keduanya ditulis LLM dengan orang fiktif. IndoPII berlabel "silver" (LLM), tetapi lengkap dan pengecohnya realistis. Hasil mencerminkan kesesuaian dengan spesifikasi, bukan akurasi di repositori nyata.

## 7. Belum dikerjakan

| Pekerjaan | Catatan |
|---|---|
| Audit manual sekitar 30 sampel acak | Pemeriksaan kedua atas label |
| Uji kebocoran keluaran skala besar (KN-04) | Saat ini baru tes kecil. Ditulis sebagai batasan bila tidak sempat |
| Kinerja pada repo atau berkas besar (KN-02) | Belum ada target angka |
| Langkah 14: dokumentasi dan video 3 menit | Belum dimulai |
| T3 (PII di log CI) | Ditunda sesuai rencana. Perlu diputuskan masuk tugas ini atau berikutnya |
| Konfirmasi cakupan email (dibatasi per domain) ke dosen | Berbeda dari rencana yang disetujui 18 Nov. |
