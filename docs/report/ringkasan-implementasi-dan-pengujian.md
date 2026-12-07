# PRISM: ringkasan implementasi dan pengujian

Diperbarui 7 Des. 2026. Versi yang diuji: **PRISM v1.0.0** (tag git `v1.0.0`; aturannya dibekukan sebelum data uji eksternal dibuka).
Rincian lengkap: `docs/planning/mvp-t5.md` (status Langkah 13) dan `evaluation/results/`.

## 1. Ringkasan

PRISM adalah pemindai data pribadi Indonesia (NIK, nomor HP, email) untuk repositori kode. Ia berjalan di GitHub Actions dan membuat job **merah** bila menemukan data pribadi. Ancaman yang dituju adalah **T5**: data pribadi ter-push ke repositori. Ancaman T3 (data pribadi tercetak di log CI) sengaja ditunda ke setelah MVP.

- **Implementasi:** semua fitur MVP selesai. Yang tersisa adalah dokumentasi dan video (Langkah 14).
- **Pengujian fungsional:** 512 tes otomatis lulus, dan alur di GitHub terbukti bekerja.
- **Pengujian efektivitas:** diuji pada data dari pihak lain. Dari enam kriteria yang ditetapkan sebelum data dibuka, satu tidak terpenuhi di masing-masing dataset, dan keduanya sudah dianalisis.

## 2. Implementasi

| Fitur | Penjelasan singkat | Status |
|---|---|---|
| Pindai berkas dan folder | `prism scan <path>`. Masuk ke semua subfolder, melewati `.git`, berkas biner, dan berkas di atas 1 MB | Selesai |
| Deteksi NIK | Mencari 16 angka berurutan, lalu menilai tanggal lahir, kode provinsi, dan kode kecamatan (data Kepmendagri 2430/2025). KK dan NPWP 16 digit dilaporkan sebagai NIK | Selesai |
| Deteksi nomor HP | Mengenali `+62`, `62`, `0`, dan tanpa awalan, dengan atau tanpa spasi dan strip | Selesai |
| Deteksi email | Mengenali bentuk email, dan hanya email dari 13 penyedia pribadi (gmail, yahoo, dan sejenisnya) yang dilaporkan | Selesai |
| Tingkat keyakinan | Tiap temuan diberi `low`, `medium`, atau `high`. Kata petunjuk di dekat angka (misalnya "NIK" atau judul kolom CSV) menaikkan satu tingkat. Pengguna memilih batas lewat `--min-level` (bawaan `medium`) | Selesai |
| Anti-ganda | Satu data yang cocok dengan dua aturan hanya dilaporkan satu kali | Selesai |
| Pindai nama berkas dan folder | Berkas bernama `KTP_<nik>.jpg` atau folder bernama NIK juga dilaporkan | Selesai |
| Laporan yang aman | Log teks dan laporan JSON. Nilai selalu disamarkan (hanya 4 angka terakhir terlihat), begitu juga path yang memuat data pribadi | Selesai |
| Kode keluar | 0 bersih, 1 ada temuan, 2 gagal memindai. Dipakai CI untuk menentukan merah atau hijau | Selesai |
| Integrasi GitHub Actions | Workflow `privacy-scan.yml` berjalan di setiap push dan pull request, lalu mengunggah laporan JSON | Selesai |
| Alat evaluasi | `evaluate.py` menghitung precision, recall, dan lainnya, memeriksa enam kriteria, dan memakai pengaman tag beku. Ada dua pengubah data eksternal | Selesai |
| Dokumentasi dan video 3 menit | Langkah 14 | Belum |
<!-- | Pindai log keluaran CI (T3) | Memeriksa teks yang tercetak saat tes berjalan | Belum (ditunda sesuai rencana) |
| Pengecualian temuan, konfigurasi, paket `pip` | Pengaturan lanjutan untuk pengguna | Belum (setelah MVP) | -->


## 3. Pengujian

PRISM diuji dari dua sisi: **fungsional** (apakah PRISM bekerja sesuai rancangan) dan **efektivitas** (seberapa tepat PRISM menemukan data pribadi).

### 3.1 Pengujian fungsional

Pengujian ini memakai **512 tes otomatis, semuanya lulus**. Satu tes adalah satu pemeriksaan kecil: komputer diberi contoh masukan, lalu hasilnya dicocokkan dengan yang seharusnya. Jumlah 512 muncul karena satu pemeriksaan sering dicoba dengan banyak contoh. Sebanyak 55 tes menjalankan PRISM dari luar seperti pengguna sungguhan (*black-box*), sisanya memeriksa bagian dalamnya satu per satu.

