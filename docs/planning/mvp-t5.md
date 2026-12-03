# SRS: PRISM MVP T5 (Pemindai PII di Repositori)

**Produk:** PRISM (*Privacy Inspection & Scanning Module*)
**Jenis dokumen:** Spesifikasi Kebutuhan Perangkat Lunak (SRS)
**Status:** draf, 16 Nov. 2026. Diperbarui 24 Nov. 2026. Dokumen ini adalah **satu-satunya sumber** spesifikasi dan keputusan proyek (log keputusan terpisah dihapus).
**Penyusun:** Maritza Vania Adelia. **Dosen pembimbing:** Warsun Najib.
**Tanda:** ⚠️ = belum diverifikasi, belum diuji, atau belum disetujui.

**Dokumen terkait:** urutan kerja dan tes per langkah di [rencana-progres-implementasi.md](rencana-progres-implementasi.md), rancangan evaluasi di [skema-evaluasi.md](skema-evaluasi.md).

**Cara membaca dokumen ini:**
- Bagian 1 dan 2: PRISM itu apa, untuk siapa, dan di mana ia dijalankan.
- Bagian 3: daftar kebutuhan (apa yang **harus** bisa dilakukan PRISM) dan cara mengujinya. Ini inti dokumen.
- Bagian 4: keputusan beserta alasannya.
- Bagian 5: risiko dan hal yang belum selesai.
- Bagian 6: pemetaan kebutuhan MVP ke kebutuhan di riset utama.
- Lampiran A: diagram alur data sebelum dan sesudah ada PRISM.
- Lampiran B: rencana pengerjaan langkah demi langkah.

---

## 1. Pendahuluan

### 1.1 Tujuan dokumen

Dokumen ini menjelaskan apa yang harus bisa dilakukan PRISM pada versi MVP, apa yang tidak dikerjakan, dan bagaimana setiap kebutuhan dibuktikan lewat pengujian.

Pembaca: penulis (sebagai pegangan saat membuat program), dosen pembimbing, dan penguji.

Struktur dokumen mengikuti pola umum SRS: pendahuluan, deskripsi umum, lalu kebutuhan spesifik. ⚠️ Belum merujuk standar resmi (misalnya IEEE 830 atau ISO/IEC/IEEE 29148). Bila ingin dikutip di laporan, baca standarnya dan tambahkan ke [referensi.md](../research/referensi.md).

### 1.2 Cakupan produk

- PRISM adalah kependekan dari *Privacy Inspection & Scanning Module*.
- PRISM adalah program baris perintah (CLI) berbahasa Python.
- Tugasnya: memindai berkas teks di repositori, mencari data pribadi (PII) Indonesia, dan membuat job GitHub Actions **gagal (merah)** bila ada temuan.
- Tujuannya: developer tahu sejak push atau pull request bila ada PII yang tertulis di berkas repositori.
- PRISM **tidak** menolak push, tidak menghapus PII, dan tidak membersihkan riwayat git. PRISM hanya mendeteksi dan melapor.

**Ancaman yang dikerjakan:**
- **T5:** PII di berkas repositori. Dikerjakan di MVP.
- **T3:** PII di log keluaran tes. Dikerjakan **setelah** MVP.

**Data yang dicari** (keputusan 12 Nov. 2026. Diubah 24 Nov. 2026: NIK tanpa pemisah, HP tanpa awalan, email dibatasi per domain):

| Jenis data | Keterangan | Jenis di laporan |
|---|---|---|
| NIK | 16 digit **berurutan tanpa pemisah**. Termasuk NPWP orang pribadi (sama dengan NIK sejak PMK 112/2022) dan nomor Kartu Keluarga (KK), yang strukturnya mirip NIK | `nik` |
| Nomor HP | Nomor seluler Indonesia (`08…`, `62…`, `+62…`, dan tanpa awalan `812…`) | `hp` |
| Email | Alamat email. Dinilai menurut domain: penyedia email pribadi (gmail, yahoo, dan sejenisnya) `medium`, domain lain `low` sehingga tidak dilaporkan pada ambang bawaan | `email` |

- **Nama berkas dan folder** juga dipindai dengan rule yang sama (KF-28, perluasan 26 Nov. 2026). Contoh: `KTP_<nik>.jpg`, yang isinya biner dan dilewati, tetapi namanya memuat NIK. Path yang tercetak di laporan disamarkan (KF-29).

**Dasar hukum:** Pasal 4 ayat (3) huruf f UU PDP ("dikombinasikan untuk mengidentifikasi seseorang").
- **Hanya nomor HP yang disebut di teks** (Penjelasan: "antara lain nomor telepon seluler dan IP Address").
- NIK (termasuk NPWP orang pribadi dan KK) dan email adalah **tafsiran** dari Pasal 1 butir 1.
- Rincian: [dasar-hukum-uu-pdp.md](../research/dasar-hukum-uu-pdp.md).

**Belum dicakup:** data umum butir a sampai e (nama lengkap, jenis kelamin, kewarganegaraan, agama, status perkawinan), yang direncanakan sebagai tahap 2 setelah MVP, dan data pribadi spesifik. Secret dan token juga tidak dicakup.

### 1.3 Kriteria MVP selesai

| No | MVP selesai bila | Kebutuhan |
|---|---|---|
| 1 | Perintah `prism scan <folder>` mendeteksi NIK (termasuk NPWP orang pribadi dan KK), HP, dan email di berkas teks | KF-01 sampai KF-13 |
| 2 | Nilai PII tidak pernah tampil utuh di laporan | KF-20 |
| 3 | Exit code benar: 0 bersih, 1 ada temuan, 2 error pindai | KF-21 |
| 4 | Workflow GitHub Actions jalan saat push dan pull request. Job merah bila ada temuan, hijau bila bersih. Ada tangkapan layar sebagai bukti | KF-22, KF-23 |
| 5 | Laporan JSON tersedia sebagai artifact | KF-18, KF-22 |
| 6 | Ada data uji sintetis berlabel, dibagi per berkas menjadi kalibrasi dan uji. Precision, recall, F1, FPR, dan waktu pindai tercatat, dengan baseline `\d{16}` polos dan python-stdnum sebagai pembanding | KF-25, KF-26 |
| 7 | Tes otomatis lulus. Tes ditulis bersamaan dengan tiap langkah (⚠️ Usulan) | KF-27 |

### 1.4 Definisi dan singkatan

| Istilah | Arti |
|---|---|
| PRISM | *Privacy Inspection & Scanning Module*, nama program yang dibuat |
| PII | Data pribadi, yaitu data yang bisa dipakai untuk mengenali seseorang |
| NIK | Nomor Induk Kependudukan, 16 digit |
| KK | Kartu Keluarga. Nomornya 16 digit dan strukturnya mirip NIK |
| NPWP | Nomor Pokok Wajib Pajak. Untuk orang pribadi sekarang sama dengan NIK |
| HP | Nomor telepon seluler |
| CI | Pemeriksaan otomatis yang berjalan setiap ada push atau pull request |
| GitHub Actions | Layanan CI milik GitHub |
| Workflow | Berkas YAML yang mengatur apa yang dijalankan GitHub Actions |
| Job | Satu rangkaian langkah di dalam workflow. Berstatus hijau (lolos) atau merah (gagal) |
| Runner | Mesin sementara milik GitHub yang menjalankan job |
| Artifact | Berkas hasil job yang bisa diunduh dari halaman run |
| CLI | Program yang dijalankan lewat perintah di terminal |
| Regex | *Regular expression*. Pola teks untuk mencari bentuk tertentu, misalnya 16 digit |
| Berkas | *File*. Folder (direktori) berisi berkas. Pindai memeriksa berkas, sedangkan folder hanya ditelusuri |
| Rule | Aturan deteksi untuk satu jenis PII: regex, fungsi penilaian, dan kata konteks. Tersimpan di `rules.py` |
| Penilaian bukti (`assess`) | Fungsi per rule yang memberi tingkat (`high`, `medium`, `low`) pada kandidat, memakai arti isi kandidat (misalnya tanggal dan kode wilayah NIK) |
| Kandidat | Teks yang cocok dengan regex tetapi belum dinilai |
| Temuan | Kandidat yang tingkatnya lolos ambang dan dilaporkan |
| Tingkat bukti | `high`, `medium`, atau `low`. Menunjukkan seberapa kuat bukti bahwa kandidat benar PII. **Bukan probabilitas** |
| Konteks | Kata petunjuk (misalnya `nik`) di baris yang sama dengan kandidat |
| Ambang | Tingkat terendah yang dilaporkan (`--min-level`) |
| Prefilter | Penyaringan cepat baris sebelum regex dijalankan |
| Dedup | *Deduplication*. Bila dua temuan menempati teks yang sama atau saling tumpang tindih, hanya satu yang disimpan. Cara kerja di bawah KF-16 |
| Mask | Menyamarkan sebagian nilai dengan tanda `*` |
| Exit code | Angka yang dikembalikan program saat selesai. Bukan 0 berarti job gagal |
| Data sintetis | Data buatan, bukan milik orang sungguhan |
| TP | *True Positive*. PII sungguhan yang dilaporkan PRISM. Contoh: NIK sintetis yang dilaporkan sebagai `nik` |
| FP | *False Positive*. Bukan PII, tetapi dilaporkan (alarm palsu). Contoh: nomor rekening 16 digit yang dilaporkan sebagai `nik` |
| FN | *False Negative*. PII sungguhan yang tidak dilaporkan (terlewat). Contoh: NIK yang bulannya salah, jatuh ke `low`, lalu dibuang oleh ambang |
| TN | *True Negative*. Bukan PII, dan memang tidak dilaporkan. Contoh: ID transaksi 16 digit yang tidak dilaporkan |
| Precision | TP dibagi (TP + FP). Dari semua temuan, berapa yang benar ⚠️ definisi belum dikutip dari sumber |
| Recall | TP dibagi (TP + FN). Dari semua PII, berapa yang ditemukan ⚠️ belum dikutip |
| F1 | Ringkasan satu angka dari precision dan recall: 2 × precision × recall / (precision + recall). Rata-rata harmonik, jadi rendah bila salah satunya rendah. Tidak memakai TN, jadi alarm palsu tetap dilihat lewat FPR ⚠️ definisi belum dikutip |
| FPR | *False Positive Rate*. FP dibagi (FP + TN). Dari semua bukan-PII, berapa yang salah dilaporkan. Contoh: 100 pengecoh, 2 salah dilaporkan, FPR = 2/100 = 2% ⚠️ belum dikutip |
| T3, T5 | Ancaman di riset utama: T3 PII di log, T5 PII di berkas repositori |

### 1.5 Rujukan

| Dokumen | Isi |
|---|---|
| [implementasi.md](implementasi.md) | Rancangan metode. Tidak diubah, masih memakai skor angka (lihat 4.4) |
| [riset-privacy-scanner-cicd.md](../research/riset-privacy-scanner-cicd.md) | Daftar FR dan NFR, DFD, analisis ancaman LINDDUN |
| [sebelum-implementasi.md](sebelum-implementasi.md) | Persiapan awal |
| [format-pii-indonesia.md](../research/format-pii-indonesia.md) | Format dan aturan NIK, HP, email, serta hitungan peluang kebetulan |
| [format-pii-parkir.md](../research/format-pii-parkir.md) | Jenis data yang diparkir |
| [dasar-hukum-uu-pdp.md](../research/dasar-hukum-uu-pdp.md) | Dasar hukum cakupan data |
| [referensi.md](../research/referensi.md) | Semua sumber, format IEEE |
| [kode-wilayah/README.md](../../src/prism/data/kode-wilayah/README.md) | Data kode provinsi dan kecamatan |

---

## 2. Deskripsi umum

### 2.1 Perspektif produk

PRISM berdiri sendiri. Ia dijalankan oleh workflow GitHub Actions di runner, atau oleh developer di mesin lokal. Tidak ada server, database, atau layanan luar.

| Hal | Sebelum ada PRISM | Sesudah ada PRISM |
|---|---|---|
| PII di berkas yang ter-push | Tidak diperiksa | Diperiksa di CI setiap push dan PR |
| Status job | Hijau | Merah bila ada temuan (exit 1) atau error pindai (exit 2) |
| Developer tahu ada PII | Tidak | Ya, lokasi (berkas, baris) ada di log job |
| Bukti terstruktur | Tidak ada | Laporan JSON sebagai artifact |

Alur dari push sampai developer memperbaiki:

```mermaid
flowchart TD
    A["Developer commit dan push<br/>ke GitHub"] --> B["GitHub membaca file workflow YAML<br/>dan memicu job"]
    B --> C["Runner baru:<br/>checkout kode repositori"]
    C --> D["Setup Python,<br/>lalu jalankan prism scan folder-repo"]

    subgraph SCAN["Di dalam prism scan"]
        E["Telusuri berkas<br/>lewati .git, biner, file besar,<br/>folder yang dikecualikan"]
        F{"Baris punya ≥ 8 digit<br/>(boleh dipisah spasi, titik, strip)<br/>atau tanda @?"}
        G["Regex tiap rule<br/>NIK, HP, email"]
        H["Pemeriksaan bukti<br/>tiap rule memberi tingkat:<br/>high, medium, atau low"]
        I["Konteks<br/>kata petunjuk menaikkan satu tingkat"]
        J{"Tingkat sama atau di atas<br/>--min-level?"}
        K["Dedup temuan yang beririsan,<br/>simpan temuan"]
        SKIP["Lewati baris"]
        DROP["Buang kandidat<br/>(yang low dihitung di ringkasan)"]
        L["Semua berkas selesai"]
        E --> F
        F -->|"tidak"| SKIP --> L
        F -->|"ya"| G --> H --> I --> J
        J -->|"tidak"| DROP --> L
        J -->|"ya"| K --> L
    end

    D --> E
    L --> W["Cetak temuan (nilai di-mask) dan ringkasan ke log,<br/>tulis JSON bila memakai --json"]
    W --> M{"Hasil pindai"}
    M -->|"ada error pindai"| N["exit 2<br/>job gagal"]
    M -->|"ada temuan"| O["exit 1<br/>job gagal"]
    M -->|"tidak ada"| P["exit 0<br/>job lolos"]
    N --> Q["Developer melihat tanda merah<br/>di commit atau PR"]
    O --> Q
    Q --> R["Developer memperbaiki berkas,<br/>commit, push lagi"]
    R --> A

    classDef bad fill:#ffebee,stroke:#d32f2f,color:#000;
    classDef good fill:#e6f4ea,stroke:#2e7d32,color:#000;
    class N,O bad;
    class P good;
```

**Yang perlu diingat dari alur ini:**
- Log dan JSON ditulis pada **semua hasil** (0, 1, atau 2). JSON hanya ada bila `--json` dipakai.
- Push **tidak ditolak** oleh GitHub. Push sudah terjadi sebelum CI berjalan.
- CI hanya **mendeteksi**: job menjadi merah dan lokasi temuan ada di log.
- PII yang sudah ter-push tetap ada di riwayat git. Memperbaiki lewat commit baru tidak menghapusnya dari riwayat (di luar cakupan).
- Merge PR baru terblokir bila repo mengaktifkan *required status checks* ⚠️ (cek dokumentasi GitHub).
- Workflow perlu jalan juga saat push ke branch (`on: push`), bukan hanya saat PR dibuka. Dengan begitu developer tahu sebelum membuat PR.

DFD yang lebih rinci ada di Lampiran A.

### 2.2 Fungsi utama

1. Menelusuri berkas teks di folder.
2. Mencari kandidat NIK, HP, dan email dengan regex.
3. Menilai tingkat bukti tiap kandidat (`high`, `medium`, `low`).
4. Menyaring kandidat dengan ambang tingkat.
5. Melapor ke log dan JSON dengan nilai yang disamarkan.
6. Memberi exit code yang menentukan job merah atau hijau.

Fungsi pendukung penelitian: membuat data uji sintetis berlabel, dan menghitung precision, recall, F1, FPR, serta waktu pindai.

**Proses di dalam PRISM** (rancangan). Tiap kotak menyebut modul (nama berkas di Lampiran B.1) dan library bawaan Python yang dipakai.

```mermaid
flowchart TD
    A["cli.py<br/>baca perintah dan opsi<br/>(argparse)"] --> P{"Path<br/>ada?"}
    P -->|"tidak: pesan ke stderr"| L
    P -->|"ya"| W["engine.py<br/>muat daftar kode wilayah, sekali saja<br/>(csv)"]
    W --> B["scanner.py<br/>telusuri folder, lewati .git, biner, di atas 1 MB<br/>(os)"]
    B --> N{"Masih ada<br/>berkas?"}
    N -->|"ya"| C{"Berkas bisa<br/>dibaca?"}
    C -->|"tidak"| X["hitung error<br/>(berujung exit 2)"]
    X --> N
    C -->|"ya"| D{"Masih ada<br/>baris?"}
    D -->|"tidak: berkas berikutnya"| N
    D -->|"ya"| E{"Prefilter:<br/>≥ 8 digit atau ada @?"}
    E -->|"tidak: baris berikutnya"| D
    E -->|"ya"| F["engine.py<br/>regex tiap rule: NIK, HP, email<br/>hasil: semua kandidat di baris ini<br/>(re)"]
    F --> G["rules.py, untuk tiap kandidat<br/>nilai tingkat bukti<br/>NIK: tanggal, provinsi, kecamatan"]
    G --> H["engine.py, untuk tiap kandidat<br/>konteks: naik satu tingkat"]
    H --> I{"Tingkat ≥ --min-level?<br/>(tiap kandidat)"}
    I -->|"tidak"| J["buang<br/>low dihitung di suppressed_low"]
    I -->|"ya"| K["simpan sementara"]
    J --> M["engine.py<br/>dedup, setelah semua kandidat di baris ini dinilai:<br/>bila ada temuan beririsan, pilih satu"]
    K --> M
    M --> D
    N -->|"tidak: semua berkas selesai"| R["report.py<br/>mask nilai, cetak teks, tulis JSON<br/>(json)"]
    R --> L["cli.py<br/>exit code 0, 1, atau 2<br/>(sys)"]
```

**Cara membaca diagram:**
- Kotak persegi = proses. Belah ketupat = pertanyaan, dan tulisan di panah adalah jawabannya.
- Ada dua perulangan. Perulangan **per baris** (kembali ke "Masih ada baris?") dan perulangan **per berkas** (kembali ke "Masih ada berkas?").
- "Untuk tiap kandidat" berarti: satu baris bisa punya beberapa kandidat (misalnya NIK dan email), dan tiap kandidat dinilai sendiri-sendiri.
- Dedup baru dikerjakan **setelah semua kandidat di baris itu dinilai**, karena ia membandingkan kandidat satu dengan yang lain.
- Daftar kode wilayah dimuat **sekali di awal**, bukan tiap baris.
- Laporan dan exit code baru dicapai setelah semua berkas selesai, atau langsung bila path tidak ada.

**Library yang dibutuhkan** (semua bawaan Python, tanpa `pip install`):

| Library | Dipakai untuk | Contoh pemakaian (ilustrasi) |
|---|---|---|
| `argparse` | Membaca perintah dan opsi | `parser.add_argument("--min-level", choices=["low", "medium", "high"], default="medium")` |
| `sys` | Exit code | `sys.exit(2)` |
| `os` | Menelusuri folder, mengecek ukuran berkas | `for dirpath, dirnames, filenames in os.walk(path):` dan `os.path.getsize(berkas) > 1_000_000` |
| `re` | Mencari kandidat dengan regex | `re.compile(r"(?<!\d)\d{16}(?!\d)").finditer(baris)` |
| `csv` | Memuat daftar kode provinsi dan kecamatan sekali per pindai | `{row["kode"] for row in csv.DictReader(f)}` |
| `dataclasses` | Struktur `Rule` dan temuan | `Rule(id="nik", regex=pola, assess=assess_nik, context=["nik", "ktp"])` |
| `json` | Menulis laporan JSON | `json.dump(laporan, f, indent=2)` |
| `calendar` ⚠️ | Jumlah hari per bulan untuk pemeriksaan tanggal NIK. Belum diputuskan: bisa juga tabel hari per bulan buatan sendiri | `calendar.monthrange(2000, bulan)[1]` (tahun kabisat dipakai supaya 29 Februari diterima) |

- Hanya saat pengembangan, bukan di runner: `pytest` (tes) dan `Faker` (bahan nama dan email untuk data uji), sesuai keputusan pustaka standar (hanya `src/` yang dibatasi). Hanya untuk evaluasi: `python-stdnum` sebagai pembanding independen. Tidak satu pun di-`import` dari `src/`.
- Penjelasan tiap library: [library-bawaan-python.md](../research/library-bawaan-python.md).

**Contoh dua baris dari awal sampai akhir** (nilai sintetis, ambang bawaan `medium`):

| Tahap | Baris `nik: 3171011503900001` | Baris `ref: 1234567890123456` |
|---|---|---|
| Prefilter | 16 digit, lolos | 16 digit, lolos |
| Regex | Kandidat NIK `3171011503900001` | Kandidat NIK `1234567890123456` |
| Penilaian | Tanggal 15-03 sah, provinsi `31` terdaftar, kecamatan `317101` (Gambir) terdaftar: `high` | Digit 7–8 bernilai `78` (bukan hari yang sah): `low` |
| Konteks | Ada kata `nik`. `high` tetap `high` | Tidak ada kata konteks. Tetap `low` |
| Ambang | Lolos | Dibuang. `suppressed_low` bertambah 1 |
| Dedup | Tidak ada irisan | Tidak ikut |
| Mask dan laporan | `************0001`, jenis `nik`, tingkat `high` | Tidak dicetak. Hanya terhitung di ringkasan |
| Hasil | Ada 1 temuan, exit code 1 | Tidak jadi temuan. Bila tidak ada temuan lain, exit code 0 |

