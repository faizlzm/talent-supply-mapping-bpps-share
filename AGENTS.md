# Reusable Talent Supply Mapping & GAP Fulfillment Pipeline BPPS

## Tujuan dan tahapan

Petakan pasokan talenta dari Balai Kementerian PU dan simulasikan pemenuhan GAP BPPS. Hasil digunakan untuk peninjauan administratif. Keputusan resmi penempatan dan mutasi berada di luar pipeline.

1. Project Preparation.
2. Implementasi pipeline reusable, pelaksanaan lokal, dan validasi awal.
3. Validasi menyeluruh, finalisasi laporan, presentasi, dan diagram.

Kerjakan satu tahap pada satu waktu. Laporkan jumlah data, temuan, kendala, dan berkas yang dihasilkan pada akhir setiap tahap. Tunggu persetujuan pengguna sebelum melanjutkan.

## Sumber data

- Workbook pegawai terbaru, sheet `Terpilih`, adalah sumber utama atribut pegawai dan Balai asal. Gunakan snapshot yang ditunjuk di konfigurasi.
- `KAMUS.xlsx` menyediakan nomenklatur lengkap pada sheet `JF` serta peta wilayah dan kebutuhan BPPS pada sheet `BALAI`. Gunakan kolom kebutuhan sesuai jenis JF.
- Workbook Rev1, sheet `Nama-nama`, adalah sumber bezetting BPPS. Rev1 merepresentasikan bezetting aktual. Gunakan NIP unik serta provinsi penugasan dan jenis JF dari Rev1. Pertahankan baris tanpa Balai Penugasan bila provinsi penugasan terpetakan. Kolom eksisting pada `KAMUS.xlsx` hanya dipakai untuk pembanding historis.
- Notebook, hasil lama, proposal, dan `Potensi.zip` adalah arsip. Angka baseline lama hanya boleh dipakai untuk regression testing pada snapshot dan aturan lama yang sesuai.

## Kelayakan dan prioritas talenta

- Cakupan PNS pada unit kerja Balai Ditjen SDA, Bina Marga, Cipta Karya, dan Bina Konstruksi. Pertahankan Unor sebagai atribut asal dan pembeda kunci Balai. Terapkan aturan yang sama pada semua Unor.
- Kandidat harus bergolongan III/a–III/d, memiliki predikat SKP Sangat Baik, dan berjabatan fungsional. Audit golongan kosong dan keluarkan sementara dari pool. Kelengkapan SKP dan pengiriman BKN adalah atribut informasi.
- Prioritas kategori adalah **JF PU Formasi**, **JF Non PU Formasi**, lalu **JF PU Non Formasi**. JF Non PU Non Formasi dikeluarkan dari pool. Cocokkan nomenklatur jabatan lengkap beserta jenjangnya secara eksak setelah normalisasi kapitalisasi dan spasi. Catat nomenklatur tanpa padanan dan konflik bidang untuk pemeriksaan manual. Gunakan padanan eksplisit yang telah disetujui.
- Dalam kategori yang sama, urutkan `BERTALENTA = YA` terlebih dahulu, lalu usia termuda dan nama A–Z. Gunakan NIP teks sebagai pembeda terakhir. Catat data pengurutan yang kosong atau tak dikenal pada audit. Usia adalah kunci urutan administratif.
- Pertahankan kandidat berjabatan rangkap perbendaharaan sementara dan beri penanda berdasarkan informasi eksplisit pada sumber.

## Wilayah dan dua formasi khusus DKI Jakarta