| Fitur yang diuji | Tes | Contoh yang dipastikan |
|---|---|---|
| Pindai berkas dan folder | 42 | Semua subfolder dimasuki. `.git`, berkas biner, berkas di atas 1 MB, dan pintasan (*symlink*) dilewati |
| Perintah dan kode keluar | 28 | Folder bersih memberi kode 0, ada temuan kode 1, path salah kode 2 |
| Deteksi NIK | 47 | 16 angka terdeteksi, 15 atau 17 angka tidak. Tanggal lahir dicek (perempuan ditambah 40, 29 Februari diterima), begitu juga provinsi dan kecamatan |
| Deteksi nomor HP | 40 | Semua cara menulis: `+62`, `62`, `0`, tanpa awalan, dengan spasi atau strip |
| Deteksi email | 47 | Bentuk email yang sah, dan hanya penyedia umum yang dilaporkan |
| Tingkat keyakinan dan anti-ganda | 71 | Kata petunjuk menaikkan keyakinan, tetapi hanya kata utuh yang dihitung. Satu data tidak dilaporkan dua kali |
| Tidak tertipu angka mirip | 53 | Kode unik (UUID), cap waktu, nomor rekening, dan nomor transaksi tidak dilaporkan |
| Laporan aman | 56 | Nilai selalu disamarkan, nama berkas berisi NIK ikut disamarkan, dan PRISM tidak mengirim apa pun lewat internet |
| Pengaturan GitHub Actions | 5 | Workflow berjalan saat push dan pull request, memakai Python yang sama dengan di laptop, dan tidak menyembunyikan kegagalan |
| Alat evaluasi dan data uji | 123 | Rumus penilaian dicek dengan contoh yang dihitung tangan. Pengubah data eksternal dan konsistensi data uji ikut dites |

Selain tes otomatis, ada bukti langsung di GitHub:

| Bukti | Hasil |
|---|---|
| Alur CI nyata (27 Nov.) | Hijau pada repo bersih, merah pada cabang berisi NIK palsu, hijau lagi setelah dihapus |
| Pull request berisi NIK palsu (3 Des., repo `prism-test`) | Tombol merge **terkunci**. Setelah NIK dihapus, merge **terbuka**, walau check lain yang bukan wajib tetap merah. Ini membuktikan PRISM dapat menghalangi data pribadi masuk cabang utama |
| Hasil bisa diulang | Evaluasi dijalankan dua kali pada tiap dataset, hasilnya sama |
| Waktu pindai | 0,05–0,10 detik untuk 12–480 berkas (data kecil, belum diukur pada repo besar) |

### 3.2 Pengujian efektivitas

Efektivitas diukur dengan data yang jawaban benarnya sudah diketahui. Dua ukuran utamanya: **precision** (dari yang dilaporkan PRISM, berapa yang benar) dan **recall** (dari data pribadi yang ada, berapa yang ditemukan).

**Tiga data yang diuji.**

| Data | Dibuat oleh | Dipakai untuk | Kesimpulan |
|---|---|---|---|
| Data internal (kalibrasi dan uji) | Kami sendiri, dengan aturan yang sama dengan PRISM | Menyetel aturan sebelum dibekukan | Hasilnya sempurna (1,000), tetapi **tidak bermakna**, karena data dan aturan berasal dari sumber yang sama |
| Data buatan empat AI | ChatGPT, Gemini, DeepSeek, Grok | Uji akhir | **Dipakai** |
| IndoPII-Bench | Pihak lain (dataset terbuka) | Uji akhir | **Dipakai** |

Uji akhir hanya memakai dua data eksternal, karena dibuat oleh pihak lain dan baru dibuka setelah aturan PRISM dibekukan (`v1.0.0`). Enam kriteria keberhasilan (K1–K6) juga ditulis lebih dulu, sebelum data dibuka, supaya standarnya tidak bisa digeser setelah melihat hasil.

**Data eksternal 1: buatan empat AI.**
- Keempat AI diberi petunjuk yang sama persis, tanpa disebutkan PRISM atau aturannya. Mereka diminta membuat berkas tiruan (CSV, SQL, JSON, log, dokumentasi, dan lainnya) berisi data pribadi palsu, dengan setiap nilainya ditandai sebagai kunci jawaban.
- Nilai palsu diberi tanda khusus: NIK berakhiran 0000, HP memuat 555, email berakhiran `.uji`.
- Ada 11 percobaan. Tiga gagal karena format salah, dan tiga batch dikeluarkan karena penandanya tidak lengkap. Yang dinilai: **5 batch, 106 berkas, 680 data pribadi, 180 "jebakan"** (angka mirip tetapi bukan data pribadi).