**Urutan tahap per baris** (setelah berkas bisa dibaca):

| Urut | Tahap | Pertanyaan yang dijawab | Hasil |
|---|---|---|---|
| 1 | Prefilter | Apakah baris ini layak diperiksa? | Lanjut atau lewati |
| 2 | Regex | Apakah ada bentuk NIK, HP, atau email di baris ini? | Kandidat |
| 3 | Penilaian bukti (`assess`) | Seberapa kuat buktinya? | `high`, `medium`, atau `low` |
| 4 | Konteks | Adakah kata petunjuk di dekatnya? | Tingkat naik satu, atau tetap |
| 5 | Ambang | Apakah tingkatnya cukup untuk dilaporkan? | Dilaporkan atau dibuang |
| 6 | Dedup | Apakah ada temuan yang beririsan? | Satu pemenang per irisan |

**Prefilter** hanya memeriksa dua hal tentang baris: jumlah karakter digit **≥ 8**, atau ada tanda `@`. Ia tidak menemukan kandidat dan tidak tahu jenis datanya. Tugasnya menghemat waktu, supaya regex tidak dijalankan pada baris yang jelas tidak mungkin berisi NIK, HP, atau email. Baris yang tidak lolos dilewati.

| Baris (sintetis) | Prefilter | Selanjutnya |
|---|---|---|
| `# komentar biasa` | Tidak lolos (0 digit, tanpa `@`) | Dilewati |
| `versi 3.13` | Tidak lolos (3 digit) | Dilewati |
| `nik: 3171011503900001` | Lolos (16 digit) | Lanjut ke regex |
| `budi@perusahaan.co.id` | Lolos (ada `@`) | Lanjut ke regex |

**`rules.py` dan `engine.py`:**

| | `rules.py` | `engine.py` |
|---|---|---|
| Peran | Menyimpan **isi** aturan, tiap jenis PII satu rule | **Menjalankan** semua rule pada baris |
| Isinya | Regex, fungsi `assess` (misalnya `assess_nik`), dan kata konteks tiap rule | Mencari kandidat dengan regex, memanggil `assess`, menerapkan konteks, ambang, dan dedup |
| Sifatnya | Data dan aturan khusus tiap jenis | Logika umum yang sama untuk semua jenis |
| Bila menambah jenis PII baru | Ditambah satu rule di sini | Tidak perlu diubah (KN-07) |
| Bentuk | `Rule(id, regex, assess, context)` | Fungsi yang menerima daftar `Rule` dan sebuah baris |

Contoh (ilustrasi, bukan kode PRISM):

```python
# rules.py: isi aturan
NIK = Rule(id="nik", regex=POLA_NIK, assess=assess_nik, context=["nik", "ktp"])
HP = Rule(id="hp", regex=POLA_HP, assess=assess_hp, context=["hp", "telp", "wa"])
RULES = [NIK, HP]  # urutan ini juga dipakai dedup saat tingkat dan panjang sama

# engine.py: menjalankan aturan
def periksa_baris(baris, rules, min_level):
    for rule in rules:                                   # rule yang sama, cara kerja yang sama
        for m in rule.regex.finditer(baris):             # regex
            tingkat = rule.assess(m.group())             # penilaian bukti
            ...                                          # konteks, ambang, lalu dedup
```

**Regex dan penilaian bukti adalah dua langkah terpisah:**

| | Regex | Penilaian bukti (`assess_nik`) |
|---|---|---|
| Pertanyaan | Apakah ada 16 digit berurutan? | Seberapa kuat bukti bahwa 16 digit ini NIK? |
| Cara kerja | Mencocokkan **bentuk** teks | Memakai **arti** digit: tanggal, kode provinsi, kode kecamatan |
| Yang diketahui | Hanya "ini 16 digit". Tidak tahu `3171` itu Jakarta | Mencari kode di CSV wilayah dan mengecek tanggal |
| Hasil | Kandidat, belum bertingkat | `high`, `medium`, atau `low` |

Regex tidak bisa membuka CSV atau menghitung jumlah hari dalam sebulan, jadi pemeriksaan arti digit dikerjakan fungsi Python terpisah yang dipanggil setelah regex menemukan kandidat.

```python
# Regex: hanya mencari 16 digit
POLA_NIK = re.compile(r"(?<!\d)\d{16}(?!\d)")
kandidat = [m.group() for m in POLA_NIK.finditer(baris)]

# Penilaian bukti: memakai arti digit
def assess_nik(nilai):
    if tanggal_valid(nilai) and kecamatan_valid(nilai):
        return "high"
    if tanggal_valid(nilai) and provinsi_valid(nilai):
        return "medium"
    return "low"
```

Hasil nyata dari skrip ilustrasi (dijalankan 16 Nov. 2026 dengan CSV wilayah di repo, bukan kode PRISM):

| Baris | Regex | Tanggal | Provinsi | Kecamatan | Penilaian |
|---|---|---|---|---|---|
| `nik: 3171011503900001` | kandidat | sah | ya | ya | `high` |
| `kode: 3171991503900001` | kandidat | sah | ya | tidak | `medium` |
| `x: 3171011513900001` (bulan 13) | kandidat | tidak | ya | ya | `low` |
| `ref: 1234567890123456` | kandidat | tidak | ya | tidak | `low` |
| `z: 4171011503900001` | kandidat | sah | tidak | tidak | `low` |
| `pendek: 317101150390001` (15 digit) | tidak ada kandidat | - | - | - | tidak dipanggil |

Kelima baris pertama punya bentuk yang sama di mata regex (16 digit). Hanya penilaian bukti yang membedakan tingkatnya.

### 2.3 Pengguna

| Pengguna | Peran | Yang dibutuhkan dari PRISM |
|---|---|---|
| Developer | Push kode, membaca hasil di halaman Actions, memperbaiki berkas | Job merah saat ada PII. Lokasi, jenis, dan tingkat temuan |
| Pembaca repositori dan log | Tidak memakai PRISM, tetapi terdampak bila PII ada di repo atau di laporan | PII tidak muncul di laporan PRISM |
| Peneliti (penulis) | Menjalankan evaluasi | Laporan JSON dan data berlabel |

### 2.4 Lingkungan operasi

- Python 3.13, sama di lokal dan di CI.
- Runner GitHub Actions untuk pemindaian di CI. Pengembangan lokal di macOS.
- PRISM sendiri hanya memakai library standar Python.
- Hanya saat pengembangan: `pytest` (tes) dan `Faker` (bahan nama dan email untuk data uji). Hanya saat evaluasi: `python-stdnum` (pembanding). Semuanya tidak ikut dipasang untuk menjalankan PRISM di CI. Lihat [library-bawaan-python.md](../research/library-bawaan-python.md).
- Tidak ada panggilan jaringan saat memindai.

### 2.5 Batasan desain

- Hanya library standar Python: `argparse`, `re`, `os`, `sys`, `csv`, `json`, `dataclasses` (daftar lengkap dan contohnya ada di bagian 2.2).
- NER, Presidio, dan Betterleaks tidak dipakai sebagai dependensi. Keduanya hanya pembanding.
- **Tidak ada skor angka.** Penilaian memakai tingkat bukti `high`, `medium`, `low`.
- Hanya PII menurut Pasal 4 UU PDP. Secret dan token tidak dicakup. Severity hanya batasan, bukan fokus.
- GitHub tidak menolak push. Push sudah terjadi sebelum CI berjalan, jadi CI hanya mendeteksi.
- Cara menjalankan: `PYTHONPATH=src python -m prism scan <folder>`. `pyproject.toml` ditunda.

### 2.6 Asumsi dan ketergantungan

- Format PII mengikuti [format-pii-indonesia.md](../research/format-pii-indonesia.md). Langkah 1 harus selesai sebelum langkah 6 dan 7. ⚠️ Belum semua aturan diverifikasi dari sumber resmi.
- Daftar kode wilayah (Kepmendagri 2025) cukup mewakili kode di NIK. NIK lama bisa memuat kode yang tidak ada di daftar. Diterima sebagai batasan.
- Berkas di repositori berupa teks. Berkas biner dilewati.
- Merge PR terblokir hanya bila repositori mengaktifkan *required status checks* ⚠️ (cek dokumentasi GitHub).

### 2.7 Di luar MVP

| Bagian | Dikerjakan kapan |
|---|---|
| Pindai log keluaran tes (T3) | Setelah MVP |
| Riwayat git dan metadata commit | Di luar cakupan |
| Secret, token, kredensial | Di luar cakupan |
| Severity | Batasan |
| Pengecualian per temuan (`prism:allow`, allow list) dan konfigurasi (FR-07, FR-08) | Setelah MVP |
| Kartu kredit dan debit | **Diparkir** (12 Nov. 2026). Formatnya sudah diriset di `format-pii-parkir.md` bagian P2 dan tinggal diputuskan tingkat buktinya. Kredit disebut eksplisit di UU PDP, debit lewat tafsiran |
| NPWP 15 digit (format lama, orang pribadi) | **Diparkir** (12 Nov. 2026). Struktur segmen belum bersumber resmi. NPWP 16 digit orang pribadi sama dengan NIK dan sudah tercakup |
| Nomor rekening, virtual account, paspor, NIP, BPJS, SIM | **Diparkir.** Belum diriset (`format-pii-parkir.md` bagian P3) |
| IP Address | **Tidak dikerjakan dulu** (keputusan 11 Nov. 2026). Disebut eksplisit di Penjelasan Pasal 4 ayat (3) huruf f UU PDP, tetapi risiko temuan palsu tinggi |
| Rule terpisah untuk nomor Kartu Keluarga (KK) | Tidak. KK terdeteksi sebagai `nik` |
| Data umum butir a–e (nama lengkap, jenis kelamin, kewarganegaraan, agama, status perkawinan) | Tahap 2, setelah MVP |
| NER, Presidio atau Betterleaks sebagai dependensi | Tidak dipakai. Keduanya hanya pembanding |
| Package atau GitHub Action yang bisa dipakai ulang | Setelah MVP |
| Mode `--mode log` pada CLI | Ditambah saat T3 |

---

## 3. Kebutuhan spesifik

**Cara membaca tabel:**
- **KF** = kebutuhan fungsional (apa yang dilakukan PRISM). **KN** = kebutuhan non-fungsional (seberapa baik atau dengan batas apa).
- Kolom **Asal** menunjuk ke FR dan NFR di [riset utama](../research/riset-privacy-scanner-cicd.md) dan ke K-xx di [implementasi.md](implementasi.md). Pemetaan lengkap ada di bagian 6.
- Kolom **Cara uji** menyebut bukti yang menyatakan kebutuhan itu terpenuhi.
- Setiap langkah di Lampiran B menyebut kebutuhan mana yang dipenuhinya.

### 3.1 Kebutuhan fungsional

#### A. Penelusuran berkas

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-01 | menyediakan perintah `prism scan <path>` yang memindai satu berkas atau satu folder | FR-01, K-01 | Tes CLI pada berkas dan pada folder |
| KF-02 | mencetak pesan ke stderr dan keluar dengan kode 2 bila `<path>` tidak ada | FR-06, NFR-07 | Tes CLI dengan path salah, hasilnya kode 2 |
| KF-03 | menelusuri folder beserta semua subfolder | FR-01 | Folder uji kecil, jumlah berkas sama dengan hitungan manual |
| KF-04 | melewati folder `.git`, folder dari `--exclude` (boleh diulang), berkas biner (ekstensi umum, atau ada byte nol di 1 KB pertama), dan berkas di atas 1 MB ⚠️. Jumlah yang dilewati dicatat di ringkasan | FR-01, K-09 | Folder uji berisi tiap jenis berkas, angka ringkasan sesuai |
| KF-05 | membaca berkas sebagai teks UTF-8 dengan karakter tak terbaca diganti (`errors="replace"`). Berkas yang gagal dibaca dihitung sebagai error, dan pindai berlanjut ke berkas berikutnya | FR-01, NFR-07 | Berkas tanpa izin baca: jumlah error 1, exit code 2 |
| KF-06 | memeriksa sebuah baris hanya bila baris itu punya paling sedikit 8 karakter digit (walau dipisah spasi, titik, atau strip) atau tanda `@` | K-09 | Tes: baris `0812-3456-7890`, `+62 812 3456 7890`, dan `01.234.567.8-901.000` lolos prefilter |

#### B. Pencarian kandidat

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-07 | mencari kandidat NIK: tepat 16 digit berurutan yang tidak diapit digit lain | FR-03, K-03 | Tes unit: 16 digit terdeteksi, 15 dan 17 digit tidak |
| KF-08 | mencari kandidat nomor HP Indonesia: `08…`, `62…`, `+62…`, dan **tanpa awalan** (`812…`, `8123…`), boleh dipisah spasi, strip, atau titik di antara kelompok digit (keputusan 24 Nov. 2026) | FR-03, K-03 | Tes unit pada enam bentuk: `081234567890`, `81234567890`, `0812-3456-7890`, `812-3456-7890`, `+6281234567890`, `+62 812-3456-7890` |
| KF-09 | mencari kandidat email: subset praktis RFC 5322 | FR-03, K-03 | Tes unit: bentuk sah terdeteksi, bentuk di luar batas panjang tidak |
| KF-10 | melaporkan NPWP orang pribadi (16 digit) dan nomor KK sebagai jenis `nik`, tanpa rule terpisah | FR-03 | Data uji berisi satu NPWP orang pribadi dan satu KK, keduanya dilaporkan sebagai `nik` |

**Pola regex:**
- NIK: `(?<!\d)\d{16}(?!\d)`
- HP: `(?:\+62|62|0)?8[1-9]\d{7,10}`, dengan pemisah opsional (spasi, `-`, atau `.`) di antara kelompok digit (termasuk setelah `+62`) dan batas bukan-digit di kiri dan kanan (`(?<!\d)` dan `(?!\d)`). Awalan dibuat opsional agar bentuk tanpa `0` dikenali (keputusan 24 Nov. 2026: isian sering memuat kode negara di kolom terpisah ⚠️ asumsi penyusun). Digit kedua `1` sampai `9` menurut Permenkominfo 14/2018 (dicek ke PDF, 24 Nov. 2026): NDC seluler 3 digit `8XY`, ditulis `08XY` dengan X≠0,6 (`086X` memakai X≠1, `0861x` adalah kode akses data, `0801`–`0809` layanan Intelligent Network, bukan HP) (hlm. cetak 32 dan 40). Regulasi hanya memuat **struktur**, bukan tabel per operator, dan tidak memberi batas bawah panjang nomor pelanggan. Nomor internasional maksimum 15 digit, jadi paling banyak 13 digit setelah `62`. Panjang 9 sampai 12 digit setelah `8` menurut metadata komunitas ⚠️ (libphonenumber, bukan sumber pemerintah, lebih ketat dari batas 13). Pola ini hanya titik awal, bentuk akhirnya ditetapkan di langkah 7.
- Email: local-part maksimum 64 karakter, domain maksimum 255 karakter, TLD minimal 2 huruf.
- Dasar semua pola: [format-pii-indonesia.md](../research/format-pii-indonesia.md) bagian 2, 6, dan 7. ⚠️ NIK yang ditulis dengan spasi atau strip belum ditangani (bagian 5.2).

#### C. Penilaian tingkat bukti

**KF-11. PRISM harus menilai tiap kandidat NIK** dengan tiga pemeriksaan di bawah, lalu memberi tingkat sesuai tabel. (Asal: K-04, NFR-03. Cara uji: tes unit tiap tingkat.)

| Pemeriksaan | Isi |
|---|---|
| Tanggal | Digit 7–8 (hari) bernilai 01–31 untuk laki-laki atau 41–71 untuk perempuan. Digit 9–10 (bulan) bernilai 01–12. Jumlah hari sesuai bulan, 29 Februari diterima. Tahun dan nomor urut tidak dicek |
| Provinsi | 2 digit pertama ada di `provinsi.csv` (38 kode) |
| Kecamatan | 6 digit pertama ada di `kecamatan.csv` (7.285 kode) |

| Tingkat | Syarat | Peluang lolos kebetulan pada 16 digit acak ⚠️ |
|---|---|---|
| `high` | Tanggal sah **dan** kecamatan terdaftar | ±0,053% |
| `medium` | Tanggal sah dan provinsi terdaftar, tetapi kecamatan tidak ditemukan | ±2,73% (hitungan: [format-pii-indonesia.md](../research/format-pii-indonesia.md) Lampiran B) |
| `low` | Selainnya, termasuk hanya 16 digit acak | - |

- Nomor urut (4 digit terakhir) tidak dicek.
- NIK berawalan `99` (WNI di luar negeri) belum ditangani dan jatuh ke `low`. Lihat [format-pii-parkir.md](../research/format-pii-parkir.md) bagian P4.
- Nomor KK tidak punya rule sendiri. Strukturnya mirip NIK, jadi KK dilaporkan sebagai `nik` (KF-10).
- Uji wajib: `high` (Jakarta Pusat, Gambir, laki-laki dan perempuan), `medium` karena kecamatan tidak terdaftar, `low` karena bulan salah (walau kecamatan terdaftar), `low` karena provinsi tidak terdaftar, dan `low` karena 16 digit acak. Contoh nilai sintetis: [format-pii-indonesia.md](../research/format-pii-indonesia.md) bagian 2.4.

**KF-12. PRISM harus menilai tiap kandidat HP** sesuai tabel. **Disetujui sebagai hipotesis (24 Nov. 2026)**, tingkat diuji di U5. (Asal: K-04. Cara uji: tes unit tiap baris tabel.)

| Tingkat | Syarat | Alasan |
|---|---|---|
| `high` | Berawalan `+62`, atau berawalan `0` dengan pemisah di antara kelompok digit (`0812-3456-7890`) | Tanda `+` dan pemisah jarang muncul kebetulan |
| `high` | Berawalan `62` (tanpa `+`) dengan pemisah (`62 812-3456-7890`). Perluasan penyusun di langkah 7, ditulis ke tabel dan disetujui pengguna 3 Des. 2026 | Alasan sama dengan `0` berpemisah |
| `medium` | Digit polos berawalan `08` atau `62`, panjang sesuai | Peluang kebetulan pada digit acak ±0,9% (`08…`) dan ±0,09% (`62…`) ⚠️ perkiraan |
| `medium` | Tanpa awalan, berpemisah dengan pola 3-4-4 (`812-3456-7890`) ⚠️ hipotesis | Pola 3-4-4 berawalan `8x` jarang muncul kebetulan. Belum dihitung |
| `low` | Tanpa awalan, digit polos (`81234567890`). Naik ke `medium` hanya bila ada kata konteks (KF-14) | Terlalu ambigu: angka 11 digit berawalan `8x` bisa berupa ID atau nominal. Pada ambang bawaan **tidak dilaporkan** tanpa kata konteks di baris yang sama (keputusan 24 Nov. 2026, pilihan (a)) |

**KF-13. PRISM harus menilai tiap kandidat email berdasarkan domainnya** sesuai tabel. **Disetujui (24 Nov. 2026).** (Asal: K-04. Cara uji: tes unit tiap baris tabel.)

| Tingkat | Syarat | Alasan |
|---|---|---|
| `medium` | Bentuk sah dan domain ada di daftar penyedia email pribadi: `gmail.com`, `googlemail.com`, `yahoo.com`, `yahoo.co.id`, `ymail.com`, `outlook.com`, `hotmail.com`, `live.com`, `msn.com`, `icloud.com`, `me.com`, `proton.me`, `protonmail.com` | Email pribadi lazimnya memakai penyedia umum. Daftar disusun sendiri ⚠️ tidak bersumber. Disimpan sebagai berkas data, bukan di dalam kode |
| `low` | Bentuk sah, domain di luar daftar (termasuk domain perusahaan, `example.com`, dan alamat SSH seperti `git@github.com:user/repo.git`) | Alamat perusahaan tidak dipedulikan (keputusan penyusun). Alamat kantor `nama.lengkap@perusahaan` sebenarnya tetap data pribadi menurut European Commission, diterima sebagai batasan |

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-14 | menaikkan tingkat satu tingkat (`low` jadi `medium`, `medium` jadi `high`, `high` tetap) bila ada kata konteks di baris yang sama, dalam jarak ±40 karakter ⚠️ dari kandidat. Kata konteks (tanpa membedakan huruf besar kecil, dicocokkan sebagai **kata utuh**): NIK `nik`, `ktp`. HP `hp`, `telp`, `telepon`, `wa`, `whatsapp`, `kontak`, `phone`, `mobile`, `tel`, `msisdn` (kata Inggris ditambah 26 Nov. 2026 karena nama field di kode dan basis data lazim berbahasa Inggris), `ponsel`, `handphone`, `seluler`, `selular`, `contact` (ditambah 3 Des. 2026 karena kalibrasi menunjukkan sinonim ini terlewat; daftar disusun manual, bukan dari korpus). Email `email`, `surel`, `mail`. Untuk berkas `.csv` dan `.tsv`, **judul kolom** tempat kandidat berada juga dibaca sebagai konteks (keputusan 26 Nov. 2026) | K-04 | Tes: NIK `low` dengan dan tanpa kata `nik`. HP dan email dengan dan tanpa kata konteks. CSV dengan dan tanpa judul kolom |
| KF-15 | membuang kandidat yang tingkatnya di bawah `--min-level` (bawaan `medium`). Yang dibuang karena `low` dihitung sebagai `suppressed_low`, nilainya tidak dicetak | K-04, NFR-03 | Tes: tanpa kata konteks `low` dibuang dan terhitung. `--min-level low` melaporkan semuanya |
| KF-16 | bila dua temuan beririsan, memilih tingkat tertinggi, lalu yang terpanjang, lalu urutan rule (NIK lebih dulu) | K-04, K-10 | Tes: dua rule mencocokkan rentang yang sama |