- Gunakan wilayah pada sheet `BALAI`. Petakan Sulawesi Utara dan Gorontalo ke `SULAWESI UTARA - GORONTALO`.
- Simpan Balai dan wilayah asal secara terpisah dari wilayah dan Balai penugasan BPPS.
- Kedua nomenklatur berikut memiliki cakupan formasi hanya untuk tujuan DKI Jakarta. Pemenuhan hanya menuju BPPS pada wilayah asal kandidat. Pakai kategori Non Formasi bagi JF PU dengan nomenklatur khusus yang wilayah asalnya di luar cakupan, disertai catatan audit.
  - ANALIS PEMBIAYAAN INFRASTRUKTUR PEKERJAAN UMUM DAN PERUMAHAN AHLI MUDA
  - ANALIS PEMBIAYAAN INFRASTRUKTUR PEKERJAAN UMUM DAN PERUMAHAN AHLI PERTAMA

## Eksisting, threshold, dan sisa GAP

- Hitung eksisting sumber sebagai NIP unik pada kelompok Balai asal dan nomenklatur jabatan lengkap beserta jenjang. Bentuk denominator dari PNS berjabatan fungsional pada Balai dalam cakupan sebelum menyaring golongan, SKP, atau Bertalenta. Keluarkan NIP Rev1 yang masih tercatat dari eksisting aktif dan pool kandidat tambahan.
- Audit NIP Rev1 yang cocok, hanya ada di Rev1, atau memiliki atribut asal berbeda. Bandingkan eksisting, threshold, dan jumlah kelompok terdampak dengan dan tanpa NIP Rev1 yang cocok. Gunakan atribut dari workbook pegawai untuk pengelompokan Balai asal.
- Hitung `Threshold = FLOOR(0,50 × Eksisting Balai asal)` dan `Maksimal Potensi Pengambilan = MIN(Threshold, Talenta)` untuk setiap kelompok asal. `Talenta` adalah jumlah NIP unik pada pool kandidat yang memenuhi aturan skenario.
- Kendalikan pengambilan akhir dengan kapasitas tersisa kelompok asal serta sisa GAP BPPS tujuan menurut wilayah dan jenis JF. Awali GAP dari kebutuhan BPPS dikurangi bezetting Rev1 pada kunci wilayah dan jenis JF dan batasi sisa GAP minimum nol. Satu NIP dapat terpilih paling banyak sekali per skenario. Gunakan urutan yang sama untuk semua Balai. JF PU menggunakan GAP JF PU dan JF Non PU menggunakan GAP JF Non PU. Satu kapasitas kelompok asal dipakai bersama jika kandidatnya tercatat di beberapa wilayah. Proportional allocation dan perlakuan khusus antar-Unor dilarang.
- Jalankan skenario seluruh jenjang dan skenario khusus Ahli Pertama/Terampil secara independen. Keduanya dimulai dari kebutuhan, bezetting, GAP awal, dan threshold yang sama, dengan saldo kapasitas dan GAP terpisah. Pembatasan Ahli Pertama/Terampil hanya berlaku pada kandidat skenario terbatas.

## Reproduksibilitas dan privasi

- Gunakan Python, Pandas, Openpyxl, Matplotlib, Seaborn, dan Jupyter Notebook dalam environment `bpps-talent`. Gunakan Markdown berbahasa Indonesia dan kode sederhana dengan jalur relatif.
- Gunakan `config.yaml` untuk pengaturan run. Kode produksi menghitung jumlah dari data aktual. Pertahankan NIP sebagai string, nilai asli sumber, dan jejak baris. Validasi skema, error Excel pada kolom yang dipakai, duplikasi NIP, kardinalitas penggabungan, rekonsiliasi jumlah, kategori yang saling lepas, aturan wilayah, pengurutan, dan batas pengambilan.
- Tandai data hilang dan dokumentasikan alasan eksklusi. Audit padanan jenjang, wilayah, dan klasifikasi yang tidak dikenali.
- Pertahankan seluruh raw data, notebook, dan output lama. Simpan setiap run baru di jalur terpisah. Pisahkan akses keluaran agregat dan keluaran beridentitas. Jalankan pemeriksaan privasi sebelum membagikan artefak. Gunakan data sintetis untuk tes dan hasil agregat untuk komunikasi.
- Jangan mengirim data mentah atau identitas pegawai ke layanan eksternal tanpa izin.