**Data eksternal 2: IndoPII-Bench.**
- Kumpulan data uji terbuka (Hugging Face, lisensi CC BY-SA 4.0). Bagian yang dipakai: 480 dokumen dalam 16 jenis, seperti chat, formulir, hasil scan KTP (OCR), CSV, JSON, log, dokumen kepegawaian, medis, dan perbankan.
- Semua orangnya fiktif. Label ditulis AI lalu diperiksa AI lain, dan setiap kemunculan data pribadi diberi label.
- Yang dinilai: **480 dokumen, 484 data pribadi** (NIK dan KK 167, HP 227, email 90) dan **137 jebakan** (nomor rekening, kartu, NIP, BPJS, SIM).

**Hasil** (ambang bawaan `medium`):

| Data | Precision | Recall | Salah lapor pada jebakan |
|---|---|---|---|
| Buatan empat AI | 0,586 mentah, **0,996 setelah audit** | 0,978 | 0,022 |
| IndoPII-Bench | **0,991** | **0,870** | 0,029 |

| Kriteria | Batas | Buatan AI | IndoPII |
|---|---|---|---|
| K1 NIK valid yang ditemukan | ≥ 0,90 | 1,000 ✅ | 1,000 ✅ |
| K2 HP berawalan yang ditemukan | ≥ 0,85 | 1,000 ✅ | 0,991 ✅ |
| K3 email yang ditemukan | ≥ 0,90 | 0,991 ✅ | **0,722 ❌** |
| K4 ketepatan laporan (precision) | ≥ 0,90 | **0,586 ❌** | 0,991 ✅ |
| K5 jebakan yang salah dilaporkan | ≤ 0,15 | 0,022 ✅ | 0,029 ✅ |
| K6 lebih tepat dari regex 16 angka biasa | harus lebih tinggi | 0,814 > 0,705 ✅ | 0,992 > 0,942 ✅ |
| **Kesimpulan formal** | | **hasil kurang** | **hasil kurang** |

**Penyebab dua kegagalan:**
- **Buatan AI, K4:** 465 temuan dianggap salah karena tidak ada di kunci jawaban. Semuanya dari satu batch ChatGPT yang hanya menandai nilai di 6 dari 23 berkas, dan semuanya memenuhi tanda data palsu. Jadi itu data yang lupa ditandai, bukan salah lapor PRISM. Kesimpulan formal tidak diubah, dan angka setelah audit dilaporkan terpisah.
- **IndoPII, K3:** PRISM sengaja hanya melaporkan email dari 13 penyedia pribadi. Sebanyak 25 dari 90 email (27,8 %) berdomain kantor, rumah sakit, kampus, atau instansi, sehingga tidak dilaporkan.

## 4. Kelemahan PRISM yang terukur

Dari hasil uji, ada lima hal yang belum bisa ditangani PRISM. Dua kelompok pertama membuat data pribadi **terlewat**, dua berikutnya membuat PRISM **salah melapor**, dan yang terakhir sudah diperkirakan sejak awal.

**A. Data pribadi yang terlewat**

| Kelemahan | Contoh sederhana | Seberapa sering (hasil uji) | Status |
|---|---|---|---|
| **NIK yang salah baca oleh scan** | Hasil scan KTP sering menukar angka dengan huruf yang mirip: angka nol (`0`) ditulis huruf `O`, angka satu (`1`) ditulis huruf `l`. PRISM mencari 16 *angka*, jadi NIK seperti itu tidak dikenali. Orang yang membacanya langsung tahu itu NIK | 35 dari 167 NIK dan KK di IndoPII tidak ditemukan (sekitar 1 dari 5). Karena itu, dari 100 NIK hanya 78 yang ditemukan, padahal K1 tampak sempurna (1,000), sebab K1 hanya menghitung NIK yang ditulis dengan angka utuh | Baru ketahuan |
| **Email kantor atau instansi** | Email atas nama seseorang tetapi berdomain perusahaan atau kampus. PRISM sengaja hanya melaporkan email dari 13 penyedia umum seperti gmail dan yahoo, supaya alamat perusahaan seperti alamat layanan pelanggan tidak ikut dilaporkan | 25 dari 90 email pribadi (27,8 %) tidak dilaporkan, karena memakai domain kantor, rumah sakit, kampus, atau instansi | Sudah diperkirakan, kini punya angka |