**Cara kerja konteks (KF-14):**
- **Urutan:** konteks dikerjakan **setelah** penilaian bukti dan **sebelum** ambang.
- **Cara:** PRISM mencari kata petunjuk di baris yang sama, dalam jarak ±40 karakter dari kandidat, baik sebelum maupun sesudahnya. Bila ada, tingkat naik satu. `high` tetap `high`.
- **Jendela:** 40 karakter tepat di kiri kandidat dan 40 tepat di kanannya. Sebuah kata hanya dihitung bila seluruhnya berada di dalam jendela. Isi kandidat sendiri tidak dibaca (local-part email `hp@…` bukan konteks).
- **Kata utuh:** teks jendela dipecah menjadi kata dari huruf `a`–`z`. Garis bawah, strip, titik, spasi, angka, dan batas huruf kecil-besar (camelCase) menjadi pemisah. Jadi `no_hp`, `phone-number`, `phoneNumber`, `noHP`, `e-mail`, dan `hp2` terbaca, sedangkan `water` tidak memicu `wa` dan `nohp` (tanpa pemisah apa pun) tidak terbaca. Alasan: `wa` sebagai potongan akan cocok dengan banyak kata biasa ⚠️ keputusan penyusun.
- **Judul kolom CSV:** untuk `.csv` dan `.tsv`, baris pertama dicatat sebagai header (tanpa prefilter, karena header biasanya tak berisi digit). Pembatas dipilih dari koma, titik koma, atau tab yang paling sering muncul di header. Kandidat dipetakan ke kolomnya dengan menghitung pembatas di luar tanda kutip, lalu judul kolom itu dibaca bersama jendela. Batas: sel bertanda kutip yang berisi baris baru tidak didukung, dan hanya baris pertama yang dianggap header.
- **Email di luar daftar domain pribadi tidak dinaikkan oleh konteks** (keputusan 26 Nov. 2026, sejalan dengan KF-13: alamat perusahaan tidak dipedulikan). `email: info@pt-abc.co.id` tetap `low`. Email `medium` tetap bisa naik ke `high`.
- **Contoh langkah demi langkah:** baris `nik: 3171011503900001`.
  1. Prefilter: 16 digit, lolos.
  2. Regex: kandidat `3171011503900001`.
  3. Penilaian bukti: tanggal sah, kecamatan terdaftar, hasilnya `high`.
  4. Konteks: ada kata `nik`. Sudah `high`, jadi tidak berubah.
  5. Ambang: `high` lolos.
  6. Dedup: tidak ada irisan, lalu dilaporkan dengan nilai di-mask.

| Baris (sintetis) | Tingkat awal | Konteks | Akhir |
|---|---|---|---|
| `nik: 3171011503900001` | `high` | Ada `nik`, tetapi sudah `high` | `high`, dilaporkan |
| `nik: 1234567890123456` | `low` (tanggal tidak sah) | Ada `nik`, naik satu | `medium`, dilaporkan |
| `ref: 1234567890123456` | `low` | Tidak ada kata petunjuk | `low`, dibuang |

- **Alasan:** regex dan penilaian bukti tidak bisa membedakan NIK yang formatnya salah dari 16 digit acak, misalnya nomor rekening. Kata `nik` di dekatnya menambah bukti.
- **Batas:** aturan "naik satu tingkat" adalah hipotesis tanpa dasar teori, diuji di langkah 13 (U5). Konteks hanya dicari di baris yang sama, jadi judul kolom CSV (`nik`) yang ada di baris lain tidak terjangkau.

**Cara kerja ambang (KF-15):**
- Tingkat berurutan: `low` < `medium` < `high`. Ambang adalah batas bawah yang dilaporkan: `--min-level medium` berarti `medium` dan `high` dilaporkan.
- Ambang tidak mengubah tingkat. Ia hanya menentukan kandidat mana yang dilaporkan dan mana yang dibuang.
- Hanya temuan yang **dilaporkan** yang membuat exit code 1. Kandidat yang dibuang tidak menggagalkan job.
- `suppressed_low` adalah jumlah kandidat `low` yang dibuang. Nilainya tidak dicetak. Angka ini hanya memberi tahu bahwa ada kandidat lemah yang tidak dilaporkan.

Contoh: satu pindai menemukan tiga kandidat NIK sintetis: A `3171011503900001` (`high`), B `3171991503900001` (`medium`, kecamatan tidak terdaftar), C `1234567890123456` (`low`).

| `--min-level` | Dilaporkan | Dibuang | `suppressed_low` | Exit code |
|---|---|---|---|---|
| `medium` (bawaan) | A, B | C | 1 | 1 |
| `low` | A, B, C | tidak ada | 0 | 1 |
| `high` | A | B, C | 1 ⚠️ | 1 |

⚠️ Menurut rumusan sekarang, hanya kandidat `low` yang dihitung. Pada `--min-level high`, kandidat `medium` yang dibuang (B) tidak terhitung di mana pun. Perlu diputuskan apakah ringkasan juga menghitung `medium` yang dibuang.

**Cara kerja dedup (KF-16):**
- **Masalah yang diselesaikan:** dua rule bisa mengenali teks yang sama atau sebagian sama. Tanpa dedup, satu data dilaporkan dua kali dan jumlah temuan membengkak.
- **Kapan:** per baris, **setelah** penilaian tingkat, konteks, dan ambang. Yang diproses hanya temuan yang sudah lolos ambang.
- **"Beririsan":** dua temuan di baris yang sama yang rentang kolomnya berbagi paling sedikit satu karakter. Ini tafsiran penulis ⚠️. Temuan yang tidak beririsan dengan siapa pun tidak disentuh dan tetap dilaporkan semua.
- **Cara memilih pemenang,** berurutan:
  1. Tingkat lebih tinggi menang (`high` di atas `medium`).
  2. Bila tingkat sama, yang lebih panjang menang.
  3. Bila panjang juga sama, urutan rule menentukan (NIK, lalu HP, lalu email). Kasus ini jarang. Aturan ini hanya berjaga-jaga.
- **Langkah:**
  1. Kumpulkan temuan satu baris yang sudah lolos ambang.
  2. Urutkan menurut tiga aturan di atas.
  3. Ambil yang teratas.
  4. Buang temuan lain yang beririsan dengannya.
  5. Ulangi sampai tidak ada yang tersisa.

| Baris (sintetis) | Temuan sebelum dedup | Hasil | Alasan |
|---|---|---|---|
| `hp: 08123456789, email: budi@gmail.com` | HP `medium`, email `medium` | **2 temuan** | Tidak beririsan, jadi tidak ada yang dibuang |
| `08123456789@gmail.com` | HP `medium` (11 karakter), email `medium` (21 karakter), beririsan | **1 temuan: email** | Tingkat sama, email lebih panjang |
| `kontak: 08123456789@gmail.com` | HP `high` (`kontak` menaikkan `medium`), email `medium`, beririsan | **1 temuan: HP** | Contoh asli di versi sebelumnya (tanpa menghitung bahwa `kontak` adalah kata konteks HP) mengira keduanya `medium`. Dikoreksi 26 Nov. 2026 saat tes ditulis |
| `kontak: +6281234567890@gmail.com` | HP `high`, email `medium`, beririsan | **1 temuan: HP** ⚠️ | Tingkat didahulukan daripada panjang, jadi HP menang walau lebih pendek. Bila regex email menerima `+`. Perlu dilihat apakah ini wajar saat pengujian |

#### D. Pelaporan

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-17 | mencetak tiap temuan ke log dengan bentuk `berkas:baris:kolom  rule  tingkat  nilai-mask`, lalu satu baris ringkasan | FR-04, K-05 | Tes keluaran. Contoh di 3.2.2 |
| KF-18 | menulis laporan JSON bila diberi `--json` dan `--output <berkas>` | FR-05, K-08 | Tes struktur JSON. Contoh di 3.2.3 |
| KF-19 | memuat ringkasan: jumlah berkas diperiksa, dilewati, dan error, jumlah baris, jumlah temuan per jenis, dan `suppressed_low` | FR-05, K-08 | Tes ringkasan pada folder uji |
| KF-20 | menyamarkan nilai di semua keluaran (teks, JSON, pesan error, log) sesuai aturan di bawah tabel, selalu aktif, tanpa opsi menampilkan nilai utuh | NFR-04, K-07 | Tes mask. Tes "nilai utuh tidak muncul di keluaran" |
| KF-21 | keluar dengan exit code 2 bila ada error pindai (didahulukan). Jika tidak, 1 bila ada temuan. Jika tidak, 0 | FR-06, NFR-07, K-06 | Tiga exit code terbukti lewat tes CLI |

**Aturan mask (KF-20):**
- **NIK dan HP:** semua karakter diganti `*` kecuali 4 karakter terakhir. Nilai berpanjang 4 karakter atau kurang disamarkan seluruhnya.
- **Email:** seluruh bagian sebelum `@` diganti `*`. `@` dan domain tetap tampil. Email tanpa `@` (tidak seharusnya terjadi) memakai aturan NIK dan HP.
- Panjang nilai tetap. Alat: fungsi `mask()` buatan sendiri, tanpa library.

| Jenis | Nilai sintetis | Hasil mask |
|---|---|---|
| NIK | `3171011503900001` | `************0001` |
| HP | `081234567890` | `********7890` |
| Email | `budi@example.com` | `****@example.com` |

Alasan dan batas metode ini ada di bagian 4.3.

#### E. Pipeline CI

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-22 | punya workflow `.github/workflows/privacy-scan.yml` yang jalan pada `push` dan `pull_request`, dengan langkah: checkout, setup Python (versi sama dengan lokal), pindai dengan `--json --output prism-report.json`, dan unggah `prism-report.json` sebagai artifact (`if: always()`) | FR-06, K-09, NFR-01 | Run nyata di GitHub. Tangkapan layar |
| KF-23 | membuat job merah bila exit code bukan 0, dan hijau bila 0 | FR-06, K-06 | Push berkas bersih: hijau. Push berkas berisi NIK sintetis: merah. Hapus berkas itu: hijau lagi |
| KF-24 | mengecualikan folder data uji PII sintetis (`data/synthetic`, `tests`, `evaluation/results`) di perintah CI lewat `--exclude`, supaya data uji tidak ikut dilaporkan | FR-07 (sebagian) | Pindai lokal dengan perintah CI yang sama. Dokumen di `docs/` dicek apakah memicu temuan |

#### F. Pendukung penelitian

| ID | PRISM harus | Asal | Cara uji |
|---|---|---|---|
| KF-25 | punya data uji sintetis berlabel: `data/synthetic/` (CSV, YAML, Markdown, kode berkomentar) dan `data/labels/ground_truth.csv` dengan kolom `berkas, baris, jenis, label, level_diharapkan, asal_sampel, kata_konteks, jenis_berkas, split` (tanpa kolom "bidang"). Sumber: D1 repo tiruan, D2 sekitar 30 kasus tulisan tangan, D3 pembanding python-stdnum, D4 repo publik (opsional). Tahap pertama memakai **satu bidang** sebagai tema. Dibagi **per berkas** menjadi `kalibrasi` dan `uji`. Positif: NIK untuk tiap tingkat, HP, email (domain di daftar penyedia pribadi), satu NPWP orang pribadi, satu KK. Negatif pengecoh: 16 digit tidak valid, nomor rekening, ID transaksi, timestamp, UUID | NFR-03 | `assess_nik` memberi tingkat sama dengan `level_diharapkan`. Jumlah positif dan negatif tercatat. Tidak ada berkas di dua `split`. Tidak ada data asli orang |
| KF-26 | punya skrip evaluasi `evaluation/scripts/evaluate.py` yang menghitung precision, recall, F1, dan FPR untuk tiap ambang (`low`, `medium`, `high`), precision per tingkat, dan waktu pindai, dengan pembanding baseline `\d{16}` polos dan python-stdnum. Ambang dan aturan konteks ditetapkan dari data `kalibrasi`, dibekukan, lalu data `uji` dijalankan **sekali** | NFR-02, NFR-03 | Angka keluar dan hasilnya sama bila diulang. Jumlah sampel tiap sel dilaporkan. Skrip diuji dengan contoh kecil berhasil hitungan tangan |
| KF-27 | punya tes otomatis `pytest` untuk validasi NIK, mask, prefilter, dedup, struktur JSON, dan exit code. Tes ditulis bersamaan dengan langkahnya, dan langkah 11 menutup celah (⚠️ Usulan) | NFR-07 | `PYTHONPATH=src pytest` hijau. Tiap KF punya paling sedikit satu tes |
| KF-28 | memindai **nama** tiap berkas dan folder yang ditemui dengan rule dan alur yang sama dengan isi berkas (bukti, konteks, ambang, dedup). Termasuk berkas yang isinya dilewati (biner, lebih dari 1 MB, symlink) dan symlink folder. Tidak dipindai: nama folder akar yang diberikan pengguna, folder yang dikecualikan, dan `.git`. Berkas tunggal yang dipindai: namanya dipindai. Lokasi temuan `berkas:0:kolom`: baris 0 berarti nama, kolom dihitung di dalam nama (mulai 1). Nama berkas CSV tidak memakai judul kolom | K-03, K-05 (perluasan 26 Nov. 2026) | Tes: `KTP_<nik>.jpg` biner dilaporkan di baris 0. Folder bernama NIK dilaporkan. Nama `low` tidak dilaporkan pada ambang bawaan dan terhitung di `suppressed_low` |
| KF-29 | menyamarkan PII di **semua path dan pesan** yang dicetak atau ditulis: baris temuan, baris `ERROR`, `Memindai:`, `Laporan JSON:`, pesan di stderr, dan `location.file` di JSON. Yang disamarkan: kandidat bertingkat di atas atau sama dengan ambang pengguna, tetapi ambang efektif tidak pernah di atas `medium` (pada `--min-level high`, `medium` tetap disamarkan). Aturan penyamarannya `mask()`. Berkas tetap dibaca dan ditulis di path aslinya, hanya tampilannya yang disamarkan | K-07, NFR-04 (perluasan 26 Nov. 2026) | Tes: path berisi NIK tidak muncul utuh di stdout, stderr, JSON, dan pesan error baca |

### 3.2 Kebutuhan antarmuka

#### 3.2.1 Antarmuka baris perintah

Perintah: `PYTHONPATH=src python -m prism scan <path> [opsi]`

| Opsi | Arti | Bawaan |
|---|---|---|
| `<path>` | Berkas atau folder yang dipindai | Wajib |
| `--min-level {low,medium,high}` | Tingkat terendah yang dilaporkan | `medium` |
| `--exclude <folder>` | Folder yang dilewati. Boleh diulang | Tidak ada |
| `--json` | Tulis laporan JSON | Mati |
| `--output <berkas>` | Berkas tujuan laporan JSON | Wajib bersama `--json`. Salah satu tanpa yang lain ditolak dengan exit code 2 (keputusan 26 Nov. 2026) |

| Exit code | Arti |
|---|---|
| 0 | Pindai selesai, tidak ada temuan |
| 1 | Pindai selesai, ada temuan |
| 2 | Ada error pindai (path salah atau berkas gagal dibaca). Didahulukan di atas 1 |

**Perintah dan rule adalah dua hal berbeda:**

| | Perintah (dibaca `argparse` di `cli.py`) | Rule (di `rules.py`) |
|---|---|---|
| Isinya | Instruksi untuk satu kali jalan: folder mana yang dipindai, opsi apa | Definisi tiap jenis PII: regex, fungsi penilaian, kata konteks |
| Siapa yang menentukan | Pengguna atau workflow, setiap menjalankan | Penulis PRISM, di dalam kode |
| Kapan berubah | Bisa berbeda tiap run | Tetap sampai kodenya diubah |
| Contoh | `scan . --min-level medium --exclude tests` | Regex NIK `(?<!\d)\d{16}(?!\d)` |

Pengguna tidak bisa mengubah rule lewat perintah.

#### 3.2.2 Keluaran teks di log job

Contoh di bawah adalah rancangan, bukan keluaran nyata. Semua nilai sintetis.

**Urutan keluaran.** PRISM mengumpulkan semua hasil lebih dulu, lalu mencetak dan menulis setelah pindai selesai.

Log job, dari atas ke bawah:
1. Baris perintah `Run PYTHONPATH=src python -m prism scan ...`. Dicetak GitHub Actions, bukan PRISM.
2. `Memindai: <path>`.
3. `Berkas: N diperiksa, N dilewati, N error`.
4. Satu baris per temuan: `berkas:baris:kolom  rule  tingkat  nilai-mask`. Bila ada error baca, barisnya `ERROR <berkas>: <sebab>`. Baris `ERROR` tercetak sebelum baris temuan, di stdout, supaya satu log berurutan (keputusan 26 Nov. 2026). Urutan antartemuan: berkas, lalu baris, lalu kolom (diurutkan menurut teks path, bukan urutan penelusuran).
5. Satu baris ringkasan: jumlah temuan per jenis, jumlah `low` yang tidak dilaporkan, dan nama berkas JSON bila ada.
6. `Error: Process completed with exit code N`. Dicetak GitHub Actions bila exit code bukan 0.

JSON, dari atas ke bawah: `schema_version`, lalu `findings[]`, lalu `scan{}`. Berkas ini ditulis di akhir pindai pada semua hasil (0, 1, atau 2) bila `--json --output` dipakai. Setelah PRISM selesai, workflow mengunggahnya sebagai artifact (`if: always()`). ⚠️ Rincian tiap error baca hanya ada di log. JSON hanya memuat jumlahnya (`scan.errors`).

Log job saat ada temuan (exit 1):

```
Run PYTHONPATH=src python -m prism scan . --exclude data/synthetic --exclude tests --json --output prism-report.json
Memindai: .
Berkas: 41 diperiksa, 7 dilewati, 0 error

app/seed_users.csv:12:34   nik    high    ************0001
docs/kontak.md:5:20        hp     medium  ********7890
config/app.yaml:8:14       email  medium  ****@gmail.com

3 temuan (nik 1, hp 1, email 1). Tidak dilaporkan: 2 kandidat low. Laporan JSON: prism-report.json
Error: Process completed with exit code 1.
```

Baris terakhir adalah pesan bawaan GitHub saat step keluar dengan kode bukan 0 ⚠️. Tingkat HP dan email di contoh hanya ilustrasi, karena tingkatnya belum ditentukan (langkah 7).

Log job saat bersih (exit 0):

```
Memindai: .
Berkas: 41 diperiksa, 7 dilewati, 0 error
0 temuan. Tidak dilaporkan: 0 kandidat low.
```

Log job saat error pindai (exit 2):

```
Memindai: .
Berkas: 40 diperiksa, 7 dilewati, 1 error
ERROR config/legacy.dat: tidak bisa dibaca (Permission denied)
0 temuan. Pindai tidak lengkap.
Error: Process completed with exit code 2.
```

#### 3.2.3 Keluaran JSON

| Field | Isi |
|---|---|
| `schema_version` | Versi skema. Sekarang `1` |
| `findings[]` | Daftar temuan yang dilaporkan |
| `findings[].rule_id` | `nik`, `hp`, atau `email` |
| `findings[].level` | `high`, `medium`, atau `low` (`low` hanya bila `--min-level low`) |
| `findings[].location` | `file`, `line`, `column`, `target`. `target` bernilai `content` bila PII ada di isi berkas, atau `name` bila ada di nama berkas atau folder (KF-28, `line` selalu 0). `target` ditambahkan 26 Nov. 2026 dan baru ditulis di tabel ini 3 Des. 2026 |
| `findings[].match.value` | Nilai yang sudah di-mask |
| `scan` | Ringkasan: `mode` (`repo`), `files`, `skipped`, `lines`, `lines_prefiltered`, `findings`, `findings_by_rule`, `suppressed_low`, `errors`, `min_level`. `lines_prefiltered` (baris yang lolos prefilter) dan `findings_by_rule` (jumlah per jenis, KF-19) ditambahkan 26 Nov. 2026 di luar contoh awal |

`prism-report.json` untuk run pertama:

```json
{
  "schema_version": 1,
  "findings": [
    {"rule_id": "nik", "level": "high",
     "location": {"file": "app/seed_users.csv", "line": 12, "column": 34, "target": "content"},
     "match": {"value": "************0001"}},
    {"rule_id": "hp", "level": "medium",
     "location": {"file": "docs/kontak.md", "line": 5, "column": 20, "target": "content"},
     "match": {"value": "********7890"}},
    {"rule_id": "email", "level": "medium",
     "location": {"file": "config/app.yaml", "line": 8, "column": 14, "target": "content"},
     "match": {"value": "****@gmail.com"}}
  ],
  "scan": {"mode": "repo", "files": 41, "skipped": 7, "lines": 1284, "lines_prefiltered": 96,
           "findings": 3, "findings_by_rule": {"nik": 1, "hp": 1, "email": 1},
           "suppressed_low": 2, "errors": 0, "min_level": "medium"}
}
```

Perbedaan log job dan JSON:

| Aspek | Log job | `prism-report.json` |
|---|---|---|
| Dibaca oleh | Manusia, di halaman Actions | Program atau skrip (misalnya `evaluate.py`) |
| Dibuat oleh | Dicetak PRISM. GitHub menyimpannya otomatis | Ditulis PRISM bila ada `--json --output`. Tersimpan di GitHub hanya bila diunggah sebagai artifact |
| Cara membuka | Klik run, lalu step | Klik run, bagian *Artifacts*, unduh |
| Nilai PII utuh | Tidak (di-mask) | Tidak (di-mask) |

#### 3.2.4 Antarmuka GitHub Actions

