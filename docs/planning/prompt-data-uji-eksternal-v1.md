Kamu membantu membuat DATA UJI untuk alat pemindai data pribadi di repositori kode. Alat itu mencari NIK, nomor HP, dan email pribadi di berkas teks. Tugasmu: menulis berkas-berkas tiruan yang menyerupai isi repositori nyata, berisi data pribadi FIKTIF yang ditandai, supaya jawaban benarnya (ground truth) pasti.

## 1. Apa yang dianggap data pribadi (positif)

- nik: Nomor Induk Kependudukan Indonesia, 16 digit, ditulis polos (tanpa pemisah) atau tertanam dalam teks. Struktur: 6 digit kode wilayah (2 provinsi, 2 kabupaten/kota, 2 kecamatan), lalu 6 digit tanggal lahir ddmmyy (untuk perempuan tanggalnya ditambah 40), lalu 4 digit urut. Pakai kode wilayah yang menurutmu benar-benar ada. Boleh juga NIK yang ditulis dengan cara yang lazim di data nyata (misalnya dalam tanda kutip, setelah label, atau menempel pada teks lain), selama niat penulisnya jelas sebuah NIK.
- hp: nomor telepon seluler Indonesia dalam bentuk yang lazim ditulis orang: dengan +62, 62, atau 0 di depan, dengan atau tanpa spasi, strip, atau titik, dan juga tanpa awalan sama sekali seperti sering terjadi di isian formulir. Variasikan.
- email: alamat email pribadi, yaitu yang memakai penyedia layanan publik (gmail, yahoo, outlook, hotmail, icloud, proton, dan sejenisnya).

## 2. Pengecoh (negatif) yang juga harus ditandai

Sisipkan nilai yang MIRIP tetapi BUKAN data pribadi, dan tandai juga:
- bukan_nik: angka 16 digit atau yang mirip, yang bukan NIK (nomor kartu, rekening, ID transaksi, UUID, timestamp, hash, nomor seri, dan sebagainya).
- bukan_hp: deretan digit yang bukan telepon seluler (telepon rumah, nominal uang, ID, tanggal, nomor versi, dan sebagainya).
- bukan_email: email yang bukan pribadi (domain perusahaan, instansi, atau sekolah; alamat sistem seperti noreply; contoh di dokumentasi).
- Tambahkan sendiri sekurang-kurangnya 5 jenis pengecoh lain yang menurutmu paling mungkin menipu pemindai, dan namai di kolom `asal`.

## 3. Aturan keamanan nilai fiktif (wajib)

- Semua nilai fiktif. Jangan memakai data orang sungguhan, tokoh publik, atau instansi sungguhan sebagai pemilik data.
- NIK: empat digit terakhir SELALU 0000.
- HP: harus memuat deretan 555 di tengah nomor, sehingga jelas fiktif (misalnya 0812 555 1234).
- Email: bagian sebelum tanda @ harus berakhiran .uji (misalnya budi.santoso.uji@gmail.com).
- Pengecoh bukan data pribadi, tetapi jangan memakai nilai yang kebetulan NIK atau nomor telepon sungguhan.

## 4. Format keluaran (wajib persis)

Untuk tiap berkas, tulis satu baris pembuka, lalu isi berkas di dalam satu blok kode:

=== BERKAS: nama/path/berkas.ext ===
```
isi berkas apa adanya
```

Tandai SETIAP nilai yang masuk definisi di bagian 1 dan 2 dengan penanda yang membungkus nilai itu:
- Positif: `[[nik|asal|NILAI]]`, `[[hp|asal|NILAI]]`, `[[email|asal|NILAI]]`
- Pengecoh: `[[!nik|asal|NILAI]]`, `[[!hp|asal|NILAI]]`, `[[!email|asal|NILAI]]`

`asal` adalah satu kata huruf kecil dengan garis bawah yang menjelaskan jenis sampel (misalnya `nik_polos`, `hp_awalan_62`, `email_gmail`, `uuid`, `rekening`). NILAI harus persis sama dengan teks yang akan muncul di berkas. Penanda akan dihapus oleh skrip sebelum berkas dipakai, jadi tulis teks di sekitarnya seperti berkas asli. Jangan bergantung pada penanda agar berkas terbaca. Nilai yang ditandai satu per satu, dan satu baris boleh memuat beberapa penanda. Jangan menaruh data pribadi atau pengecoh yang tidak ditandai.

## 5. Isi dan keberagaman

- 20 berkas per permintaan, masing-masing 15 sampai 60 baris.
- Ragam jenis berkas: csv, tsv, json, yaml, toml, env, ini, xml, html, css, js, ts, py, java, go, php, sql, sh, md, txt, log, Dockerfile, dan lainnya.
- Ragam isi: ekspor data, log aplikasi, konfigurasi, kode dengan komentar, dokumentasi, percakapan layanan pelanggan, formulir, README berisi contoh, fixture tes, dump SQL.
- Ragam bahasa dan gaya: Indonesia formal, informal atau chat, campur Inggris, singkatan, dan salah ketik yang wajar.
- Nama kolom dan variabel bervariasi: ada yang menjelaskan jenis datanya, ada yang generik atau tidak berhubungan (`col_7`, `ref`, `data`, `x`).
- Banyak baris yang tidak berisi apa pun. Kepadatan data pribadi tidak seragam antarberkas.
- Posisi nilai bervariasi: awal, tengah, akhir baris. Sebuah baris boleh memuat beberapa nilai.
- Target tiap permintaan: sekitar 40 nilai positif dan 20 pengecoh, tercampur di ketiga jenis.
- Nama berkas tidak boleh memuat data pribadi.
- Tulis seperti berkas nyata. Jangan membuat berkas yang tampak dirancang untuk mengakali alat tertentu.

## 6. Cara menjawab

Jangan menjelaskan apa pun. Keluarkan hanya 20 blok berkas sesuai format di atas. Setelah blok terakhir, tulis satu baris:
SELESAI: <jumlah berkas> berkas, <jumlah positif> positif, <jumlah pengecoh> pengecoh
(hitunganmu sendiri).