**B. Salah melapor**

| Kelemahan | Contoh sederhana | Seberapa sering (hasil uji) | Status |
|---|---|---|---|
| **Cap waktu terbaca sebagai NIK** | Cap waktu 16 angka (satuan mikrodetik) di tahun 2026–2027 selalu diawali `17` atau `18`. Kebetulan angka itu sama dengan kode provinsi (Bengkulu dan Lampung), sehingga terlihat seperti NIK. Ini penting untuk T3, karena log penuh cap waktu | 2 salah lapor di data buatan AI. Perkiraan hitungan: sekitar 7 dari 100 cap waktu seperti itu akan salah dilaporkan (belum diukur) | Baru ketahuan |
| **Nomor rekening terbaca sebagai HP** | Nomor rekening BNI 10 angka yang diawali `08` bentuknya sama persis dengan nomor HP. Kata "rekening" di dekatnya tidak dipakai PRISM sebagai petunjuk bahwa itu bukan HP | 3 salah lapor di IndoPII | Baru ketahuan |

**C. Batasan yang sudah diketahui sejak awal**

| Kelemahan | Contoh sederhana | Catatan |
|---|---|---|
| **HP tanpa awalan dan tanpa kata petunjuk** | Deretan 11 angka berawalan 8 yang berdiri sendiri, tanpa kata petunjuk seperti "telepon" di dekatnya, bisa saja bukan nomor telepon (misalnya nominal uang atau nomor pesanan), jadi sengaja tidak dilaporkan | Dilaporkan terpisah, tidak dihitung di K2 |
| **NIK yang ditulis berspasi** | 16 angka NIK yang dipotong spasi menjadi empat kelompok | 1 kasus di IndoPII |

Semua kelemahan ini **tidak diperbaiki** di versi yang diuji: kode PRISM sengaja tidak diubah setelah dibekukan, supaya hasil ujinya jujur. Perbaikannya dicatat sebagai saran untuk versi berikutnya.

<!-- ## 5. Hal yang harus diungkap jujur

- **Pelanggaran protokol (2 Des.):** seluruh data sintetis internal sempat dipindai sebelum alat evaluasi ada. Karena itu data "uji" internal hanya dilaporkan sebagai uji internal.
- **Perubahan aturan sebelum beku (3 Des.):** dari data kalibrasi, 5 kata petunjuk HP ditambahkan (`ponsel`, `handphone`, `seluler`, `selular`, `contact`), dan pembacaan kata petunjuk diperbaiki supaya hanya kata utuh yang dihitung. Data kalibrasi lalu tidak lagi independen.
- **Konversi eksternal pertama tidak sah:** pengurai tidak mengenali judul berkas hasil salin ChatGPT (`\=== BERKAS`). Diperbaiki dan dijalankan ulang, dan hasil pertama disimpan sebagai `…-tidak-sah`.
- **Aturan kelayakan data ditambah setelah melihat jumlah penanda per batch** (bukan hasil PRISM): batch dengan penanda kurang dari 50 % klaim dikeluarkan (3 dari 8 batch). Akibatnya **jenis berkas "konfigurasi dan kode" tidak terwakili**, dan lebih dari separuh data berasal dari satu batch Grok.
- **Alat ukur diperbaiki setelah data eksternal ada:** berkas tanpa label kini ikut dipindai, supaya salah lapor di dalamnya terhitung.
- **Data bukan data nyata:** keduanya ditulis AI dengan orang fiktif. Hasilnya menunjukkan kesesuaian dengan rancangan, bukan akurasi di repositori nyata.

## 6. Belum dikerjakan

| Pekerjaan | Catatan |
|---|---|
| Audit manual sekitar 30 sampel acak | Pemeriksaan kedua atas kunci jawaban |
| Uji kebocoran laporan skala besar | Saat ini baru tes kecil. Ditulis sebagai batasan bila tidak sempat |
| Kinerja pada repo atau berkas besar | Belum ada target angka |
| Dokumentasi dan video 3 menit (Langkah 14) | Belum dimulai |
| T3 (data pribadi di log CI) | Ditunda sesuai rencana. Perlu diputuskan masuk tugas ini atau berikutnya |
| Konfirmasi cakupan email (dibatasi per domain) ke dosen | Berbeda dari rencana yang disetujui 18 Nov. | -->