- Berkas: `.github/workflows/privacy-scan.yml`. Pemicu: `push` dan `pull_request`. Workflow juga perlu jalan saat push ke branch, bukan hanya saat PR dibuka, supaya developer tahu sebelum membuat PR.
- Langkah: `actions/checkout`, `actions/setup-python`, perintah pindai, `actions/upload-artifact`.
- Perintah pindai di CI:
  `PYTHONPATH=src python -m prism scan . --exclude data/synthetic --exclude tests --exclude evaluation/results --json --output prism-report.json`
- Versi ketiga Action di-pin ⚠️ (cek versi terbaru di dokumentasi sebelum dipakai).
- Bila branch punya PR terbuka, tiap push memicu dua job (satu dari `push`, satu dari `pull_request`). Itu normal ⚠️.

#### 3.2.5 Data referensi

| Berkas | Isi | Dipakai oleh |
|---|---|---|
| `src/prism/data/kode-wilayah/provinsi.csv` | 38 kode provinsi (2 digit) | KF-11 |
| `src/prism/data/kode-wilayah/kecamatan.csv` | 7.285 kode kecamatan (6 digit) | KF-11 |
| `src/prism/data/kode-wilayah/kabkota.csv` | 514 kode kabupaten dan kota (4 digit) | Tidak dipakai di MVP |
| Daftar domain email pribadi (13 domain awal di KF-13; nama dan lokasi berkas ditetapkan di langkah 7, di bawah `src/prism/data/`) | Satu domain per baris. Disusun sendiri ⚠️ tidak bersumber | KF-13 |

- Kolom: `kode` dan `nama`. Kode ditulis tanpa titik dan dibaca sebagai teks supaya angka nol di depan tidak hilang.
- Dimuat sekali per pindai, bukan per baris.
- Sumber, versi, dan hasil verifikasi: [kode-wilayah/README.md](../../src/prism/data/kode-wilayah/README.md). Datanya wilayah administrasi, bukan data pribadi.

### 3.3 Kebutuhan non-fungsional

| ID | Kategori | PRISM harus | Asal | Cara ukur atau uji |
|---|---|---|---|---|
| KN-01 | Integrasi | berjalan di runner lewat konfigurasi workflow, tanpa memasang paket pihak ketiga | NFR-01, K-09 | Workflow nyata berjalan hijau dan merah |
| KN-02 | Kinerja | cukup cepat untuk dipakai di pipeline | NFR-02, K-09 | Waktu pindai diukur dan dicatat di evaluasi. Belum ada target angka ⚠️ |
| KN-03 | Efektivitas deteksi | mendeteksi pola PII dalam cakupannya | NFR-03 | Precision, recall, F1, FPR pada data berlabel. Belum ada target angka ⚠️ |
| KN-04 | Keamanan | tidak menampilkan PII utuh dan tidak mengirim data ke layanan luar | NFR-04, K-07, K-11 | Tes "nilai utuh tidak muncul". Tidak ada panggilan jaringan di kode |
| KN-05 | Kemudahan dipahami | menampilkan lokasi, jenis, dan tingkat tiap temuan, sehingga developer tahu apa yang harus diperbaiki | NFR-05, K-05 | Contoh keluaran 3.2.2. Orang lain bisa menjalankan PRISM dari README tanpa bertanya |
| KN-06 | Keterulangan | memberi hasil sama untuk input sama, dan membedakan gagal pindai dari bersih | NFR-07, K-06, K-10 | Evaluasi diulang menghasilkan angka sama. Exit code 2 vs 0 |
| KN-07 | Kemudahan perawatan | menyimpan tiap rule sebagai objek `Rule` terpisah, sehingga rule baru bisa ditambah tanpa mengubah mesin | NFR-06 | Tinjau kode: rule baru cukup di `rules.py` |
| KN-08 | Kesamaan lingkungan | memakai versi Python yang sama di lokal dan CI (3.13) | K-09 | Versi di workflow sama dengan lokal |

---

## 4. Keputusan dan alasannya

### 4.1 Tabel keputusan

| Hal | Pilihan MVP | Alasan |
|---|---|---|
| Bahasa (KN-01) | Python, hanya library standar (`argparse`, `re`, `os`, `sys`, `csv`, `json`, `dataclasses`) | Ringan dan mudah dipasang di runner |
| Cara menjalankan | `PYTHONPATH=src python -m prism scan <folder>` | Paling sederhana untuk pemula. `pyproject.toml` ditunda |
| Opsi CLI (3.2.1) | `--min-level` (`low`, `medium`, `high`; bawaan `medium`), `--exclude <folder>` (boleh berulang), `--json`, `--output <berkas>` | Seperlunya |
| Tingkat bukti (KF-11 sampai KF-13) | Tiap rule memberi `high`, `medium`, atau `low` menurut bukti yang terpenuhi. **Tidak ada skor angka** | Skor angka butuh dasar kalibrasi dari data berlabel yang belum ada. Tingkat hanya mengurutkan bukti |
| Konteks (KF-14) | Kata petunjuk dicari di baris yang sama, ±40 karakter ⚠️. Bila ada, tingkat naik satu | **Hipotesis** tanpa dasar teori. Diuji di U5 ⚠️ |
| Prefilter baris (KF-06) | Lanjut bila jumlah karakter digit di baris ≥ 8 (walau dipisah spasi, titik, atau strip) atau ada `@` | HP (`0812-3456-7890`) yang dipisah strip atau spasi tidak punya 8 digit berurutan, jadi syarat "berurutan" akan melewatkannya |
| Dedup (KF-16) | Temuan beririsan: tingkat tertinggi, lalu terpanjang, lalu urutan rule (NIK lebih dulu) | Berjaga bila dua rule mencocokkan rentang yang sama |
| Laporan (KF-20) | Masking parsial. NIK dan HP: 4 karakter terakhir, sisanya `*`. Email: bagian sebelum `@` jadi `*`, domain tetap. Selalu aktif. Fungsi `mask()` buatan sendiri, tanpa library | NFR-04. Rincian di 4.3 |
| Exit code (KF-21) | 2 jika ada error pindai (didahulukan). Jika tidak, 1 jika ada temuan. Jika tidak, 0 | Gagal pindai tidak boleh terlihat bersih. Keduanya tetap menggagalkan job |
| Berkas dilewati (KF-04) | `.git`, biner (ekstensi umum atau ada byte nol), file di atas 1 MB ⚠️, folder `--exclude` | Sederhana dan cukup untuk repo kecil |
| Python di CI (KN-08) | Samakan dengan lokal (3.13) | Hindari beda perilaku |

### 4.2 Dasar dan batas penilaian NIK

- Tingkat mengikuti kekuatan bukti: makin kecil peluang lolos kebetulan, makin tinggi tingkatnya. Persentase di tabel KF-11 dihitung dari angka acak yang merata (asumsi), jadi hanya gambaran. Angka sebenarnya diukur di uji U5.
- `low` tidak dilaporkan pada ambang bawaan. Jumlahnya dicatat di ringkasan (`suppressed_low`), nilainya tidak dicetak.
- Kata konteks (`nik`, `ktp`) menaikkan satu tingkat. Jadi 16 digit `low` dengan kata `nik` di baris yang sama menjadi `medium`.
- **Akibatnya, NIK asli yang formatnya salah (misalnya bulan 13) menjadi `low`**, walaupun kecamatannya terdaftar. Ia hanya dilaporkan bila ada kata konteks di baris yang sama. Ini diterima dengan sengaja untuk menekan temuan palsu. Seberapa sering terjadi diukur di langkah 13 ⚠️.
- NIK asli yang kode wilayahnya sudah lama (tidak ada di daftar 2025) jatuh ke `medium` bila provinsinya terdaftar dan formatnya sah. **Diterima sebagai batasan** (keputusan 12 Nov. 2026): yang dicari adalah apakah angka itu NIK yang bisa bocor, bukan asal wilayahnya. Daftar wilayah diperbarui bila ada keputusan baru.
- **Pemeriksaan tanggal tetap dipakai** (keputusan 12 Nov. 2026). Tanggal lahir adalah data yang rawan, dan tanggal sah bersama kecamatan terdaftar menjadi syarat `high`.
- Konteks hanya dicari di baris yang sama. Judul kolom CSV (`nik`) tidak terjangkau. Itu sebabnya `high` dan `medium` harus bisa dilaporkan tanpa konteks.

### 4.3 Metode penyamaran nilai (mask)

- **Metode:** masking parsial, panjang nilai tetap. Aturan rinci ada di KF-20.
- **Alat:** fungsi `mask()` buatan sendiri di `report.py`, memakai operasi string Python. **Tanpa library tambahan.** Presidio Anonymizer tidak dipakai karena PRISM hanya melaporkan dan tidak mengubah teks sumber.
- **Alur:** regex menemukan kandidat, lalu `assess` menilai tingkat memakai nilai utuh di memori, lalu `mask()` dipanggil sebelum nilai masuk ke teks atau JSON. Nilai utuh tidak ditulis ke mana pun.
- **Temuan `low` yang tidak dilaporkan** tidak dicetak sama sekali, hanya jumlahnya (`suppressed_low`).
- **Tujuan:** laporan PRISM tidak menjadi sumber kebocoran baru bila log atau artifact terunggah (T9 dan NFR-04).
- **Aturan email** (keputusan 16 Nov. 2026): yang disamarkan bagian sebelum `@`. Aturan "4 karakter terakhir" tidak dipakai untuk email karena hasilnya `.com`, yang tidak berguna. Domain tetap tampil agar temuan mudah dikenali. Batasnya: domain milik pribadi (misalnya nama orang) tetap terbaca, dan panjang local-part terlihat dari jumlah `*`. Keduanya diterima untuk MVP.
- **Batas yang diterima:**
  - 4 digit terakhir NIK adalah nomor urut SIAK. Hanya sebagian kecil informasi yang terbuka, tetapi bukan nol.
  - Masking tidak bisa dipakai untuk mengenali temuan yang sama pada pindai berikutnya. Fingerprint HMAC berkunci (bukan SHA-256 polos, karena ruang nilai NIK dan HP kecil sehingga bisa ditebak) **ditunda**, tidak ada di MVP.
- ⚠️ Metode ini belum punya rujukan di `referensi.md`. Carilah dan verifikasi sebelum dikutip di slide.

### 4.4 Perbedaan dengan implementasi.md

[implementasi.md](implementasi.md) tidak diubah. Perbedaannya:
- Dokumen itu memakai skor angka (0,35 dan 0,4 dari default Presidio). MVP memakai tingkat karena angka itu tidak punya dasar kalibrasi.
- Satu paragraf di implementasi.md bagian 6 bertentangan dengan tabel langkah 4-nya (NIK valid tanpa konteks berskor 0,3 dan tidak dilaporkan, padahal `True` jadi 1,0).
- Keduanya perlu disesuaikan nanti.

---

## 5. Risiko dan hal yang belum selesai

### 5.1 Risiko dan penanganan

| Risiko | Penanganan |
|---|---|
| Laporan PRISM sendiri memuat PII utuh (di log atau artifact) | KF-20: nilai selalu di-mask, tidak ada opsi menampilkan utuh |
| Pindai gagal terbaca sebagai bersih | KF-21: exit code 2 terpisah dari 0 |
| Action pihak ketiga (`setup-python`, `upload-artifact`) | Dicatat di alur 17 (E3, tidak digambar) di Lampiran A. Pin versi ⚠️ |
| Repo berisi data uji PII sintetis yang ikut terpindai | KF-24: folder uji dikecualikan di CI |
| Data wilayah (`src/prism/data/kode-wilayah/*.csv`) hilang di produksi: folder `src/prism/` disalin tanpa folder `data/`, atau berkas terhapus. Tanpa data, `provinsi_valid` dan `kecamatan_valid` selalu salah, semua NIK turun ke `low`, tidak dilaporkan pada ambang `medium`, dan job **hijau padahal PRISM buta** | Data ditaruh **di dalam paket** (langkah 6), jadi menyalin `src/prism/` membawa datanya. Berkas tidak ada, atau tidak bisa dibaca → PRISM keluar dengan **kode 2** dan pesan jelas sebelum memindai (`pastikan_termuat`). Tes: `test_data_wilayah_hilang_exit_2_bukan_1`, `test_data_bawaan_berada_di_dalam_paket_prism` |
| Data wilayah **rusak**: kosong, tanpa kolom `kode`, atau berisi kode yang bukan digit dengan panjang benar | Ditolak dengan `ValueError`, exit 2. Himpunan kosong dilarang karena akan diam-diam menurunkan semua NIK. Tes: `test_muat_kode_menolak_*` |
| Data wilayah rusak **tapi masih tampak sah**: terpotong (baris berkurang), berkas lama terbawa, atau isinya diubah | **Belum terdeteksi.** PRISM hanya memeriksa bentuk tiap kode, bukan kelengkapannya. Hasilnya NIK sah turun dari `high` ke `medium`, bukan hilang. Lihat 5.2 |
| Berkas non-UTF-8 atau sangat besar membuat temuan terlewat | Dihitung sebagai dilewati dan dilaporkan di ringkasan (KF-04, KF-05) |
| CI hanya mendeteksi. PII sudah ter-push saat job berjalan, dan tetap ada di riwayat git | Di luar cakupan. Memperbaiki lewat commit baru tidak menghapus riwayat |
| Data uji dibuat dengan aturan yang sama dengan yang diuji, sehingga precision bisa terlihat terlalu bagus ⚠️ (ditambahkan saat dokumen ini dirapikan) | Dicatat sebagai keterbatasan. Rancangan evaluasi yang tidak sirkular disusun di [cek-dan-belajar.md](cek-dan-belajar.md) |

### 5.2 Hal yang belum diputuskan atau diuji

- **Tingkat bukti HP dan email** (KF-12, KF-13) disetujui 24 Nov. 2026 sebagai hipotesis. Daftar domain email dan tingkat bentuk HP tanpa awalan diuji di U5. Diputuskan 26 Nov. 2026 (langkah 8): kata konteks `email` **tidak** menaikkan email di luar daftar, dan `81234567890` polos tetap pilihan (a) (`low`), dengan perluasan: kata konteks berbahasa Inggris dan judul kolom CSV sebagai konteks.
- **Format PII belum diverifikasi semua dari sumber resmi.** Langkah 6 dan 7 bergantung pada langkah 1.
- **NIK yang ditulis dengan pemisah atau lewat ekspor CSV/Excel.** **Diputuskan 24 Nov. 2026:** tidak didukung. Regex tetap `\d{16}`, dan tes dengan pemisah memastikan 0 temuan. Angka yang terpotong spreadsheet juga tidak terdeteksi. Ditulis sebagai batasan. PP 40/2019 Pasal 31 ayat (2) hanya menyebut 16 digit "diletakkan secara mendatar" (dicek ke PDF, 24 Nov. 2026). Itu aturan tata letak dan **tidak menyebut pemisah**, jadi "tanpa pemisah" adalah pilihan penyusun, bukan ketentuan hukum. Jangan ditulis di jurnal sebagai dasar hukum.
- **Tingkat tidak punya kalibrasi.** Tingkat mengurutkan bukti, bukan probabilitas. Ambang bawaan `medium` dan aturan "konteks naik satu tingkat" adalah hipotesis yang diuji di langkah 13.
- **Konteks hanya per baris, kecuali judul kolom CSV.** Judul bagian dokumen, judul kolom di baris atas selain `.csv` dan `.tsv`, atau label di baris sebelumnya tidak terbaca. Judul CSV hanya dari baris pertama, dan sel berkutip berisi baris baru tidak didukung. Efeknya diukur di langkah 13, termasuk HP tanpa angka nol di CSV.
- **NIK asli dengan format salah** jatuh ke `low`. Seberapa sering terjadi belum diukur. **Diukur 3 Des. 2026 (IndoPII-Bench, PRISM v1.0.0):** 36 dari 167 NIK dan KK (21,6 %) tidak terdeteksi sama sekali, bahkan pada `low`. Penyebabnya: 34 berasal dari genre `id_card_ocr` (hasil OCR KTP dan KK) yang angkanya tertukar huruf mirip (`O` untuk `0`, `l` untuk `1`), sehingga bukan lagi 16 digit berurutan, dan 1 ditulis berspasi. **Batasan baru** yang sebelumnya tidak tercatat: PRISM tidak tahan salah baca OCR. Saran untuk versi berikutnya: normalisasi `O` menjadi `0` dan `l`/`I` menjadi `1` sebelum regex NIK, diuji dengan data baru.
- **Kode wilayah NIK asli bisa tidak ada di daftar 2025.** Diterima sebagai batasan, tidak diukur.
- **NIK, NPWP orang pribadi, dan nomor KK berbentuk sama.** Semuanya dilaporkan sebagai `nik`. Diterima karena yang penting terdeteksi sebagai PII.
- **Email di luar daftar domain pribadi** (termasuk `example.com` dan alamat SSH) diberi tingkat `low`, jadi tidak dilaporkan pada ambang bawaan. Data uji email positif memakai domain di dalam daftar agar label konsisten. **Diukur 3 Des. 2026 (IndoPII-Bench, PRISM v1.0.0):** 25 dari 90 email pribadi (27,8 %) terlewat pada `medium`, dan semuanya memakai domain kantor, rumah sakit, kampus, atau pemerintah (`.co.id`, `.id`, `.ac.id`, `.go.id`). Pada `low`, recall email 1,000, artinya terdeteksi tetapi sengaja tidak dilaporkan. Batasan yang diterima di KF-13 kini punya angka, dan menjadi penyebab K3 gagal. Saran: email di luar daftar dilaporkan bila ada kata konteks, atau daftar domain dapat diatur pengguna.
- **`--json` tanpa `--output`** (dan sebaliknya): diputuskan 26 Nov. 2026, ditolak dengan exit code 2. Alasan: stdout sudah dipakai log teks, jadi JSON ke stdout akan bercampur, dan membuat berkas diam-diam di CI mengejutkan.
- **Kandidat `medium` yang dibuang pada `--min-level high`** tidak terhitung di ringkasan (hanya `low` yang terhitung). Diputuskan 26 Nov. 2026 tetap seperti rumusan KF-15, dengan tes.
- **Urutan temuan di log**: diputuskan 26 Nov. 2026 berkas, baris, kolom, dengan tes keterulangan.
- **Keutuhan data wilayah di produksi.** Pemeriksaan sekarang hanya menangkap berkas hilang, kosong, atau berbentuk salah. Berkas yang terpotong atau lama tetap lolos. Pilihan penguat (belum dipilih): (a) simpan jumlah minimum kode di kode (provinsi ≥ 38, kecamatan ≥ 7.000), (b) simpan SHA-256 tiap CSV dan tolak bila berbeda (aman, tapi tiap pembaruan data harus mengubah dua tempat), (c) tidak menambah apa pun dan dicatat sebagai batasan. Usulan: (b) bila ada waktu, jika tidak (c). Dengan (c), akibat terburuknya `high` turun jadi `medium` (masih dilaporkan), bukan hilang.
- **PRISM belum bisa dipasang sebagai paket** (`pip install`). Tidak ada `pyproject.toml` dan pengaturan *package data*, jadi yang tersedia hanya menjalankan dari checkout atau menyalin seluruh `src/prism/`. Di luar lingkup MVP, ditulis di jurnal sebagai batasan.
- **Batas 1 MB** untuk berkas belum diuji.
- **Versi GitHub Actions** perlu dicek ke dokumentasi resmi sebelum dipin.
- **Rujukan untuk metode mask** belum ada di referensi.md.
- **Merge PR terblokir** hanya bila *required status checks* aktif. **Dicek dan diuji 3 Des. 2026:** dokumentasi GitHub (halaman "About protected branches" dan "Managing a branch protection rule") menyatakan aturan perlindungan cabang secara bawaan tidak berlaku untuk admin, kecuali **Do not allow bypassing the above settings** dicentang. Uji nyata di `prism-test` berhasil (lihat status Langkah 13). Ketersediaan fitur untuk repo privat di paket gratis tidak tertulis di halaman yang dibaca.
- **Bidang tahap pertama belum dipilih**. **Kriteria "hasil kurang"** sudah ditulis dan disetujui pada 3 Des. 2026 (lihat status Langkah 13). Perluasan ke banyak bidang tidak lagi menjadi akibatnya.
- **Definisi metrik** (precision, recall, F1, FPR) dan **dasar pemisahan kalibrasi dan uji** belum bersumber. Isi daftar wilayah python-stdnum belum dibandingkan dengan Kepmendagri 2430/2025, sehingga selisih bisa berasal dari beda tahun daftar.
- **Perubahan cakupan email (dibatasi per domain) belum disampaikan ke dosen**, padahal rencana yang disetujui 18 Nov. memuat email tanpa pembatasan.
- **Aturan "tes ditulis bersamaan dengan langkah" berstatus Usulan.** Bila ditolak, kembalikan tes ke langkah 11 dan ubah catatan di Lampiran B.

### 5.3 Setelah MVP

- T3: pindai berkas log keluaran tes (`--mode log`).
- Tahap 2: data umum butir a sampai e (nama lengkap, jenis kelamin, kewarganegaraan, agama, status perkawinan) lewat kunci-nilai, kamus nilai, dan pembaca CSV. Hati-hati dengan kunci umum seperti `name`, yang muncul di banyak konfigurasi dan bukan nama orang.
- Pengecualian per temuan dan berkas konfigurasi (FR-07, FR-08).
- Fingerprint HMAC untuk mengenali temuan berulang (ditunda: hash polos tidak aman karena ruang nilai NIK dan HP kecil, perlu HMAC berkunci).
- Paket atau GitHub Action yang bisa dipakai ulang.
- Uji kesesuaian U1 sampai U6 dengan Presidio dan Betterleaks. Presidio (U1) boleh dikerjakan di langkah 13 bila waktu ada, dan paling dulu dipotong bila mepet ([skema-evaluasi.md](skema-evaluasi.md)).
- Sinkronisasi dokumen lain dengan cakupan PII saja.

