# Reusable Talent Supply Mapping & GAP Fulfillment Pipeline BPPS

## Tujuan

Petakan pasokan talenta dari Balai Kementerian PU dan simulasikan pemenuhan GAP BPPS untuk peninjauan administratif. Keputusan resmi penempatan dan mutasi berada di luar pipeline.

## Sumber data

- Gunakan sheet `Terpilih` pada `data/raw/pegawai-pns-dan-pppk-terpilih.xlsx` sebagai sumber pegawai. Snapshot ditentukan di konfigurasi. Sheet `Sheet1` berada di luar cakupan.
- Gunakan sheet `BALAI` pada `KAMUS.xlsx` untuk wilayah, kebutuhan, dan kolom bertajuk `EKSITING` BPPS per jenis JF. Gunakan sheet `JF` untuk formasi.
- Gunakan `klasifikasi_jf.csv` untuk menentukan jenis JF dari nomenklatur lengkap setelah normalisasi kapitalisasi dan spasi. Padanan tanpa identitas ini berasal dari kolom `NAMA JABATAN` dan `KATEGORI` pada snapshot sebelumnya. Audit nomenklatur tanpa padanan dan konflik dengan KAMUS.
- Format workbook dibuat dari kode dan skema tampilan. Bezetting KAMUS berupa agregat sehingga pencocokan NIP pegawai yang sudah ditempatkan memerlukan daftar bezetting aktual terpisah.
- Gunakan benchmark hanya untuk menguji snapshot dan aturan yang sesuai. Uji sintetis dapat dijalankan tanpa workbook sumber aktual.

## Kelayakan dan prioritas talenta

- Cakupan meliputi unit berawalan `BALAI` pada Ditjen SDA, Bina Marga, Cipta Karya, dan Bina Konstruksi. Terapkan aturan seragam dan pertahankan Unor sebagai pembeda asal.
- Kandidat adalah PNS berjabatan fungsional dengan golongan III/a–III/d. Audit golongan kosong dan keluarkan dari pool. PPPK dalam cakupan dihitung hanya untuk eksisting asal.
- Ambil jenjang dari `JENJANG JABATAN`. Normalisasi `PELAKSANA TERAMPIL` menjadi `TERAMPIL` dan `PELAKSANA LANJUTAN (MAHIR)` menjadi `MAHIR`.
- Prioritas kategori adalah **JF PU Formasi**, **JF Non PU Formasi**, lalu **JF PU Non Formasi**. Cocokkan nomenklatur lengkap secara eksak setelah normalisasi kapitalisasi dan spasi. Keluarkan JF Non PU Non Formasi dan catat nomenklatur tak dikenal serta konflik bidang.
- Tetapkan satu layer untuk setiap kandidat. Layer 1 mencakup `BERTALENTA = YA` dengan predikat SKP apa pun. Layer 2 mencakup SKP Sangat Baik di luar Layer 1. Layer 3 mencakup SKP Baik dengan sekurangnya satu jenis sertifikat di luar Layer 1 dan 2. Pertahankan kandidat Layer 1 dengan SKP tidak tersedia dan beri penanda konfirmasi.
- Hitung satu sertifikat per jenis tercatat dari PNT, SNT, BNT, dan PBJ. Abaikan nilai kosong dan placeholder sesuai konfigurasi.
- Urutkan kandidat berdasarkan kategori, layer, jumlah sertifikat terbanyak khusus Layer 3, usia termuda, nama A–Z, dan NIP teks. Audit atribut pengurutan yang kosong atau tidak dikenal. Usia adalah kunci urutan administratif.
- Pertahankan kandidat berjabatan rangkap perbendaharaan dan beri penanda berdasarkan informasi eksplisit pada sumber.

## Wilayah dan dua formasi khusus DKI Jakarta

- Gunakan wilayah pada sheet `BALAI`. Petakan Sulawesi Utara dan Gorontalo ke `SULAWESI UTARA - GORONTALO`.
- Simpan Balai dan wilayah asal secara terpisah dari wilayah dan Balai penugasan BPPS.
- Kedua nomenklatur berikut memiliki cakupan formasi hanya untuk tujuan DKI Jakarta. Pemenuhan hanya menuju BPPS pada wilayah asal kandidat. Pakai kategori Non Formasi bagi JF PU dengan nomenklatur khusus yang wilayah asalnya di luar cakupan, disertai catatan audit.
  - ANALIS PEMBIAYAAN INFRASTRUKTUR PEKERJAAN UMUM DAN PERUMAHAN AHLI MUDA
  - ANALIS PEMBIAYAAN INFRASTRUKTUR PEKERJAAN UMUM DAN PERUMAHAN AHLI PERTAMA

## Eksisting, threshold, dan sisa GAP

- Eksisting asal adalah jumlah NIP unik PNS dan PPPK berjabatan fungsional dalam cakupan per kelompok Unor, Balai asal, nomenklatur lengkap, dan jenjang. Hitung sebelum menyaring kandidat menurut golongan, SKP, Bertalenta, atau sertifikat.
- Hitung `Threshold = FLOOR(0,50 × Eksisting asal)` dan `Potensi = MIN(Threshold, Kandidat PNS)` per kelompok dan skenario.
- Hitung GAP awal sebagai `MAX(0, Kebutuhan - EKSITING KAMUS)` per wilayah dan jenis JF. Kurangi GAP dan potensi asal hanya untuk kandidat yang terambil. JF PU memakai GAP JF PU dan JF Non PU memakai GAP JF Non PU di wilayah asal terpetakan.
- Gunakan satu kapasitas kelompok asal secara bersama bila kandidatnya tercatat pada beberapa wilayah. Satu NIP dapat terambil paling banyak sekali per skenario. Alokasi proporsional dan perlakuan khusus antar-Unor dilarang.
- Jalankan skenario seluruh jenjang dan Ahli Pertama/Terampil secara independen. Gunakan kebutuhan, bezetting, GAP awal, dan threshold yang sama. Pembatasan jenjang hanya berlaku pada kandidat skenario terbatas.

## Reproduksibilitas dan privasi

- Gunakan Python, Pandas, Openpyxl, dan Matplotlib dalam environment `bpps-talent`. Gunakan Markdown berbahasa Indonesia dan kode sederhana dengan jalur relatif.
- Gunakan `config.yaml` untuk pengaturan run. Kode produksi menghitung jumlah dari data aktual. Pertahankan NIP sebagai string, nilai asli sumber, dan jejak baris. Validasi skema, error Excel pada kolom yang dipakai, duplikasi NIP, kardinalitas penggabungan, rekonsiliasi jumlah, kategori yang saling lepas, aturan wilayah, pengurutan, dan batas pengambilan.
- Tandai data hilang dan dokumentasikan alasan eksklusi. Audit padanan jenjang, wilayah, dan klasifikasi yang tidak dikenali.
- Pertahankan data sumber dan keluaran sebelumnya di penyimpanan internal. Simpan setiap run baru di jalur terpisah. Pisahkan akses keluaran agregat dan keluaran beridentitas. Jalankan pemeriksaan privasi sebelum membagikan artefak. Gunakan data sintetis untuk tes dan hasil agregat untuk komunikasi.
- Jangan mengirim data mentah atau identitas pegawai ke layanan eksternal tanpa izin.