---

## 6. Pemetaan ke kebutuhan di riset utama

| Kebutuhan riset utama | Dipenuhi oleh | Catatan |
|---|---|---|
| FR-01 Memeriksa berkas | KF-01 sampai KF-06, KF-28 | KF-28 (nama berkas) perluasan 26 Nov. 2026 |
| FR-02 Memeriksa keluaran pipeline | Tidak di MVP | Dikerjakan di T3 setelah MVP |
| FR-03 Mengenali jenis temuan | KF-07 sampai KF-13 | |
| FR-04 Menampilkan lokasi | KF-17 | |
| FR-05 Ringkasan hasil | KF-18, KF-19 | |
| FR-06 Status untuk pipeline | KF-21, KF-22, KF-23 | |
| FR-07 Konfigurasi cakupan dan respons | Sebagian: `--exclude`, `--min-level`, KF-24 | Tafsiran penulis. Berkas konfigurasi ditunda |
| FR-08 Pengecualian temuan | Tidak di MVP | Ditunda. `--exclude` bukan pengecualian per temuan |
| NFR-01 Integrasi | KN-01, KF-22 | |
| NFR-02 Kinerja | KN-02, KF-26 | |
| NFR-03 Efektivitas deteksi | KN-03, KF-25, KF-26 | |
| NFR-04 Keamanan | KN-04, KF-20, KF-29 | |
| NFR-05 Kemudahan dipahami | KN-05, KF-17 | |
| NFR-06 Kemudahan perawatan | KN-07 | |
| NFR-07 Keandalan | KN-06, KF-21 | |

---

## Lampiran A. DFD sebelum dan sesudah ada PRISM

DFD ini penyederhanaan dari DFD riset utama (bagian 5.2). Hanya elemen yang berkaitan dengan T5 yang digambar. Batas kepercayaan sama: **A** mesin lokal, **B** platform GitHub, **C** runner. Garis putus-putus berarti opsional atau kondisional.

**Cara membaca diagram:**
- Alur bergerak dari **kiri ke kanan**: developer, mesin lokal, GitHub (sebelum job), runner, GitHub (hasil job), lalu pembaca hasil.
- Batas B digambar **dua kali** dan E1 serta E2 digambar lebih dari sekali, supaya alur tidak berputar balik. Itu batas dan entitas yang sama.
- Bagian "E1 (membaca hasil, lalu memperbaiki)" di kanan kembali ke alur 1 di kiri. Panah baliknya tidak digambar.

### A.1 Sebelum ada PRISM

```mermaid
flowchart LR
    E1["E1 Developer<br/>(menulis dan push)"]

    subgraph bA["Batas A: mesin lokal developer"]
        P1(("P1 Commit dan push"))
    end

    subgraph bB1["Batas B: platform GitHub (sebelum job)"]
        D1[("D1 Remote repository")]
        P2(("P2 Pemicu workflow"))
    end

    subgraph bC["Batas C: runner"]
        P3(("P3 Checkout kode"))
        P4(("P4 Eksekusi step: build atau tes"))
        P5(("P5 Selesaikan job"))
    end

    subgraph bB2["Batas B: platform GitHub (hasil job)"]
        D3[("D3 Log workflow dan status")]
    end

    E1b["E1 Developer<br/>(membaca hasil)"]
    E2a["E2 Pembaca repo"]
    E2b["E2 Pembaca log"]

    E1 -->|"1 kode dan konfigurasi"| P1
    P1 -->|"2 push commit dan berkas (T5)"| D1
    D1 -->|"3 event push atau PR"| P2
    P2 -->|"4 buat run, tugaskan job"| P3
    D1 -->|"5 ambil kode"| P3
    P3 -->|"6 kode di workspace"| P4
    P4 -->|"7 output dan error"| D3
    P4 -->|"8 hasil step"| P5
    P5 -->|"9 status job"| D3
    D3 -->|"10 lihat log dan status"| E1b
    D3 -->|"11 lihat log"| E2b
    D1 -.->|"12 lihat isi dan riwayat repo (dampak T5)"| E2a

    linkStyle 1 stroke:#d32f2f,stroke-width:4px;
```

| No | Alur | Data | Catatan untuk T5 |
|---|---|---|---|
| 1 | E1 ke P1 | Kode dan konfigurasi | Titik awal T5: PII masuk ke berkas |
| 2 | P1 ke D1 | Commit, isi berkas, metadata | **T5.** PII ter-push dan tersimpan di riwayat |
| 3 | D1 ke P2 | Event push atau PR | - |
| 4 | P2 ke P3 | Perintah membuat run | - |
| 5 | D1 ke P3 | Kode repositori | - |
| 6 | P3 ke P4 | Kode di workspace | - |
| 7 | P4 ke D3 | Output dan error step | Jalur T3 (di luar MVP) |
| 8 | P4 ke P5 | Hasil step | - |
| 9 | P5 ke D3 | Status job | Job hijau walau berkas berisi PII |
| 10 | D3 ke E1 (membaca hasil) | Log dan status | Developer tidak diberi tahu soal PII |
| 11 | D3 ke E2 (pembaca log) | Log | - |
| 12 | D1 ke E2 (pembaca repo) | Isi dan riwayat repo | Dampak T5: pembaca repo melihat PII |

**Kondisi sebelum PRISM:** PII di berkas ter-push, job tetap hijau, dan tidak ada yang memberi tahu developer.

### A.2 Sesudah ada PRISM

Elemen baru: **P6** (PRISM pindai repo) dan **D5** (artifact laporan JSON). Elemen sama dengan sebelumnya tidak diubah.

```mermaid
flowchart LR
    E1["E1 Developer<br/>(menulis dan push)"]

    subgraph bA["Batas A: mesin lokal developer"]
        P1(("P1 Commit dan push"))
    end

    subgraph bB1["Batas B: platform GitHub (sebelum job)"]
        D1[("D1 Remote repository<br/>termasuk kode PRISM dan YAML")]
        P2(("P2 Pemicu workflow"))
    end

    subgraph bC["Batas C: runner"]
        P3(("P3 Checkout kode"))
        P6(("P6 PRISM: pindai repo"))
        P4(("P4 Build atau tes<br/>(T3, ditunda)"))
        P5(("P5 Selesaikan job"))
    end

    subgraph bB2["Batas B: platform GitHub (hasil job)"]
        D3[("D3 Log workflow dan status")]
        D5[("D5 Artifact laporan JSON<br/>(opsional)")]
    end

    E1b["E1 Developer<br/>(membaca hasil, lalu memperbaiki)"]
    E2a["E2 Pembaca repo"]
    E2b["E2 Pembaca log dan artifact"]

    E1 -->|"1 kode dan konfigurasi"| P1
    P1 -->|"2 push commit dan berkas (T5)"| D1
    D1 -->|"3 event push atau PR"| P2
    P2 -->|"4 buat run, tugaskan job"| P3
    D1 -->|"5 ambil kode dan PRISM"| P3
    P3 -->|"6 berkas teks di workspace"| P6
    P6 -->|"9 exit code 0, 1, 2"| P5
    P6 -->|"7 ringkasan temuan, nilai di-mask"| D3
    P6 -.->|"8 laporan JSON, nilai di-mask"| D5
    P5 -->|"10 status job"| D3
    D3 -->|"11 lihat hasil dan lokasi temuan"| E1b
    D5 -.->|"12 unduh laporan"| E1b
    D3 -->|"13 lihat log"| E2b
    D1 -.->|"14 lihat isi dan riwayat repo (dampak T5)"| E2a
    P3 -.->|"15 (T3 nanti)"| P4
    P4 -.->|"16 (T3 nanti)"| D3

    linkStyle 1 stroke:#d32f2f,stroke-width:4px;
    linkStyle 5,6,7,8,11 stroke:#2e7d32,stroke-width:3px;
```

Garis merah tebal = alur T5. Garis hijau = alur baru karena PRISM.

| No | Alur | Data | Status |
|---|---|---|---|
| 1 sampai 4 | Sama seperti sebelumnya | - | Tidak berubah |
| 5 | D1 ke P3 | Kode repositori **dan kode PRISM** | Berubah: PRISM ikut diambil dari repo |
| 6 | P3 ke P6 | Berkas teks di workspace | **Baru** |
| 7 | P6 ke D3 | Ringkasan temuan: jenis, lokasi, nilai di-mask, tingkat keyakinan | **Baru** |
| 8 | P6 ke D5 | Laporan JSON (di-mask) | **Baru**, opsional |
| 9 | P6 ke P5 | Exit code 0, 1, atau 2 | **Baru.** Menentukan status job |
| 10 | P5 ke D3 | Status job | Berubah: merah bila ada temuan atau error |
| 11 | D3 ke E1 | Hasil dan lokasi temuan | Berubah: developer diberi tahu |
| 12 | D5 ke E1 | Laporan JSON | **Baru**, opsional |
| 13, 14 | D3 ke E2 (pembaca log), D1 ke E2 (pembaca repo) | Log, isi repo | Tidak berubah |
| 15, 16 | P3 ke P4 ke D3 | Build/tes dan log | Ditunda untuk T3 |
| 17 | E3 ke P3 | Kode Action pihak ketiga | **Tidak digambar** supaya diagram tetap terbaca. Sama dengan DFD riset utama (alur 5a). Menambah Action baru (`setup-python`, `upload-artifact`) |

### A.3 Perubahan dan efeknya pada T5

| Hal | Sebelum | Sesudah |
|---|---|---|
| PII di berkas yang ter-push | Tidak diperiksa | Diperiksa di CI setiap push dan PR |
| Status job | Hijau | Merah bila ada temuan (exit 1) atau error pindai (exit 2) |
| Developer tahu ada PII | Tidak | Ya: lokasi (berkas, baris) ada di log job |
| Bukti terstruktur | Tidak ada | Laporan JSON sebagai artifact |
| Push | Berhasil | **Tetap berhasil** |
| PII di riwayat git | Ada | **Tetap ada** |
| Pembaca repo bisa melihat PII | Ya | **Ya, sampai diperbaiki** |
| Merge PR | Bebas | Terblokir hanya bila *required status checks* aktif ⚠️ |

---

## Lampiran B. Rencana implementasi

### B.1 Struktur file target

```
PRISM/
├── .github/workflows/privacy-scan.yml
├── src/prism/
│   ├── __init__.py
│   ├── __main__.py        # titik masuk: python -m prism
│   ├── cli.py             # argumen dan exit code
│   ├── scanner.py         # telusuri folder, prefilter, baca berkas
│   ├── rules.py           # isi rule NIK, HP, email: regex, fungsi assess, kata konteks
│   ├── engine.py          # menjalankan rule: regex, memanggil assess, konteks, ambang, dedup
│   ├── wilayah.py         # memuat kode provinsi dan kecamatan dari CSV (langkah 6)
│   ├── domain_email.py    # memuat daftar domain email pribadi dari berkas data (langkah 7)
│   ├── csv_judul.py       # judul kolom CSV sebagai konteks (langkah 8)
│   └── report.py          # mask, teks, JSON
├── tests/                 # test_rules.py, test_engine.py, test_report.py, test_cli.py
├── data/synthetic/        # data uji sintetis
├── data/labels/           # ground_truth.csv
├── evaluation/scripts/    # make_dataset.py, evaluate.py
├── evaluation/results/    # hasil evaluasi
└── docs/research/format-pii-indonesia.md
```

### B.2 Langkah implementasi

Kerjakan **berurutan**. Tiap langkah punya hasil yang harus ada sebelum lanjut. Jangan menambah fitur di luar daftar.

**Aturan tes (⚠️ Usulan, 24 Nov. 2026):** tes untuk langkah 3 sampai 9 ditulis **bersamaan** dengan langkahnya, bukan menunggu langkah 11. Satu langkah selesai bila tesnya hijau dan seluruh `pytest` lama tetap hijau. Tes memakai contoh tulisan tangan di berkas tes, **bukan** bagian `uji` di `data/synthetic/`. Rincian tes tiap langkah ada di [rencana-progres-implementasi.md](rencana-progres-implementasi.md).

#### Fase A. Persiapan

**Langkah 1. Verifikasi format PII dari sumber resmi** (±75 menit)

**Status: selesai 24 Nov. 2026.** Format NIK (PP 40/2019 Pasal 31–32), HP (Permenkominfo 14/2018), dan wilayah (Kepmendagri 2430/2025) sudah bersumber. Sisa yang tidak menghalangi: batas panjang HP tetap hipotesis (regulasi tidak menetapkan), dan keputusan wilayah baru setelah 2025 belum dicek.

Memenuhi: KF-07, KF-08, KF-09 (dasar format).
- Kerjakan:
  - Cari format NIK: struktur 16 digit, kode wilayah, tanggal lahir (+40 untuk perempuan), daftar kode provinsi.
  - Format NPWP: untuk orang pribadi sama dengan NIK (PMK 112/2022). NPWP 15 digit diparkir.
  - Cari format nomor HP Indonesia: awalan `+62` dan `08`, panjang total.
  - Format email: pola umum.
  - Pakai sumber resmi (Dukcapil, Dirjen Pajak; untuk HP cari sumber regulator telekomunikasi ⚠️), bukan blog.
- Hasil: `docs/research/format-pii-indonesia.md` berisi tabel jenis, format, aturan validasi, contoh sintetis valid dan tidak valid, dan daftar kode provinsi lengkap dengan sumbernya.
- Cek berhasil: setiap angka dan aturan punya sumber.

**Langkah 2. Pahami pipeline: workflow merah dan hijau** (±45 menit)

**Status: selesai 24 Nov. 2026.** Job merah (`exit 1`) dan hijau (`exit 0`) sudah terlihat di GitHub Actions, tangkapan layar diambil penyusun. Workflow sementara ada di cabang `langkah-2-workflow`, akan diganti di langkah 12.

Memenuhi: KF-22, KF-23.
- Kerjakan:
  1. Buat `.github/workflows/privacy-scan.yml` dengan `on: [push, pull_request]`, step `actions/checkout`, dan satu step `run: exit 1`.
  2. Push. Lihat job merah.
  3. Ganti menjadi `exit 0`. Push. Lihat job hijau.
  4. Amati bahwa commit tetap masuk walau job merah.
- Hasil: tangkapan layar job merah dan hijau.
- Cek berhasil: kamu bisa menjawab "apa yang membuat job merah?" (exit code selain 0).
- Catatan: bila branch punya PR terbuka, tiap push memicu dua job (satu dari `push`, satu dari `pull_request`). Itu normal ⚠️.

#### Fase B. CLI inti

**Langkah 3. Kerangka CLI** (±60 menit)

**Status: selesai 24 Nov. 2026.** `src/prism/{__init__,__main__,cli}.py` dan `tests/test_cli.py` (9 tes hijau, Python 3.13 lewat `.venv`). Perilaku sementara: `scan <folder>` keluar dengan kode 2 sampai langkah 4.

Memenuhi: KF-01, KF-02.
- Kerjakan:
  - Buat `src/prism/__main__.py` dan `cli.py` dengan `argparse`: `prism scan <path>`.
  - Jika path tidak ada, cetak pesan ke stderr dan keluar dengan kode 2.
  - Jika path ada, baca satu berkas dan cetak jumlah barisnya. Keluar dengan kode 0.
- Cek berhasil:
  - `PYTHONPATH=src python -m prism scan sample.txt; echo $?` menampilkan 0.
  - Path salah menampilkan 2.

**Langkah 4. Telusuri folder dan prefilter** (±75 menit)

**Status: selesai 25 Nov. 2026.** `src/prism/scanner.py`, `cli.py` diperbarui, `tests/test_scanner.py` baru (44 tes hijau seluruhnya, Python 3.13 lewat `.venv`). Keputusan yang ditetapkan di langkah ini: berkas tepat 1.000.000 byte masih dipindai, lebih dari itu dilewati (batas inklusif). Symlink (berkas atau folder) tidak diikuti dan dihitung dilewati. `--exclude` dicocokkan sebagai path (relatif ke folder kerja atau ke folder yang dipindai), bukan sebagai nama folder di mana saja. Urutan: `os.walk` top-down dengan berkas dan subfolder diurutkan abjad. Ringkasan mencetak lima angka: berkas diperiksa, dilewati, error, baris dibaca, dan baris lolos prefilter (tambahan: "baris diperiksa" di spesifikasi dipecah dua supaya prefilter bisa dibuktikan). Exit code 2 bila ada berkas error (KF-05).

Memenuhi: KF-03, KF-04, KF-05, KF-06.
- Kerjakan di `scanner.py`:
  - Telusuri folder dengan `os.walk`.
  - Lewati `.git`, folder `--exclude`, berkas biner (ekstensi umum atau ada byte nol di 1 KB pertama), dan berkas di atas 1 MB.
  - Baca teks UTF-8 dengan `errors="replace"`.
  - Per baris: lanjut hanya bila jumlah karakter digit ≥ 8 (walau dipisah spasi, titik, atau strip, seperti `0812-3456-7890`) atau ada tanda `@`.
  - Berkas yang gagal dibaca dihitung sebagai error.
  - Cetak ringkasan: jumlah berkas diperiksa, dilewati, error, dan baris diperiksa.
- Cek berhasil:
  - pada folder uji kecil, angka ringkasan sesuai hitungan manual
  - tes: baris `0812-3456-7890`, `+62 812 3456 7890`, dan `01.234.567.8-901.000` lolos prefilter

**Langkah 5. Rule pertama: NIK dengan regex saja** (±45 menit)

**Status: selesai 25 Nov. 2026.** `rules.py`, `engine.py`, `report.py` (baru), `cli.py` diperbarui, tes: `test_rules.py`, `test_engine.py`, `test_report.py`, tambahan di `test_cli.py` (76 tes hijau seluruhnya). Keputusan yang ditetapkan: kolom dihitung mulai 1 (seperti editor). Huruf di depan atau belakang 16 digit tidak menghalangi (`abc3171011503900001` tetap kandidat), batas hanya menolak digit. NIK dengan spasi, titik, atau strip tidak terdeteksi, didokumentasikan lewat tes. `assess_nik` sementara mengembalikan `low` untuk semua, penilaian KF-11 dikerjakan di langkah 6. Exit code sudah lengkap: 2 (error baca, didahulukan), 1 (ada temuan), 0. Keluaran sementara: baris temuan `berkas:baris:kolom  rule  tingkat  nilai-mask`, lalu ringkasan dan `Temuan: N`. Format akhir (3.2.2) dikerjakan di langkah 9. `Temuan.nilai` memakai `repr=False` supaya nilai utuh tidak bocor lewat `repr`.

Memenuhi: KF-07, awal KF-20 dan KF-21.
- Kerjakan di `rules.py` dan `engine.py`:
  - Buat dataclass `Rule(id, regex, assess, context)`, dengan `assess(nilai)` mengembalikan `high`, `medium`, atau `low`.
  - Buat rule NIK: `(?<!\d)\d{16}(?!\d)`. Sementara `assess` mengembalikan `low` untuk semua.
  - Mesin mencari kandidat: (rule, nilai, baris, kolom, tingkat).
  - CLI mencetak lokasi (`berkas:baris:kolom`) dan keluar dengan kode 1 bila ada kandidat.
- Cek berhasil: berkas berisi satu angka 16 digit menghasilkan exit 1. Berkas bersih menghasilkan exit 0.
- Cetak nilai lewat fungsi `mask()` sederhana sejak langkah ini (NIK dan HP: 4 karakter terakhir, sisanya `*`. Aturan email menyusul di langkah 9. Hanya operasi string Python tanpa library tambahan). Nilai utuh tidak pernah dicetak, termasuk saat belajar. Gunakan **data sintetis saja**.
- Tingkat belum berpengaruh di langkah ini karena ambang baru ada di langkah 8. Semua kandidat 16 digit dilaporkan dulu.

**Langkah 6. Penilaian bukti NIK** (±75 menit)

**Status: selesai 25 Nov. 2026.** `assess_nik` (KF-11) dan tiga pemeriksa (`tanggal_valid`, `provinsi_valid`, `kecamatan_valid`) ada di `rules.py`. `wilayah.py` baru memuat dua CSV sekali per proses (`lru_cache`). Tes: `tests/test_nik_assess.py` baru, tambahan di `test_cli.py`, `test_rules.py` (110 tes hijau seluruhnya). Yang ditetapkan di langkah ini: (1) data wilayah dimuat di awal pindai, dan bila hilang atau rusak PRISM keluar dengan kode 2 (crash Python berkode 1 akan terbaca sebagai "ada temuan"); (2) `POLA_NIK` memakai `re.ASCII`, karena `\d` tanpa itu juga mencocokkan digit Unicode seperti Arab-Indic; (3) CSV kosong atau tanpa kolom `kode` ditolak, supaya himpunan kosong tidak diam-diam menurunkan semua NIK; (4) hari 40 (di antara rentang laki-laki dan perempuan) ditolak. Tes memastikan setiap kode kecamatan berada di provinsi yang terdaftar. Data wilayah dipindahkan dari `data/reference/` ke `src/prism/data/kode-wilayah/` (satu paket dengan kode) dan loader menolak kode yang bukan digit berpanjang benar; risiko produksi di 5.1 dan 5.2. **Gerbang 1 tercapai:** `prism scan` pada berkas NIK sintetis mencetak lokasi, tingkat, nilai ter-mask, exit 1. Pengecekan tangan terhadap sumber resmi: `317101` = Gambir dan `31` = DKI Jakarta di CSV, kode itu berasal dari Kepmendagri 2430/2025 (lihat format-pii-indonesia.md bagian 3).

Memenuhi: KF-11.
- Kerjakan:
  - Muat `provinsi.csv` dan `kecamatan.csv` dari `src/prism/data/kode-wilayah/` (kolom `kode`, `nama`) menjadi himpunan kode.
  - Buat tiga pemeriksa kecil:
    - `tanggal_valid(nilai)`: digit 7–8 bernilai 01–31 (laki-laki) atau 41–71 (perempuan), digit 9–10 bulan 01–12, jumlah hari sesuai bulan (29 Februari diterima).
    - `provinsi_valid(nilai)`: 2 digit pertama ada di daftar provinsi.
    - `kecamatan_valid(nilai)`: 6 digit pertama ada di daftar kecamatan.
  - Buat `assess_nik(nilai)` sesuai KF-11 (bagian 3.1). Nomor urut tidak dicek.
  - Tulis tes satu per satu: `high` (Jakarta Pusat, Gambir, laki-laki dan perempuan), `medium` karena kecamatan tidak terdaftar, `low` karena bulan salah (walau kecamatan terdaftar), `low` karena provinsi tidak terdaftar, `low` karena 16 digit acak.
- Cek berhasil: `pytest` untuk tes ini lulus. Contoh nilai sintetis ada di bagian 2.4 `format-pii-indonesia.md`.
- Catatan: daftar kecamatan dimuat sekali per pindai, bukan per baris.

**Langkah 7. Tambah rule HP dan email** (±75 menit)

**Status: selesai 26 Nov. 2026.** `rules.py` (HP dan email), `domain_email.py` (baru), `data/domain-email-pribadi.txt` (baru, 13 domain), `cli.py` dan `report.py` diperbarui; tes: `test_hp.py`, `test_email.py` (baru) dan tambahan di `test_cli.py` (200 tes hijau seluruhnya). Keputusan yang ditetapkan: (1) batas panjang HP tetap 9–12 digit dari angka 8 (hipotesis ⚠️); (2) `81234567890` polos tetap pilihan (a): `low`, tidak dilaporkan tanpa konteks; (3) daftar domain ada di `src/prism/data/domain-email-pribadi.txt`, dimuat sekali dan dicek di awal pindai (hilang atau rusak: exit 2, sama seperti data wilayah); (4) `62` berpemisah (`62 812-3456-7890`) tidak ada di tabel KF-12, dinilai `high` seperti `0` berpemisah (perluasan penyusun ⚠️, alasan sama: pemisah jarang muncul kebetulan); (5) tanpa awalan, berpemisah, tetapi bukan pola 3-4-4 (`81-2345-6789`) dinilai `low`; (6) `mask()` email (bagian sebelum `@` jadi `*`) dikerjakan sekarang, bukan di langkah 9, karena email sudah dilaporkan. Batasan yang diterima: NIK berpemisah tidak terdeteksi sebagai NIK, tetapi kelompok di dalamnya yang berawalan `08` bisa cocok sebagai HP berpemisah (`3171-0815-0390-0001` memberi kandidat `0815-0390-0001`). Ditemukan saat memindai repo percobaan prism-test: 2 dari 10 berkas `data/nik/bentuk-lain/` menghasilkan satu kandidat `hp` palsu. Pada format 4-4-4-4 hanya kelompok ke-2 yang bisa cocok (kelompok sesudahnya kekurangan digit). Dampaknya dua: NIK-nya terlewat, dan potongannya berlabel `high` bila berawalan `0` berpemisah. Perbaikan yang dipertimbangkan dan **tidak dikerjakan**: lookbehind agar HP tidak boleh didahului "digit + pemisah". Biayanya, HP yang didahului angka dan spasi (`ext 12 081234567890`) ikut terlewat, padahal bagi alat privasi nomor yang terlewat lebih mahal daripada satu temuan palsu. Variasi yang hanya memblokir `-` dan `.` mengurangi biaya itu tetapi NIK berspasi masih lolos. Alasan dibiarkan: menurut pengalaman penyusun (⚠️ pengalaman, bukan data), formulir kertas maupun daring meminta NIK sebagai 16 digit urut tanpa pemisah, sedangkan pemisah lazim di nomor HP, jadi kasus ini jarang. Bila NIK berpemisah kelak didukung (keputusan 24 Nov. 2026 menyatakan tidak, bagian 5.2), masalah ini hilang lewat dedup KF-16 karena NIK terdeteksi lebih dulu. Batasan lain: batas kanan HP hanya menolak digit yang menempel (`0812-3456-7890-1234` memberi kandidat `0812-3456-7890`); local-part dan domain Unicode tidak didukung; subdomain (`mail.gmail.com`) tidak dianggap `gmail.com`.

Memenuhi: KF-08, KF-09, KF-12, KF-13.
- Kerjakan:
  - **HP:** `(?:\+62|62|0)?8[1-9]\d{7,10}` (awalan opsional agar bentuk tanpa `0` dikenali, keputusan 24 Nov. 2026; digit kedua `1`–`9` menurut Permenkominfo 14/2018, panjang 9–12 digit setelah awalan menurut metadata komunitas ⚠️; dasar di `format-pii-indonesia.md` bagian 6) dengan pemisah opsional (spasi, `-`, atau `.`) di antara kelompok digit dan batas bukan-digit di kiri dan kanan (`(?<!\d)` dan `(?!\d)`). Kata konteks: lihat KF-14.
  - **Email:** subset praktis RFC 5322 (lihat `format-pii-indonesia.md` bagian 7): local-part maksimum 64 karakter, domain maksimum 255, TLD minimal 2 huruf. Kata konteks: lihat KF-14.
  - **Tingkat bukti HP dan email:** ikuti KF-12 dan KF-13 (bagian 3.1). Keduanya disetujui sebagai hipotesis (24 Nov. 2026). Daftar domain email disimpan sebagai berkas data di `src/prism/data/`, bukan di dalam kode.
  - Sesuaikan semua regex dengan hasil langkah 1.
- Cek berhasil: satu berkas uji berisi tiap jenis terdeteksi dengan jenis dan tingkat yang benar.

**Langkah 8. Konteks, ambang, dan dedup** (±75 menit)

**Status: selesai 26 Nov. 2026.** `engine.py` (konteks, `terapkan_ambang`, `hapus_duplikat`), `csv_judul.py` (baru), `scanner.py` (callback header CSV), `cli.py` (`--min-level`, baris `Kandidat low tidak dilaporkan`), `rules.py` (kata konteks HP bahasa Inggris, `konteks_menaikkan_low`); tes di `test_engine.py`, `test_csv_judul.py` (baru), tambahan di `test_cli.py` dan `test_scanner.py` (269 tes hijau seluruhnya). Urutan proses terbukti lewat tes: bukti, lalu konteks, lalu ambang, lalu dedup (NIK `low` berkata `nik` tetap dilaporkan pada ambang bawaan). Keputusan: (1) kata konteks dicocokkan sebagai kata utuh, camelCase dan pemisah dipecah (`no_hp`, `phoneNumber` terbaca, `water` tidak memicu `wa`); (2) HP ditambah `phone`, `mobile`, `tel`, `msisdn`; (3) judul kolom CSV dan TSV dibaca sebagai konteks; (4) `email` di luar daftar domain tidak dinaikkan konteks; (5) `medium` yang dibuang pada `--min-level high` tidak dihitung; (6) `81234567890` polos tetap `low`, terlaporkan hanya dengan kata konteks atau judul kolom. Contoh dedup `kontak: 08123456789@gmail.com` di KF-16 dikoreksi: `kontak` menaikkan HP ke `high`, jadi HP menang, bukan email. **Catatan untuk ditinjau di langkah 13:** dedup antara HP dan email bisa memilih HP walau alamatnya sebenarnya email. Kasus: `kontak: 08123456789@gmail.com`. Rule HP mengenali `08123456789` (angka di depan `@`) dan rule email mengenali seluruh alamat, keduanya beririsan. Karena konteks dikerjakan sebelum dedup, `kontak` menaikkan HP dari `medium` ke `high`, sedangkan email tetap `medium` (`kontak` bukan kata konteks email). Tingkat didahulukan daripada panjang (KF-16), jadi HP menang dan bagian domain tidak terlaporkan. Hal yang sama terjadi pada `kontak: +6281234567890@gmail.com` (HP `high` sejak awal). Tanpa kata konteks HP (`08123456789@gmail.com`) email menang karena lebih panjang. Dampak: label temuan menyesatkan (`hp`, padahal alamat email), tetapi lokasi baris dan kolom tetap benar, nilainya di-mask, dan angka HP di dalamnya memang PII, jadi bukan temuan palsu. Perbaikan yang dipertimbangkan dan **tidak dikerjakan**: bila HP berada di dalam local-part email, email selalu menang. Ini mengubah KF-16 yang sudah disetujui. Alasan dibiarkan: belum ada data seberapa sering pola ini muncul, dan spesifikasi sendiri sudah menandainya ⚠️ "perlu dilihat apakah wajar saat pengujian". Yang perlu diukur di langkah 13: berapa temuan HP di data uji yang ternyata bagian dari alamat email. Bila sering, terapkan perbaikan itu dan tulis sebagai perubahan KF-16. Tes yang mengunci perilaku sekarang: `test_irisan_dengan_kata_kontak_hp_naik_ke_high_dan_menang` dan `test_irisan_hp_high_menang_atas_email_walau_lebih_pendek` di `tests/test_engine.py`. Batasan lain yang tercatat: judul kolom hanya dari baris pertama CSV/TSV dan sel berkutip berisi baris baru tidak didukung. Format keluaran `Kandidat low tidak dilaporkan: N` sementara, bentuk akhir di langkah 9. Mengubah KF-14 yang sudah disetujui (kata konteks Inggris, judul CSV) atas permintaan penyusun, perlu dicatat di jurnal sebagai perubahan spesifikasi.

Memenuhi: KF-14, KF-15, KF-16.
- Kerjakan di `engine.py`:
  - **Konteks:** cari kata petunjuk (huruf kecil) di baris yang sama, ±40 karakter dari kandidat. Bila ada, tingkat naik satu (`low` jadi `medium`, `medium` jadi `high`, `high` tetap).
  - **Ambang:** buang tingkat di bawah `--min-level` (default `medium`). Hitung yang dibuang karena `low` sebagai `suppressed_low`.
  - **Dedup:** bila dua temuan beririsan, pilih tingkat tertinggi, lalu yang terpanjang, lalu urutan rule.
- Tulis tes: NIK `low` dengan dan tanpa kata `nik` (tanpa kata: dibuang dan terhitung di `suppressed_low`, dengan kata: `medium` dan dilaporkan), `--min-level low` melaporkan semuanya, HP dan email dengan dan tanpa kata konteks, dan satu kasus dua rule yang mencocokkan rentang yang sama (dedup memilih tingkat tertinggi, lalu yang terpanjang).
- Cek berhasil: tes lulus.

**Langkah 9. Laporan dan exit code final** (±75 menit)

**Status: selesai 26 Nov. 2026.** `report.py` (baris temuan, ringkasan, `buat_json`, `tulis_json`, urutan), `cli.py` (`--json`, `--output`, keluaran sesuai 3.2.2), `scanner.py` (format pesan error); tes: `tests/test_laporan.py` (baru), tambahan di `test_report.py`, penyesuaian `test_cli.py` (296 tes hijau seluruhnya). **Gerbang 2 tercapai:** `prism scan .` pada folder campuran memberi log yang benar dan aman. Keputusan: (1) `--json` dan `--output` wajib bersama, salah satu saja ditolak (exit 2); (2) urutan temuan berkas, baris, kolom; (3) JSON tetap ditulis pada exit 0, 1, dan 2, termasuk error sebelum pindai (`errors` = 1); bila JSON gagal ditulis, PRISM keluar dengan 2 dan pesan jelas; (4) baris `ERROR <berkas>: <sebab>` dicetak ke stdout sebelum baris temuan, sedangkan error sebelum pindai (path salah, data referensi rusak, opsi salah) tetap ke stderr dan tanpa keluaran stdout; (5) ringkasan teks mengikuti 3.2.2 dan tidak lagi memuat jumlah baris. Angka itu pindah ke JSON (`lines`, `lines_prefiltered`), jadi keputusan langkah 4 (ringkasan lima angka) berlaku di JSON, bukan di log; (6) JSON ditambah `lines_prefiltered` dan `findings_by_rule` (KF-19: temuan per jenis) di luar contoh awal. Dibuktikan lewat tes: nilai utuh tidak muncul di stdout, stderr, JSON, dan pesan error baca; tiga exit code dan error yang didahulukan; keterulangan (dua kali jalan identik); kode tidak mengimpor modul jaringan (periksa lewat `ast`, bukan pencarian teks). **Perluasan T5 sesudah Gerbang 2 (26 Nov. 2026, KF-28 dan KF-29):** (1) nama berkas dan folder dipindai, lokasi `berkas:0:kolom`, diteruskan oleh `scanner.py` lewat callback `proses_nama` setelah prefilter yang sama; nama berkas yang isinya dilewati (biner, >1 MB) tetap dipindai, dan symlink folder juga walau tidak diikuti; (2) semua path dan pesan yang dicetak disamarkan (`engine.rentang_sensitif`, `report.samarkan_rentang`): baris temuan, `ERROR`, `Memindai:`, `Laporan JSON:`, stderr, dan `location.file` di JSON; (3) JSON `location` ditambah `target` (`name` atau `content`); (4) urutan temuan memakai path asli, baru disamarkan untuk tampilan, sehingga urutan stabil; (5) data referensi sekarang dimuat **sebelum** pengecekan path ada, karena penyamaran path memakai rule. Akibatnya, bila data hilang dan path salah, yang dilaporkan data hilang (tetap exit 2). **Batasan yang diterima:** (a) path yang disamarkan tidak bisa dibuka langsung dari log, developer mencocokkannya lewat bagian nama lain; (b) kandidat `low` di path tidak disamarkan pada ambang bawaan (sama seperti nilai `low` tidak dilaporkan), dan baru disamarkan dengan `--min-level low`; (c) email di nama berkas yang diikuti ekstensi (`budi@gmail.com.txt`) dibaca sebagai domain `gmail.com.txt`, bukan `gmail.com`, sehingga `low` dan tidak dilaporkan maupun disamarkan pada ambang bawaan. Perbaikan yang dipertimbangkan: cocokkan awalan domain (`gmail.com` + `.txt`), yang juga menangkap `yahoo.com.au`; mengubah KF-13 sehingga ditunda; (d) path yang berisi 8 digit atau lebih bisa dibaca sebagai HP berpemisah atau potongan lain (misalnya `lodash@4.17.21.tgz` dibaca sebagai email `low`), sehingga tersamarkan hanya pada `--min-level low`; (e) folder akar yang diberikan pengguna tidak dipindai namanya, tetapi tetap disamarkan di tampilan. Perlu data uji di langkah 10: nama berkas bernama NIK, folder bernama NIK, dan nama berkas berisi timestamp 16 digit sebagai pengecoh. Belum dikerjakan: rujukan untuk metode mask di `referensi.md` (butuh riset dengan sumber yang dibaca langsung, bukan dikarang).

Memenuhi: KF-17, KF-18, KF-19, KF-20, KF-21.
- Kerjakan di `report.py` dan `cli.py`:
  - **Mask:** rapikan `mask()` dari langkah 5 (NIK dan HP: 4 karakter terakhir, sisanya `*`), tambahkan aturan email (bagian sebelum `@` jadi `*`, domain tetap), lalu pakai di teks dan JSON.
  - **Teks:** `berkas:baris:kolom  rule  tingkat  nilai-mask`, lalu satu baris ringkasan.
  - **JSON** (`--json`, `--output`): `{schema_version, findings[], scan{}}` mirip contoh di implementasi.md bagian 7, dengan `level` menggantikan `score`.
  - **Exit code:** 2 bila ada error pindai, jika tidak 1 bila ada temuan, jika tidak 0.
  - Pastikan nilai utuh **tidak** muncul di laporan, pesan error, maupun log.
- Cek berhasil:
  - tes mask lulus: nilai 16 digit menjadi 12 bintang dan 4 digit akhir, nilai berpanjang 4 atau kurang menjadi bintang semua, `budi@example.com` menjadi `****@example.com`
  - tes JSON lulus
  - tes "nilai utuh tidak muncul di keluaran" lulus
  - tiga exit code terbukti lewat tes CLI

#### Fase C. Data uji dan tes

**Langkah 10. Data uji sintetis dan label** (±105 menit)

**Status: selesai 26 Nov. 2026.** `evaluation/scripts/make_dataset.py` (D1), `data/synthetic/layanan_publik/` (36 berkas: 8 csv, 7 yaml, 7 md, 7 kode, 7 log), `data/synthetic/tulis_tangan/` (D2: 5 berkas dan `labels_tulis_tangan.csv`), `data/labels/ground_truth.csv`, `data/labels/ringkasan.json`, `tests/test_dataset.py` (18 tes). **Jumlah:** 595 baris label, 438 positif dan 157 negatif (NIK 250, HP 216, email 129). Kalibrasi 12 berkas (188 label), uji 24 berkas D1 ditambah 5 berkas D2 (407 label). **Keputusan:** (1) bidang tema tahap pertama **layanan publik** (pilihan penyusun saya ⚠️, mudah diganti: tema hanya memengaruhi templat kalimat); (2) **Faker tidak dipakai**: bukan pustaka standar, tidak punya generator NIK, dan nama cukup dari daftar sendiri; (3) `kolom ground_truth.csv` sama dengan KF-25, tidak ada perubahan spesifikasi; (4) `level_diharapkan` adalah tingkat **bukti** (hasil `assess_nik`), bukan tingkat akhir setelah konteks; (5) email domain perusahaan berlabel **negatif** (`email_perusahaan`) sesuai KF-13; (6) NIK berpemisah di D2 berlabel **positif** (`nik_berpemisah`) padahal PRISM diharapkan melewatkannya, jadi menjadi false negative yang diketahui dan bisa dipisahkan lewat `asal_sampel`; (7) NIK sintetis selalu bernomor urut `0000`, HP berawalan pelanggan `555`, email memuat `uji` (dijaga tes, asumsi nomor urut asli mulai 0001 ⚠️); (8) `.gitignore` diberi pengecualian `!data/synthetic/**/*.log` karena `*.log` mengabaikan berkas log data uji. **Yang tidak dilakukan, sengaja:** PRISM **tidak dijalankan** pada data `uji` dan tidak pada D2 (aturan beku). Tes pemeriksa hanya membaca berkas dan memanggil `assess_nik`. **Batasan jujur:** (a) D1 sirkular (NIK dibuat dengan aturan KF-11), jadi bukan bukti akurasi aturan; (b) **D2 ditulis oleh pihak yang sama yang menulis aturan PRISM**, jadi independensinya terbatas. Kasus D2 sebaiknya ditinjau dan ditambah dengan kasus yang ditulis penyusun sendiri sebelum angka akhir dilaporkan; (c) nomor urut `0000` membuat NIK sintetis seragam di digit akhir; (d) pengecoh dibuat acak tanpa melihat PRISM, sehingga sebagian kecil 16 digit acak bisa kebetulan lolos `medium` (2,73% menurut hitungan Lampiran B) dan itu dihitung sebagai false positive, bukan dibuang. Pemeriksaan `assess_nik` terhadap seluruh NIK positif lulus tanpa selisih, termasuk 47 label D2 yang ditulis tangan (hasil ini diperoleh setelah nilai D2 diseragamkan ke nomor urut `0000` dan email berpenanda `uji`; perubahan itu tidak menyentuh baris, label, atau jenis kasus). **Belum:** D3 (python-stdnum), D4, dan `evaluate.py` (langkah 13).

Memenuhi: KF-25.
- Kerjakan:
  - Buat `evaluation/scripts/make_dataset.py` (Faker `id_ID` sebagai bahan nama dan email).
  - Pilih **satu bidang** sebagai tema tahap pertama (belum dipilih ⚠️). Bidang hanya tema pembuat data, bukan kolom label.
  - Hasilkan berkas di `data/synthetic/`: CSV, YAML, Markdown, dan kode dengan komentar (D1).
  - Tulis sekitar 30 kasus tulisan tangan di `data/synthetic/tulis_tangan/` (D2): NIK dengan spasi atau tanda hubung, NIK di CSV ekspor, angka 16 digit di log, NIK di tengah kalimat. Tulis **sebelum menjalankan PRISM padanya**. Kasus berpemisah diharapkan **0 temuan**.
  - Isi **positif**: NIK, HP, dan email palsu. Email positif memakai domain di daftar penyedia pribadi. Termasuk satu NPWP orang pribadi (16 digit, sama dengan NIK) dan satu nomor KK sintetis, berjenis `nik`.
  - Isi **negatif / pengecoh**: angka 16 digit yang tidak valid, nomor rekening, ID transaksi, timestamp, UUID.
  - NIK positif dibuat dengan generator sendiri yang mengikuti aturan langkah 6, bukan langsung dari Faker ⚠️ (Faker `id_ID` mungkin menghasilkan NIK yang tidak lolos pemeriksaan).
  - Buat NIK positif untuk **tiap tingkat**: `high` (tanggal dan kecamatan valid), `medium` (kecamatan tidak terdaftar), dan sebagai negatif `low` (bulan salah dan 16 digit acak). Tambahkan satu nomor KK sintetis (format sama, tanggal = tanggal perekaman): labelnya positif dan jenisnya `nik`.
  - Tulis label di `data/labels/ground_truth.csv` dengan kolom `berkas, baris, jenis, label, level_diharapkan, asal_sampel, kata_konteks, jenis_berkas, split`. `level_diharapkan` diisi untuk NIK. `split` bernilai `kalibrasi` atau `uji`.
  - Bagi **per berkas**, bukan per baris: sekitar sepertiga berkas D1 menjadi `kalibrasi`, sisanya ditambah seluruh D2 menjadi `uji`.
- Cek berhasil:
  - `assess_nik` memberi tingkat yang sama dengan `level_diharapkan` untuk semua NIK positif
  - jumlah positif dan negatif tercatat
  - tidak ada berkas yang punya baris di dua `split`
  - tidak ada data asli orang

**Langkah 11. Tes otomatis (melengkapi)** (±60 menit)

**Status: selesai 26 Nov. 2026.** `docs/planning/matriks-kf-tes.md` (matriks KF → tes), `tests/test_matriks_kf.py`, `tests/test_pengecoh.py`, `tests/test_workflow.py`. **Hasil:** 400 tes lulus dan 3 `xfail` (403 dikumpulkan). **Matriks:** KF-01 sampai KF-29 semuanya punya baris. KF-01 sampai KF-25 dan KF-27 sampai KF-29 punya tes, dan `test_matriks_kf.py` memeriksa bahwa tiap tes yang disebut benar-benar ada; satu-satunya pengecualian KF-26 (`evaluate.py`, langkah 13), dengan alasan tertulis dan diperiksa tes. **Pengecoh (`fps`):** 26 nilai (UUID, timestamp, rekening, ID transaksi, angka biasa seperti IP, ISBN, nominal, hash) **tidak ada yang dilaporkan pada ambang bawaan**. Pada ambang `low`, 5 muncul sebagai kandidat `low` (16 digit timestamp mikrodetik, rekening 10 digit berawalan 82, kartu uji 16 digit, ID transaksi 16 digit, nominal `8.123.456.789`), didokumentasikan sebagai perilaku saat ini. **Workflow:** `privacy-scan.yml` masih placeholder langkah 2, jadi tiga tes yang menunggu workflow nyata (setup-python 3.13, perintah `prism scan`, `--exclude` folder data uji) ditandai `xfail(strict=True)`: tes akan gagal bila lolos sebelum langkah 12 selesai, sehingga tandanya wajib dihapus saat itu. **Lingkungan bersih:** berkas disalin dari `git ls-files` (menghormati `.gitignore`, sehingga juga membuktikan data log ikut repo), venv baru berisi hanya `pytest`, Python 3.13.2: hasil sama, 400 lulus dan 3 `xfail`. **Keterulangan:** dua kali jalan di lingkungan itu menghasilkan hasil sama. **Gerbang 3 tercapai:** kode, data, dan tes siap dipasang ke CI dan dievaluasi.

Memenuhi: KF-27 (⚠️ Usulan).
- Kerjakan:
  - Tes inti sudah ditulis di langkah 3 sampai 9. Langkah ini **menutup celah**: buat matriks KF → tes (tiap KF-01 sampai KF-24 punya paling sedikit satu tes), tambah tes pengecoh (UUID, timestamp, nomor rekening tidak boleh terdeteksi), dan jalankan di lingkungan bersih.
  - Lengkapi `tests/` dengan pytest: validasi NIK, mask, prefilter, dedup, struktur JSON, exit code.
  - Folder `tests/` dikecualikan di CI (langkah 12), jadi nilai uji sintetis boleh ditulis langsung di berkas tes.
  - Tes dijalankan lokal. Menjalankannya juga di CI itu opsional dan bukan syarat MVP.
- Cek berhasil: `PYTHONPATH=src pytest` hijau dan matriks KF → tes tidak punya baris kosong.

#### Fase D. CI

**Langkah 12. Workflow nyata** (±50 menit)

**Status: selesai 27 Nov. 2026.** `.github/workflows/privacy-scan.yml` (workflow nyata), `tests/test_workflow.py` (tiga tanda `xfail` dihapus). **Hasil:** 403 tes lulus, 0 `xfail`. **Workflow:** `on: [push, pull_request]`; `actions/checkout@v7`, `actions/setup-python@v7` dengan Python `3.13` (sama dengan lokal), pindai `PYTHONPATH=src python -m prism scan . --exclude data/synthetic --exclude tests --exclude evaluation/results --exclude docs --json --output prism-report.json`, lalu `actions/upload-artifact@v7` dengan `if: always()` (artifact `prism-report`). Kode keluar tidak ditelan. **Versi Action** dicek di halaman rilis resmi masing-masing pada 27 Nov. 2026: ketiganya v7 yang terbaru. Halaman rilis tidak mencantumkan tahun, dan `setup-python` v7 belum pernah dicoba sebelum run ini (prism-test memakai v5). **Pindai lokal sebelum workflow** (salinan berkas yang di-track git, kondisi yang dilihat CI): dengan perintah di spesifikasi awal 97 temuan dan exit 1 (`docs/` 92, `src/prism/rules.py` 5); setelah dua keputusan di bawah, 0 temuan dan exit 0. **Keputusan:** (1) `--exclude docs` ditambahkan (spesifikasi sudah mengantisipasinya; isi `docs/` tidak diedit). **Batasan:** dokumen tidak dipindai, jadi PII asli yang kelak tertempel di `docs/` tidak tertangkap CI. Tulis sebagai titik buta di jurnal. (2) `--exclude` hanya untuk folder (`scanner.py`), jadi satu berkas tidak bisa dikecualikan. Mengecualikan seluruh `src/` ditolak karena kode PRISM sendiri harus tetap dipindai. Maka 5 komentar contoh di `rules.py` diubah (hanya komentar): contoh HP ditulis `08xx-xxxx-xxxx-1234` dan contoh NIK ditulis `"abc" + 16 digit NIK`. `prism scan src --min-level low` memberi 0 temuan. **Bukti di GitHub (dijalankan pengguna 27 Nov. 2026):** push berkas bersih ke `main` memberi job hijau dan artifact `prism-report` ada; cabang percobaan berisi satu NIK sintetis memberi job merah, lokasi tampil di log, nilai ter-mask, dan artifact JSON tetap ada; berkas percobaan dihapus memberi job hijau lagi. Pengguna melaporkan semuanya sesuai daftar periksa (nilai utuh tidak muncul di log maupun JSON). Tempat penyimpanan tangkapan layar belum dicatat. Prism-test (repo lain) memberi bukti tambahan merah, hijau, hijau, tetapi bukan workflow PRISM sendiri. **Ditunda, usulan pekerjaan lanjutan:** (a) pengecualian per berkas atau pola (misalnya `--exclude-file`), karena menyentuh `scanner.py`, KF-24, dan tes, serta di luar lingkup T5; (b) menjalankan `pytest` di CI (opsional, tidak jadi syarat MVP); (c) melindungi `src/prism/rules.py` dan `src/prism/data/` dengan branch protection (PR wajib dan status check `scan` wajib hijau) dan `.github/CODEOWNERS`, diatur di web GitHub oleh pengguna dan bergantung pada repo publik atau jenis akun. **Belum diputuskan:** `retention-days` artifact (bawaan 90 hari; repo publik berarti artifact bisa diunduh siapa saja, isinya sudah ter-mask).

Memenuhi: KF-22, KF-23, KF-24.
- Kerjakan: ganti isi `privacy-scan.yml` dengan:
  1. `on: [push, pull_request]`
  2. `actions/checkout`
  3. `actions/setup-python` (versi sama dengan lokal)
  4. Pindai: `PYTHONPATH=src python -m prism scan . --exclude data/synthetic --exclude tests --exclude evaluation/results --json --output prism-report.json`
  5. `actions/upload-artifact` untuk `prism-report.json` dengan `if: always()`
- Pin versi ketiga Action ⚠️ (cek versi terbaru di dokumentasi sebelum dipakai).
- Sebelum push pertama, jalankan pindai yang sama secara lokal dan lihat apakah dokumen di `docs/` memicu temuan. Contoh: `docs/planning/implementasi.md` memuat angka 16 digit contoh kartu kredit. Angka itu kemungkinan bertingkat `low` (kode 41 bukan provinsi ⚠️) dan tidak dilaporkan, tetapi pastikan lewat pindai lokal. Tambahkan `--exclude docs` bila perlu.
- `if: always()` pada upload membuat artifact JSON ada di setiap run, termasuk yang hijau. Bila ingin lebih hemat, ganti ke `if: failure()`.
- Cek berhasil:
  1. Push berkas bersih: job hijau.
  2. Buat branch percobaan, tambahkan satu berkas berisi NIK sintetis: job merah, lokasi tampil di log, nilai di-mask, JSON ada di artifact.
  3. Hapus berkas percobaan: job hijau lagi.
  4. Simpan tangkapan layar.

#### Fase E. Evaluasi dan dokumentasi

**Langkah 13. Evaluasi** (±90 menit)

**Status: sedang dikerjakan (kalibrasi sudah dijalankan, data uji belum). Dicatat 2 Des. 2026.** **Selesai:** `evaluation/scripts/evaluate.py` dan `tests/test_evaluate.py` (18 tes, metrik dihitung tangan), sehingga KF-26 punya tes. **Pengaman aturan beku:** `--split uji` dan `--split semua` ditolak (exit 2) kecuali git tag `aturan-beku` ada dan `src/` sama persis dengan tag itu, termasuk perubahan yang belum di-commit. PRISM hanya dijalankan pada salinan berkas milik split yang diminta, jadi tidak membaca split lain. **Pelanggaran protokol, harus disebut di laporan:** 2 Des. 2026, sebelum `evaluate.py` ada, `prism scan data/synthetic --min-level low` dijalankan pada seluruh data, termasuk split `uji` dan D2, hanya untuk melihat bentuk JSON. Yang terlihat: angka agregat (43 berkas, 519 temuan: nik 233, hp 157, email 129) dan satu temuan pertama (`csv_01.csv`, split `uji`). Tidak ada rincian per berkas dan tidak ada keputusan yang diambil dari angka itu. Meski begitu, data uji sudah terlihat sekilas sebelum aturan beku. **Hasil kalibrasi** (`evaluation/results/kalibrasi-2026-12-02.md`; 12 berkas, 188 label: 140 positif, 48 pengecoh): `low` precision 0,854, recall 1,000, FPR 0,500; `medium` precision 0,986, recall 0,986, F1 0,986, FPR 0,042; `high` precision 1,000, recall 0,729, FPR 0. Precision per tingkat bukti: `low` 0,083 (24 kunci), `medium` 0,947 (38), `high` 1,000 (102). Pembanding `\d{16}` polos pada jenis nik: precision 0,810 dan FPR 0,833, dibanding PRISM `medium` 0,970 dan 0,111. Waktu pindai median 3 kali: 0,056 detik (12 berkas). **Peringatan:** D1 dibuat dengan aturan yang sama dengan yang diuji (sirkular) dan sampelnya kecil, jadi angka ini bukan bukti akurasi di dunia nyata. **python-stdnum** (kandidat 16 digit di baris berlabel nik): 60 sama-sama menerima, 15 sama-sama menolak, 4 selisih. Keempatnya berprefiks provinsi 92, 95, 96 yang tidak dikenal daftar `id/loc` stdnum, sedangkan data PRISM (Kepmendagri 2430/2025) mengenalnya. Jadi bukan salah PRISM, melainkan beda tahun daftar wilayah (lihat `docs/research/pengujian-tool-lain-dan-data-uji.md` 3.5). Versi stdnum belum dicatat. **Temuan untuk keputusan kalibrasi:** (a) 2 pengecoh `bulan_salah` (`log_06.log:7`, `md_05.md:6`) bertingkat `medium` karena ada kata `nik` di dekat angka 16 digit berbulan salah, sehingga aturan konteks menaikkan `low` ke `medium`. Pertanyaan yang harus diputuskan: angka berkata `NIK` tetapi bulannya tidak valid dianggap pengecoh (label saat ini) atau tetap layak dilaporkan; (b) 2 positif `hp_tanpa_awalan` tidak terdeteksi di `medium` (dugaan: tanpa kata konteks sehingga tetap `low`, sesuai keputusan Langkah 8; belum diperiksa per baris); (c) kesesuaian tingkat dengan `level_diharapkan` hanya 51 dari 64 (0,797) dan 13 ketidaksesuaiannya belum diperiksa. **Belum dikerjakan:** kriteria "hasil kurang" belum ditulis (wajib sebelum data uji), kasus D2 buatan pengguna belum ada, keputusan kalibrasi belum diambil, tag `aturan-beku` belum dibuat, data `uji` dan waktu pindai akhir belum dijalankan. **Data uji eksternal (usulan):** IndoPII-Bench (Hugging Face, cc-by-sa-4.0, label oleh LLM) bisa jadi D5, hanya setelah aturan beku dan dijalankan sekali. Belum diunduh dan jumlah span NIK, KK, NPWP, HP, email belum diketahui. Tidak perlu di-fork karena bukan repo GitHub. Rincian di `docs/research/pengujian-tool-lain-dan-data-uji.md` 3.5. **Perbaikan protokol (diusulkan 3 Des. 2026):** karena data `uji` internal (D1 `uji` dan D2) sudah terlihat sekilas dan ditulis oleh penyusun aturan yang sama, data itu tidak lagi disebut uji murni, dan dilaporkan terpisah sebagai "uji internal". Data uji yang sah dibuat di luar sesi ini: dibuat LLM di platform lain dengan `docs/planning/prompt-data-uji-eksternal-v1.md` (tidak menyebut PRISM, aturan, tingkat, atau daftar domain), ditambah kasus tulisan tangan pengguna, dikumpulkan di repo terpisah, dan **tidak dibaca atau dipindai sebelum tag `aturan-beku`**. Urutan: (1) kriteria "hasil kurang" ditulis dan di-commit; (2) prompt v1 di-commit, hash SHA-256 dicatat; (3) data dibuat dan di-commit di repo terpisah, hash commit dicatat; (4) keputusan kalibrasi; (5) tag `aturan-beku`; (6) baru data dibaca, diubah ke format label, dan dijalankan sekali. Berkas mentah keluaran LLM tidak diedit, dan konversi dilakukan skrip deterministik. Recall dilaporkan juga pada himpunan bagian yang valid menurut python-stdnum, supaya NIK yang salah tulis oleh pembuat data tidak dihitung sebagai kegagalan PRISM. Batasan: pembuat data adalah LLM, jadi data cenderung rapi dan bertemplat. Minimal dua platform atau model berbeda dipakai, dan pengguna menulis sendiri 10 sampai 15 kasus. Rencana ini belum dijalankan.

**Data uji eksternal dibuat (3 Des. 2026).** Prompt dibekukan di repo ini pada commit `bf0cb08` (SHA-256 berkas `aa3a5dd5…dafdffe3`). Data dibuat pengguna di repo terpisah `prism-data-uji` (format objek git SHA-1): prompt disalin pada commit `512e085` (hash berkas sama), keluaran mentah dan manifest pada commit `aca07caf6614a5ed27a773e4fda5ccc3e3ba0d2e`. **Rancangan:** 4 platform (ChatGPT, Gemini, DeepSeek, Grok; tidak ada Claude) × 4 fokus (1 konfigurasi dan kode, 2 ekspor data dan SQL, 3 log dan chat, 4 dokumentasi dan fixture). Fokus ditambahkan sebagai satu baris di bawah prompt yang utuh. Tiap fokus muncul di 2 platform: 1 ChatGPT dan DeepSeek, 2 ChatGPT dan Grok, 3 DeepSeek dan Gemini, 4 Gemini dan ChatGPT. **Percobaan:** 11, dengan 3 gagal format, semuanya fokus 4 (Gemini 1 kali, Grok 2 kali). Sesuai aturan yang ditetapkan sebelumnya, fokus 4 di Grok dipindah ke ChatGPT setelah 2 kali gagal. Jadi 8 batch dipakai dan ChatGPT punya 3 batch. Dugaan penyebab (belum diperiksa): berkas Markdown memakai ``` sehingga bentrok dengan pembungkus blok di prompt. **Kondisi akun:** memori ChatGPT dimatikan dan dipakai Temporary Chat. Kondisi platform lain dan nama model tidak dicatat di manifest. **Hitungan menurut baris `SELESAI` model** (belum diverifikasi, akan dihitung ulang skrip): total 431 positif dan 144 pengecoh pada 8 batch yang dipakai. ChatGPT batch 1 dan 2 menyatakan 0 pengecoh, dan Grok batch 2 menyatakan 120 positif. **Keputusan:** kasus tulisan tangan pengguna (10–15) **tidak dibuat**, sehingga seluruh data uji eksternal buatan LLM. Ini menjadi batasan. **Belum dibaca:** isi `mentah/` belum dibuka atau dipindai. Yang dilihat hanya nama berkas dan manifest.

**Kriteria "hasil kurang" (disetujui pengguna 3 Des. 2026, ditulis sebelum data eksternal dibaca).** Semua diukur pada ambang `medium` pada data eksternal gabungan (8 batch). Angka batas ditetapkan sendiri, bukan dari literatur: hasil kalibrasi (0,986) dikurangi margin karena data eksternal diharapkan lebih sulit. **Hasil kurang bila salah satu gagal:** K1 recall NIK ≥ 0,90 pada NIK yang valid menurut python-stdnum (recall semua NIK tetap dilaporkan); K2 recall HP berawalan `0`, `62`, atau `+62` ≥ 0,85 (HP tanpa awalan hanya dilaporkan, karena sengaja `low` sejak Langkah 8); K3 recall email ≥ 0,90 (semua email positif, termasuk domain di luar daftar 13 domain, sehingga batasan daftar ikut terukur); K4 precision gabungan ≥ 0,90 (temuan pada nilai tak bertanda dihitung FP; precision setelah audit dilaporkan terpisah); K5 FPR pada pengecoh ≤ 0,15; K6 precision PRISM untuk NIK lebih tinggi daripada baseline `\d{16}`, tanpa batas selisih minimum karena tinggi baseline bergantung pada banyaknya pengecoh 16 digit di data. Selisih aslinya tetap dilaporkan. **Kelayakan data, juga ditetapkan sebelum dibaca:** penanda yang melanggar aturan keamanan (NIK tidak berakhiran 0000, HP tanpa 555, email tanpa `.uji`) dikeluarkan dari label dan dihitung; blok berkas yang tidak bisa diurai dikeluarkan dan dihitung; batch yang lebih dari 20 % penandanya dikeluarkan dilaporkan terpisah. **Akibat bila hasil kurang:** aturan **tidak** diubah sebelum hasil dicatat. Yang dilakukan adalah analisis FN dan FP per `asal` dan per jenis berkas, lalu perbaikan ditulis sebagai saran. Bila aturan diperbaiki sesudahnya, klaim akurasi versi baru butuh data baru dan tidak boleh memakai data ini lagi. **Perluasan ke banyak bidang** (rencana lama) tidak lagi dipakai sebagai akibat, karena data eksternal tidak dibatasi satu bidang.

**Keputusan kalibrasi (3 Des. 2026, disetujui pengguna; hanya memakai split `kalibrasi`).** (b) Ke-13 ketidaksesuaian tingkat semuanya NIK yang ada kata `nik`/`ktp` atau judul kolom. Kolom `level_diharapkan` berisi tingkat bukti **sebelum** konteks (sama dengan `assess_nik`, dijaga `test_dataset.py`), sedangkan PRISM menaikkan satu tingkat sesuai KF-14. Jadi PRISM benar dan alat ukurnya yang salah. `evaluate.py` sekarang membandingkan dengan `tingkat_harapan_akhir` (naik satu bila ada kata konteks PRISM; `kk` dan `npwp` tidak dihitung). (a) **A2:** angka 16 digit berbulan salah yang disertai kata `nik`/`ktp` dilabeli **positif** (`asal_sampel` `nik_bulan_salah_berkonteks`, `level_diharapkan` tetap `low`), karena penulisnya menyatakan itu NIK. Ini sejalan dengan definisi FN di 1.4 dan dengan prompt data eksternal ("selama niat penulisnya jelas sebuah NIK"). Tanpa kata itu tetap pengecoh `bulan_salah`. Aturan PRISM tidak diubah. Ada 7 label yang berubah (2 kalibrasi, 5 uji internal), dan `make_dataset.py` menghasilkan berkas data yang identik. Total sekarang 595 label: 445 positif, 150 negatif. (c) **C2:** dua HP tanpa awalan yang terlewat ternyata memakai kata `ponsel` dan `contact`, yang belum ada di daftar konteks HP. Ditambahkan `ponsel`, `handphone`, `seluler`, `selular`, `contact` ke `rules.py` (KF-14), dengan tes di `test_engine.py` dan `test_hp.py` (437 tes lulus). Ini **satu-satunya perubahan aturan** sebelum beku. **Kalibrasi ulang** (`evaluation/results/kalibrasi-2026-12-03.md`): `medium` precision, recall, F1 1,000, FPR 0; kesesuaian tingkat 66/66; baseline `\d{16}` precision 0,835 dan FPR 0,812. **Angka ini tidak bermakna sebagai akurasi:** data dibuat dengan aturan yang sama dan aturan baru saja disetel dari data ini. Hasil 2 Des. disimpan sebagai riwayat. **Akibat pada uji internal:** templat D1 banyak memakai kata "ponsel", sehingga perubahan C2 juga menaikkan hasil D1 `uji`. Ini menambah alasan D1 `uji` hanya dilaporkan sebagai "uji internal".

**Alat untuk data eksternal (3 Des. 2026; aturan konversi ditetapkan sebelum data dibaca).** `evaluation/scripts/convert_eksternal.py` (29 tes di `tests/test_convert_eksternal.py`, memakai contoh tiruan dari spesifikasi prompt, bukan isi `mentah/`). Skrip menolak jalan (exit 2) bila tag `aturan-beku` belum ada atau folder `mentah/` punya perubahan yang belum di-commit. Aturannya: satu berkas mentah sama dengan satu batch, dan berkas bernama `fail` dilewati. Isi blok diambil di antara pagar ``` pertama dan terakhir, supaya pagar bersarang di Markdown ikut sebagai isi, dan blok tanpa pagar dikeluarkan. Penanda yang tidak sah diganti `[penanda_rusak]`. Positif yang melanggar aturan keamanan diganti X dan tidak berlabel. Bila positif dan pengecoh sejenis ada di satu baris, label positif dan konfliknya dihitung. Batch yang lebih dari 20 % penandanya dikeluarkan menjadi split `eksternal_terpisah`. Kolom tambahan `kelompok` membedakan `hp_berawalan` dan `hp_tanpa_awalan` dari nilainya. **Keluaran disimpan di repo data, bukan di repo PRISM** (keputusan pengguna 3 Des. 2026), di folder `prism-data-uji/konversi/`: `data/eksternal/<batch>/…`, `ground_truth_eksternal.csv`, dan `ringkasan.json`, yang mencatat commit repo data dan SHA-256 tiap berkas mentah. Dengan begitu NIK palsu tidak masuk repo PRISM dan workflow CI tidak berubah. Folder `konversi/` di-commit pengguna di repo data setelah tag beku. `evaluate.py` menerima split `eksternal` dan `eksternal_terpisah` (keduanya dijaga tag beku, dan wajib memakai `--akar-data <repo data>/konversi`) dan menghitung K1–K6 di setiap laporan. Laporan hasilnya (`evaluation/results/eksternal-….md`, nilai disamarkan) tetap disimpan di repo PRISM.

**Pemeriksaan `src/` terhadap spesifikasi sebelum beku (3 Des. 2026).** KF-01 sampai KF-21, KF-28, KF-29, dan bagian 3.2 dicocokkan dengan kode. Data referensi sesuai: 38 provinsi, 7.285 kecamatan, dan 13 domain email yang sama dengan KF-13. **Satu ketidaksesuaian diperbaiki:** jendela konteks (KF-14) membaca potongan kata panjang di tepi jendela (`teknik` jadi `nik`, `nikmat` jadi `nik`), padahal spesifikasi hanya menghitung kata yang utuh di dalam jendela. `ada_konteks` sekarang mencari kata di seluruh baris beserta posisinya dan hanya menghitung kata yang seluruhnya di dalam jendela. Ditambah 2 tes di `test_engine.py` (476 tes lulus). Kalibrasi diulang dan hasilnya identik, kecuali waktu pindai. HP `62` berpemisah tetap `high` dan sekarang tertulis di tabel KF-12 (keputusan pengguna 3 Des. 2026). Field JSON `location.target` sekarang tertulis di tabel dan contoh 3.2.3. **Nama tag beku: `v1.0.0`** (keputusan pengguna 3 Des. 2026), menggantikan nama `aturan-beku` yang disebut di catatan sebelumnya. Tag versi ini sekaligus menandai bahwa aturan PRISM final dan beku. `evaluate.TAG_BEKU` diubah, dan konverter memakai konstanta yang sama. **Selisih yang belum diperbarui (pengguna hanya meminta `location.target`):** contoh log error di 3.2.2 belum memuat "Tidak dilaporkan: N kandidat low.", padahal keluaran nyata memuatnya.

**Konversi dan evaluasi eksternal pertama: tidak sah (3 Des. 2026, setelah tag `v1.0.0`).** Pengguna menjalankan konversi lalu `evaluate.py --split eksternal` satu kali. Ringkasan konversi menunjukkan 5 dari 8 batch terbaca 0 atau hampir 0 penanda. Diperiksa dengan menghitung pola saja, tanpa membuka hasil evaluasi: (1) **ketiga batch ChatGPT**: tombol Copy menulis judul `\=== BERKAS: … ===` (escape Markdown), sehingga pengurai tidak mengenali satu blok pun, padahal penandanya utuh (10, 91, dan 77 `[[`). Ini kesalahan konverter. (2) **DeepSeek**: batch 3 tidak punya penanda sama sekali, padahal `SELESAI` mengklaim 64 positif dan 12 pengecoh. Batch 1 hanya punya 6 penanda (klaim 46 dan 24). ChatGPT batch 1 juga hanya punya 10 penanda (klaim 40). Ini kesalahan pembuat data: nilai tidak ditandai. **Keputusan pengguna:** (C) hasil jalan pertama tidak dihapus, tetapi diganti nama menjadi `evaluation/results/eksternal-2026-12-03-tidak-sah.{json,md}` dan tidak dipakai; isinya belum dibuka; (A) pengurai menerima `\` di depan judul, dengan 1 tes baru (478 tes lulus). Hanya pengurai yang berubah. `src/` tetap sama dengan tag `v1.0.0`. **(B), keputusan pengguna:** batch yang jumlah penandanya kurang dari 50 % klaim baris `SELESAI` diberi split `tidak_berlabel`, tidak dinilai, dan jumlahnya dilaporkan. Aturan ini dihitung otomatis oleh konverter dan tidak bergantung pada hasil PRISM. Yang diperkirakan kena: DeepSeek batch 1 dan 3, serta ChatGPT batch 1. Akibatnya fokus 1 (konfigurasi dan kode) tidak terwakili, dan fokus 3 tinggal Gemini. Ini dicatat sebagai keterbatasan. **Perbaikan alat ukur yang ditemukan bersamaan:** `evaluate.py` sebelumnya hanya menyalin berkas yang berlabel, sehingga salah lapor di berkas eksternal tanpa satu penanda pun tidak pernah terhitung dan precision terlihat terlalu tinggi. Sekarang konverter menulis `berkas_eksternal.csv` (semua berkas dan split-nya), dan `evaluate.py` memindai semuanya. Tes bertambah 5 di `test_convert_eksternal.py` dan 1 di `test_evaluate.py` (483 tes lulus). `src/` tetap sama dengan `v1.0.0`.

**Hasil evaluasi eksternal (3 Des. 2026, `evaluation/results/eksternal-2026-12-03.md`; diulang dua kali dengan hasil SAMA).** Dinilai 5 batch (ChatGPT 2 dan 4, Gemini 3 dan 4, Grok 2): 106 berkas, 680 positif, 180 pengecoh. Tidak ada penanda rusak atau pelanggaran keamanan. Pada `medium`: TP 665, FN 15, FP pengecoh 4, FP tak berlabel 465. K1 1,000, K2 1,000, K3 0,991, **K4 0,586 (gagal)**, K5 0,022, K6 0,814 dibanding baseline 0,705. **Kesimpulan formal: hasil kurang** (K4). **Audit (diizinkan K4, "dilaporkan terpisah"):** ke-465 FP tak berlabel semuanya berasal dari ChatGPT batch 2, yang hanya menandai nilai di 6 dari 23 berkas. Ke-465 nilai itu semuanya memenuhi aturan nilai fiktif (45 NIK berakhiran 0000, 210 HP memuat 555, 210 email `.uji`), jadi merupakan positif yang lupa ditandai pembuat data. **Precision setelah audit: 1130/1134 = 0,996.** Batasan: recall di 16 berkas tak bertanda tidak terukur; Grok menyumbang 381 dari 680 positif; fokus 1 tidak terwakili; definisi positif di prompt sama dengan cakupan PRISM (email kantor tidak teruji). Analisis 15 FN dan 4 FP belum dikerjakan.

**Data uji D5: IndoPII-Bench (aturan ditetapkan 3 Des. 2026 dan disetujui pengguna, sebelum data diunduh atau dilihat).** Sumber [77], revisi `f7602967ff3f3eccece235e633cf2d43c22ad6ff`. Hanya berkas `data/test.jsonl` (config `default`, split test) yang dipakai, dan dijalankan sekali setelah `v1.0.0`. Data mentah dan hasil konversinya disimpan di `~/prism-data-uji/indopii/`, tidak di-commit (CC BY-SA 4.0). Yang dicatat: revisi dan SHA-256 berkas. **Pemetaan label:** `NIK` dan `KK` menjadi `nik` positif (KF-10). `NPWP` berupa tepat 16 digit menjadi `nik` positif, NPWP bentuk lain menjadi pengecoh. `PHONE` seluler (angka setelah awalan `+62`, `62`, atau `0` diawali `8`, atau langsung diawali `8`) menjadi `hp` positif. `PHONE` lain (telepon tetap) di luar cakupan: tidak berlabel, hanya dihitung. `EMAIL` semua domain menjadi `email` positif. **Pengecoh (untuk K5):** span `BANK_ACCOUNT`, `CARD_NUMBER`, `NIP`, `BPJS`, `PASSPORT`, `SIM`, `PLATE`, dan NPWP selain 16 digit yang memuat minimal 8 digit. Jenisnya `nik` bila memuat 14 digit atau lebih, `hp` bila 8–13 digit. Yang kurang dari 8 digit tidak dihitung, karena prefilter PRISM butuh 8 digit. Label lain (NAME, ADDRESS, dan seterusnya) tidak dipetakan. **Berkas:** satu dokumen menjadi satu berkas `data/indopii/<genre>/<id>.<ext>`, dengan ekstensi `.csv`, `.json`, atau `.log` bila nama genre memuatnya, selain itu `.txt`. Baris dihitung dari offset karakter (`\r\n`, `\r`, dan `\n` masing-masing dihitung satu pemisah, sama seperti pembacaan PRISM). Dokumen tanpa label tetap dipindai. Positif dan pengecoh sejenis di satu baris dihitung positif. Kriteria K1–K6 dipakai apa adanya.

**Hasil D5 IndoPII-Bench (3 Des. 2026, `evaluation/results/indopii-2026-12-03.md`, dijalankan pengguna setelah `v1.0.0`).** Urutan terbukti: aturan di-commit 16:13:30 (`3e2e6da`), berkas diunduh 16:13:59. SHA-256 `test.jsonl`: `d3a8a6e5c685099e1b6701e256ff21ddf8b2e379106cc58220d82bfeb5305891`. Konversi: 480 dokumen (184 tanpa NIK, HP, atau email, tetap dipindai), 484 positif (139 NIK, 23 KK, 5 NPWP 16 digit, 227 HP seluler, 90 email), 137 pengecoh, 14 telepon tetap di luar cakupan, 58 pengecoh pendek tidak dihitung, 0 offset salah, 15 konflik sekunci. Pada `medium`: TP 421, FN 63, FP pengecoh 4, **FP tak berlabel 0**, precision 0,991, recall 0,870, F1 0,926, FPR 0,029. Per jenis: NIK precision 0,992 dan recall 0,784; HP 0,987 dan 0,991; email 1,000 dan 0,722. K1 1,000, K2 0,991, **K3 0,722 (gagal)**, K4 0,991, K5 0,029, K6 0,992 dibanding baseline 0,942 (FPR baseline 0,100, PRISM 0,017). **Kesimpulan formal: hasil kurang** (K3). **Penyebab yang dianalisis:** (1) 25 email terlewat, semuanya berdomain kantor atau instansi (batasan KF-13, lihat 5.2); (2) recall semua NIK 0,784 walaupun K1 1,000, karena K1 hanya menghitung NIK yang tertulis sebagai 16 digit utuh. 34 NIK dan KK hasil OCR (`O`/`l`) dan 1 NIK berspasi tidak terdeteksi sama sekali (lihat 5.2). Recall NIK semua bentuk wajib dilaporkan di samping K1. **Catatan:** IndoPII juga ditulis LLM dengan orang fiktif dan berlabel "silver", tetapi labelnya lengkap (setiap kemunculan) dan pengecohnya realistis (rekening, NIP, kartu). Karena itu D5 lebih layak dipakai untuk precision dan FPR daripada data LLM buatan sendiri. `src/` tidak diubah. Kedua kelemahan menjadi saran versi berikutnya.

**Analisis kesalahan (3 Des. 2026, tanpa mengubah berkas apa pun; dihitung ulang di luar `evaluate.py` dan jumlahnya sama dengan laporan: data LLM FN 15 dan FP 4, IndoPII FN 63 dan FP 4).** Penggolongan "siapa yang salah" adalah tafsiran penyusun. **FN:** (1) angka bercampur huruf mirip (`O`/`l`): IndoPII 37 (35 NIK/KK, 33 di antaranya dari `id_card_ocr`, ditambah 2 HP salah ketik di `email_corporate`); kelemahan PRISM. (2) email di luar 13 domain: LLM 2 (`outlook.co.id`, dugaan domain Outlook regional ⚠️ belum diverifikasi, berarti daftar domain pribadi pun tidak lengkap), IndoPII 25 (domain kantor dan instansi); rancangan KF-13. (3) NIK bertanggal mustahil tanpa kata konteks: LLM 10, semuanya ChatGPT (bulan 13–22), di baris dengan kata `identitas`/`identity` yang tidak ada di daftar kata konteks NIK. Ini kesalahan generator sekaligus celah kata konteks (bila ada, A2 menaikkannya ke `medium`). (4) HP tanpa awalan tanpa kata konteks: LLM 3 (2 di INSERT SQL, nama kolom di baris lain); rancangan Langkah 8 dan batasan konteks per baris. (5) NIK berspasi: IndoPII 1; batasan yang sudah tercatat. **FP pada pengecoh:** (1) rekening BNI berawalan `08` 10 digit: IndoPII 3. Bentuknya identik dengan HP, dan baris memuat `rekening`/`BNI`/`transfer`, tetapi PRISM tidak punya kata konteks negatif. (2) timestamp mikrodetik 16 digit: LLM 2. Ini sistematis: timestamp mikrodetik 2026–2027 diawali `17`/`18`, keduanya kode provinsi sah, sehingga hanya tanggal yang perlu kebetulan sah. Perkiraan teoretis ±7 % (kombinasi DDMM sah ±732 dari 10.000), jauh di atas ±2,73 % untuk 16 digit acak (KF-11); belum diukur. Relevan untuk T3 karena log padat timestamp. (3) 16 digit acak yang kebetulan sah: LLM 1 (nomor transaksi), IndoPII 1 (kartu Mastercard; awalan 51–53 selalu lolos kode provinsi, sedangkan Visa 4xxx tidak); sesuai perkiraan KF-11. (4) penyangkalan "bukan nik": LLM 1. Kata `nik` menaikkan tingkat, karena PRISM tidak memahami negasi. **Kelemahan PRISM yang ditemukan:** tidak tahan huruf mirip angka, timestamp mikrodetik terbaca NIK, tidak ada kata konteks negatif, dan daftar kata konteks serta domain disusun manual dan tidak lengkap (pola yang sama dengan kasus "ponsel" di kalibrasi). **Batas analisis:** jumlah FP kecil (4 + 4), cukup untuk menemukan jenis kelemahan tetapi tidak untuk menaksir frekuensinya. Genre IndoPII `structured_data` (isi tabel) ditulis sebagai `.txt` sesuai aturan konversi, sehingga judul kolomnya tidak dipakai sebagai konteks.

**Kerangka pengujian untuk jurnal (keputusan pengguna 3 Des. 2026):** dua jenis pengujian yang diturunkan dari kebutuhan PRISM sendiri, bukan meniru proyek lain: (1) **fungsional**: 55 tes black-box yang menjalankan CLI sungguhan (`test_cli.py`, `test_laporan.py`, `test_path_pii.py`), tes unit lainnya, CI nyata (Langkah 12), keterulangan, dan uji blokir PR; (2) **efektivitas deteksi**: K1–K6 pada tiga dataset dan analisis kesalahan. Kinerja (KN-02) dan uji kebocoran keluaran skala besar (KN-04) ditulis sebagai batasan. Template JNTETI (`~/Downloads/pi-lesgo/access.tex`) hanya mengatur format dan tidak menetapkan jenis atau jumlah pengujian.

**Uji fungsional blokir PR untuk mitigasi T5 (3 Des. 2026, dijalankan pengguna di repo `prism-test`).** Workflow baru `.github/workflows/gerbang-pii.yml` mengambil PRISM dari tag `v1.0.0`, memindai repo kecuali `data/` (data uji rekaan) dan `.prism/`, dengan `permissions: contents: read`. Sebelum di-push, diperiksa di lokal: repo tanpa `data/` bersih (exit 0), dan berkas berisi NIK sintetis menghasilkan `nik high` (exit 1). Perlindungan cabang `main`: *Require status checks to pass before merging* dengan check `gerbang-pii`, ditambah *Do not allow bypassing the above settings*. **Hasil:** PR yang menambah `uji-pii.txt` berisi NIK sintetis membuat `gerbang-pii` merah dan tombol merge terkunci. Setelah berkas dihapus di PR yang sama, `gerbang-pii` hijau dan merge terbuka, walaupun `prism-percobaan / pindai-semua` tetap merah (job itu memang dirancang merah dan bukan check wajib). Jadi yang mengunci merge adalah PRISM, bukan check lain. Job `pindai-semua` juga diperiksa di lokal dengan PRISM terkini: exit 1 dan "COCOK: semua sesuai harapan" (388 temuan). **Klaim yang didukung:** bila dipasang sebagai *required status check* tanpa bypass, PRISM mencegah PR berisi PII digabung ke cabang utama. **Batasan:** commit berisi NIK tetap tersimpan di riwayat PR dan cabang di GitHub, karena PRISM tidak menghapus data yang sudah ter-push. Admin dapat melewati aturan bila opsi bypass tidak dicentang. Workflow PRISM sendiri (`privacy-scan.yml`) belum memakai `permissions: contents: read`.

Memenuhi: KF-26, KN-02, KN-03, KN-06. Jadwal rinci: [skema-evaluasi.md](skema-evaluasi.md) bagian 6.
- **Sebelum menjalankan data uji:** tulis kriteria "hasil kurang" yang memicu perluasan ke banyak bidang.
- Kerjakan di `evaluation/scripts/evaluate.py`:
  - Jalankan PRISM pada `data/synthetic/` (tanpa `--exclude`) dan ambil JSON.
  - Cocokkan dengan `ground_truth.csv` per (berkas, baris, jenis): hitung TP, FP, FN.
  - Hitung precision, recall, F1, dan FPR (pengecoh yang salah terdeteksi dibagi jumlah pengecoh), **untuk tiap ambang** (`--min-level low`, `medium`, `high`). Laporkan jumlah sampel tiap sel.
  - Hitung precision per tingkat dan bandingkan dengan peluang lolos kebetulan di KF-11 (bagian 3.1).
  - **Urutan wajib:** (1) bandingkan ambang dan aturan konteks pada data `kalibrasi`, (2) tulis keputusan dan alasannya, (3) **bekukan**, (4) jalankan data `uji` **sekali**. Bila hasil uji mengecewakan lalu aturan diperbaiki, laporan harus menyebut bahwa data uji sudah terlihat.
  - Pembanding: baseline `\d{16}` polos, dan python-stdnum pada NIK dari D1 dan D2. Tiap selisih diperiksa: salah di PRISM, salah di stdnum, atau beda tahun daftar wilayah. Presidio (U1) opsional.
  - Ukur waktu pindai tiga kali, laporkan median.
  - Tulis ke `evaluation/results/`, lengkap dengan `--min-level` dan tanggal.
- Cek berhasil: angka keluar dan bisa diulang dengan hasil yang sama (NFR-07). Skrip evaluasi sendiri diuji dengan contoh kecil yang hasilnya dihitung tangan.

**Langkah 14. Dokumentasi dan demo** (±45 menit)

Memenuhi: dokumentasi dan bukti MVP (bagian 1.3).
- Kerjakan:
  - Tulis di `README.md`: cara menjalankan lokal, cara kerja CI, contoh keluaran, dan batasan.
  - Lengkapi tangkapan layar merah dan hijau.
- Cek berhasil: orang lain bisa menjalankan `prism scan` dari README tanpa bertanya.

### B.3 Ringkasan urutan dan waktu

| Fase | Langkah | Hasil utama | Waktu |
|---|---|---|---|
| A | 1. Format PII resmi | `format-pii-indonesia.md` | 75 mnt |
| A | 2. Workflow merah dan hijau | Tangkapan layar | 45 mnt |
| B | 3. Kerangka CLI | `prism scan` dan exit code | 60 mnt |
| B | 4. Telusuri dan prefilter | Ringkasan berkas dan baris | 75 mnt |
| B | 5. Rule NIK (regex) | Deteksi pertama | 45 mnt |
| B | 6. Penilaian bukti NIK | Tes lulus | 75 mnt |
| B | 7. HP dan email | Dua rule | 75 mnt |
| B | 8. Konteks, ambang, dedup | Tingkat dan penyaringan | 75 mnt |
| B | 9. Laporan dan exit code | Teks, JSON, mask | 75 mnt |
| C | 10. Data sintetis dan label | `data/` terisi | 105 mnt |
| C | 11. Tes otomatis (melengkapi) | `pytest` hijau | 60 mnt |
| D | 12. Workflow nyata | Merah dan hijau di CI | 50 mnt |
| E | 13. Evaluasi | Precision, recall, F1, FPR, waktu | 90 mnt |
| E | 14. Dokumentasi | README, bukti | 45 mnt |
| | **Total** | | **±16 jam** |

- Langkah 1 harus selesai sebelum langkah 6 dan 7 (aturan validasi butuh sumber resmi).
- Langkah 10 boleh dikerjakan paralel dengan langkah 7 sampai 9.
- Bila waktu mepet, urutan prioritas: langkah 1 sampai 6, 9, 12, lalu sisanya.
- ⚠️ **Total ±16 jam di atas memakai waktu lama untuk langkah 10, 11, dan 13 (105 + 60 + 90 = 255 menit).** [skema-evaluasi.md](skema-evaluasi.md) bagian 6 memperinci ketiganya menjadi ±10,5–11 jam (minimum) atau ±13–14 jam (penuh), setelah jam evaluasi dikoreksi pada 18 Nov. (dari ±8 jam). Bila memakai angka skema-evaluasi, total menjadi sekitar **22–23 jam (minimum)** atau **25–26 jam (penuh)** (695 menit langkah lain + angka skema-evaluasi, perkiraan saya, bagian "Tulis hasil" H7 mungkin sedikit tumpang tindih dengan langkah 14). Angka mana yang dipakai belum diputuskan.
