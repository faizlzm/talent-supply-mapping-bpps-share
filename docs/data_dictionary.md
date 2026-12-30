# Panduan Kolom Talent Supply Mapping BPPS

Panduan ini berlaku untuk workbook kedua skenario. Header Rekap BPPS ditulis sebagai indikator / kelompok / Unor bila tersedia.

## Rekap BPPS

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Wilayah BPPS | Wilayah analisis BPPS atau label TOTAL. | Wilayah pada KAMUS, sheet BALAI. | Teks | — | Wajib terisi. |
| Kebutuhan / JF PU | Jumlah kebutuhan BPPS di wilayah dan bidang terkait. | KAMUS, sheet BALAI, bagian Kebutuhan. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Kebutuhan / Non JF PU | Jumlah kebutuhan BPPS di wilayah dan bidang terkait. | KAMUS, sheet BALAI, bagian Kebutuhan. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Bezetting / JF PU | Jumlah pengisi formasi BPPS yang tercatat. | KAMUS, sheet BALAI, bagian EKSITING. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Bezetting / Non JF PU | Jumlah pengisi formasi BPPS yang tercatat. | KAMUS, sheet BALAI, bagian EKSITING. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| GAP Awal / JF PU | Kebutuhan BPPS yang belum terpenuhi sebelum simulasi. | MAX(0, Kebutuhan − Bezetting). | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| GAP Awal / Non JF PU | Kebutuhan BPPS yang belum terpenuhi sebelum simulasi. | MAX(0, Kebutuhan − Bezetting). | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Formasi / SDA | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Formasi / BM | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Formasi / CK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Formasi / BK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Formasi / TOTAL | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. Jumlahkan SDA, BM, CK, dan BK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Non Formasi / SDA | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Non Formasi / BM | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Non Formasi / CK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Non Formasi / BK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF PU Non Formasi / TOTAL | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. Jumlahkan SDA, BM, CK, dan BK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF Non PU Formasi / SDA | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF Non PU Formasi / BM | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF Non PU Formasi / CK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF Non PU Formasi / BK | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Potensi / JF Non PU Formasi / TOTAL | Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal. | Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP. Jumlahkan SDA, BM, CK, dan BK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / JF PU / SDA | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / JF PU / BM | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / JF PU / CK | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / JF PU / BK | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / JF PU / TOTAL | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. Jumlahkan SDA, BM, CK, dan BK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / Non JF PU / SDA | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / Non JF PU / BM | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / Non JF PU / CK | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / Non JF PU / BK | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Diambil / Non JF PU / TOTAL | Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal. | Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait. Jumlahkan SDA, BM, CK, dan BK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Sisa GAP / JF PU | Kebutuhan BPPS yang masih belum terpenuhi setelah simulasi. | GAP Awal − Diambil. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Sisa GAP / Non JF PU | Kebutuhan BPPS yang masih belum terpenuhi setelah simulasi. | GAP Awal − Diambil. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Potensi per Unor

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Unor Asal | Unit organisasi asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Total Eksisting Balai Asal | Jumlah PNS dan PPPK dalam cakupan eksisting asal. | Eksisting PNS + Eksisting PPPK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Batas Pengambilan (50%) | Batas per kelompok sebelum mempertimbangkan kandidat dan GAP. | Bulatkan ke bawah proporsi konfigurasi × Total Eksisting Balai Asal pada setiap kelompok, lalu jumlahkan untuk rekap. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Jumlah Kandidat | Jumlah PNS unik yang memenuhi syarat pada skenario. | Hitung baris audit dengan Urutan Prioritas. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Maksimal Potensi | Kapasitas asal yang dapat dipenuhi oleh kandidat skenario sebelum mempertimbangkan GAP. | MIN(Batas Pengambilan, Jumlah Kandidat) per kelompok asal. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Pengambilan per Unor

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Unor Asal | Unit organisasi asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Maksimal Potensi | Kapasitas asal yang dapat dipenuhi oleh kandidat skenario sebelum mempertimbangkan GAP. | MIN(Batas Pengambilan, Jumlah Kandidat) per kelompok asal. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Jumlah Diambil | Jumlah PNS yang terpilih pada skenario. | Hitung hasil seleksi pada Nama-nama. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Batas Pengambilan Balai Asal

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Unor Asal | Unit organisasi asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Balai Asal | Balai atau satuan kerja asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Nama Jabatan | Nama lengkap jabatan fungsional, termasuk jenjang yang tertulis. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Jenjang JF | Jenjang jabatan fungsional setelah normalisasi. | Kolom JENJANG JABATAN dan padanan di konfigurasi. | Teks | — | Kosong bila jenjang tidak tersedia. |
| Eksisting PNS | Jumlah PNS berjabatan fungsional dalam kelompok asal. | Hitung NIP unik PNS dalam cakupan eksisting. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Eksisting PPPK | Jumlah PPPK berjabatan fungsional dalam kelompok asal. | Hitung NIP unik PPPK dalam cakupan eksisting. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Total Eksisting Balai Asal | Jumlah PNS dan PPPK dalam cakupan eksisting asal. | Eksisting PNS + Eksisting PPPK. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Batas Pengambilan (50%) | Batas per kelompok sebelum mempertimbangkan kandidat dan GAP. | Bulatkan ke bawah proporsi konfigurasi × Total Eksisting Balai Asal pada setiap kelompok, lalu jumlahkan untuk rekap. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Jumlah Kandidat | Jumlah PNS unik yang memenuhi syarat pada skenario. | Hitung baris audit dengan Urutan Prioritas. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Maksimal Potensi | Kapasitas asal yang dapat dipenuhi oleh kandidat skenario sebelum mempertimbangkan GAP. | MIN(Batas Pengambilan, Jumlah Kandidat) per kelompok asal. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Jumlah Diambil | Jumlah PNS yang terpilih pada skenario. | Hitung hasil seleksi pada Nama-nama. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Sisa Potensi | Potensi asal yang belum digunakan. | Maksimal Potensi − Jumlah Diambil. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Jumlah Perjabatan

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Nomor | Nomor urut wilayah tujuan atau penanda TOTAL. | Urutan wilayah pada sheet. | Bilangan bulat atau label TOTAL | Urutan | Kosong pada lanjutan sel gabungan. |
| Wilayah BPPS Tujuan | Wilayah tujuan pengambilan. | Nama-nama. | Teks | — | Kosong pada lanjutan sel gabungan dan pada total keseluruhan. |
| Unor Asal | Unit organisasi asal pegawai yang terambil. | Nama-nama. | Teks | — | Kosong pada lanjutan sel gabungan dan pada total keseluruhan. |
| Balai Asal | Balai asal pegawai yang terambil. | Nama-nama. | Teks | — | Kosong pada lanjutan sel gabungan dan pada total keseluruhan. |
| Subtotal Balai Asal | Jumlah terambil per wilayah, Unor, dan Balai asal. | Jumlah Diambil pada kelompok wilayah dan Balai. Pada TOTAL berisi jumlah seluruhnya. | Bilangan bulat | Orang | Kosong pada lanjutan sel gabungan. |
| Nama Jabatan | Nama jabatan fungsional yang terambil. | Nama-nama. | Teks | — | Kosong pada baris TOTAL. |
| Jumlah Diambil | Jumlah PNS yang terpilih pada skenario. | Hitung hasil seleksi pada Nama-nama. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Nama-nama

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Nomor | Nomor urut baris hasil. | Urutan pengambilan. | Bilangan bulat | Urutan | Wajib terisi, termasuk nol. |
| Nama Lengkap | Nama lengkap pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| NIP | Nomor Induk Pegawai dengan 18 digit. | Workbook pegawai, sheet Terpilih | Teks 18 digit | Identitas | Wajib terisi. |
| Pangkat | Pangkat pegawai sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Golongan | Golongan kepegawaian sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila golongan tidak tercatat. |
| Tanggal Mulai Terhitung | Tanggal mulai terhitung sesuai kolom TMT sumber. | Workbook pegawai, sheet Terpilih | Tanggal atau teks sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Nama Jabatan | Nama lengkap jabatan fungsional, termasuk jenjang yang tertulis. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Jenjang JF | Jenjang jabatan fungsional setelah normalisasi. | Kolom JENJANG JABATAN dan padanan di konfigurasi. | Teks | — | Kosong bila jenjang tidak tersedia. |
| Unor Asal | Unit organisasi asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Balai Asal | Balai atau satuan kerja asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Provinsi Asal | Provinsi asal sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Bidang JF | Klasifikasi JF PU atau JF Non PU. | Padanan nama jabatan pada klasifikasi_jf.csv. | Teks | — | Kosong bila padanan tidak tersedia. |
| Predikat SKP | Bagian predikat dari nilai SKP tahun lalu. | Bagian pertama SKP Tahun Lalu sebelum pemisah. | Teks | — | Kosong bila sumber tidak memuat predikat. |
| Wilayah BPPS Tujuan | Wilayah BPPS yang dipakai sebagai tujuan simulasi. | Pemetaan Provinsi Asal ke wilayah pada sheet BALAI dan alias konfigurasi. | Teks | — | Kosong bila provinsi tidak tercatat. Wilayah tanpa padanan ditampilkan untuk pemeriksaan. |
| Balai BPPS Tujuan | Nama Balai BPPS tujuan penugasan. | Snapshot pegawai dan KAMUS tidak menetapkan nama Balai tujuan per kandidat. | Teks | — | Selalu kosong pada run ini karena data tujuan hanya tersedia pada tingkat wilayah. |
| PNT | Nilai sertifikat PNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| SNT | Nilai sertifikat SNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| BNT | Nilai sertifikat BNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| PBJ | Nilai sertifikat PBJ sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Jumlah Sertifikat | Jumlah jenis sertifikat tercatat, dari 0 sampai 4. | Hitung jenis PNT, SNT, BNT, dan PBJ yang berisi nilai selain placeholder. | Bilangan bulat | Jenis | Wajib terisi, termasuk nol. |
| Usia | Usia pegawai yang digunakan untuk pengurutan administratif. | Workbook pegawai, sheet Terpilih | Bilangan bulat atau teks sumber | Tahun | Kosong bila usia tidak tercatat. |
| Layer Prioritas | Kelompok prioritas. 1 untuk Bertalenta YA, 2 untuk SKP Sangat Baik, 3 untuk SKP Baik dengan sertifikat. Layer diterapkan secara berurutan dan saling lepas. | Aturan layer yang telah divalidasi. | Bilangan bulat | Layer | Kosong pada audit bila tidak ada layer yang terpenuhi. |
| Indikasi Perbendaharaan | Penanda indikasi jabatan rangkap perbendaharaan. | Pencocokan pola terhadap Jabatan Rangkap. | Teks atau logika | — | Kosong pada Nama-nama bila indikasi tidak ditemukan. |
| Tahun Masuk | Tahun masuk pegawai sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Tahun atau teks sumber | Tahun | Kosong bila kolom atau nilai tidak tersedia pada sumber. |

## Audit Kandidat

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Baris Sumber | Nomor baris asal pegawai pada workbook. | Workbook pegawai, sheet Terpilih | Bilangan bulat | Baris | Wajib terisi, termasuk nol. |
| NIP | Nomor Induk Pegawai dengan 18 digit. | Workbook pegawai, sheet Terpilih | Teks 18 digit | Identitas | Wajib terisi. |
| Nama Lengkap | Nama lengkap pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Unor Asal | Unit organisasi asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Balai Asal | Balai atau satuan kerja asal pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Provinsi Asal | Provinsi asal sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Wilayah BPPS Tujuan | Wilayah BPPS yang dipakai sebagai tujuan simulasi. | Pemetaan Provinsi Asal ke wilayah pada sheet BALAI dan alias konfigurasi. | Teks | — | Kosong bila provinsi tidak tercatat. Wilayah tanpa padanan ditampilkan untuk pemeriksaan. |
| Nama Jabatan | Nama lengkap jabatan fungsional, termasuk jenjang yang tertulis. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Jenjang JF | Jenjang jabatan fungsional setelah normalisasi. | Kolom JENJANG JABATAN dan padanan di konfigurasi. | Teks | — | Kosong bila jenjang tidak tersedia. |
| Bidang JF | Klasifikasi JF PU atau JF Non PU. | Padanan nama jabatan pada klasifikasi_jf.csv. | Teks | — | Kosong bila padanan tidak tersedia. |
| Kategori Formasi JF | Kategori prioritas berdasarkan bidang dan status formasi. | Klasifikasi bidang, KAMUS sheet JF, dan ketentuan wilayah khusus. | Teks | — | Kosong bila kategori tidak dapat ditetapkan atau JF Non PU Non Formasi. |
| Wilayah Formasi Khusus | Wilayah yang membatasi status formasi jabatan tertentu. | Catatan formasi pada KAMUS, sheet JF. | Teks | — | Kosong bila tidak ada pembatasan khusus. |
| Golongan | Golongan kepegawaian sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila golongan tidak tercatat. |
| Predikat SKP | Bagian predikat dari nilai SKP tahun lalu. | Bagian pertama SKP Tahun Lalu sebelum pemisah. | Teks | — | Kosong bila sumber tidak memuat predikat. |
| Status Bertalenta | Label Bertalenta sesuai sumber pegawai. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Usia | Usia pegawai yang digunakan untuk pengurutan administratif. | Workbook pegawai, sheet Terpilih | Bilangan bulat atau teks sumber | Tahun | Kosong bila usia tidak tercatat. |
| Status Pegawai | Status kepegawaian, seperti PNS atau PPPK. | Workbook pegawai, sheet Terpilih | Teks | — | Wajib terisi. |
| Dalam Cakupan Eksisting | Penanda bahwa pegawai termasuk denominator Balai asal. | Status, jenis jabatan, Unor dan awalan unit kerja sesuai aturan. | Logika | — | Wajib terisi. |
| Wilayah Asal | Wilayah analisis asal setelah pemetaan provinsi. | Provinsi Asal dan alias wilayah di konfigurasi. | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Jenjang JF Sumber | Jenjang sebelum penerapan padanan. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| SKP Tahun Lalu | Isi kolom SKP tahun lalu sebelum pemisahan predikat. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| PNT | Nilai sertifikat PNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| SNT | Nilai sertifikat SNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| BNT | Nilai sertifikat BNT sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| PBJ | Nilai sertifikat PBJ sebagaimana tercatat. | Workbook pegawai, sheet Terpilih | Nilai sumber | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Jumlah Sertifikat | Jumlah jenis sertifikat tercatat, dari 0 sampai 4. | Hitung jenis PNT, SNT, BNT, dan PBJ yang berisi nilai selain placeholder. | Bilangan bulat | Jenis | Wajib terisi, termasuk nol. |
| Layer Prioritas | Kelompok prioritas. 1 untuk Bertalenta YA, 2 untuk SKP Sangat Baik, 3 untuk SKP Baik dengan sertifikat. Layer diterapkan secara berurutan dan saling lepas. | Aturan layer yang telah divalidasi. | Bilangan bulat | Layer | Kosong pada audit bila tidak ada layer yang terpenuhi. |
| Perlu Konfirmasi SKP | Penanda Layer 1 dengan predikat SKP tidak tersedia. | Layer Prioritas dan Predikat SKP. | Logika | — | Wajib terisi. |
| Jabatan Rangkap | Keterangan jabatan rangkap pada snapshot. | Workbook pegawai, sheet Terpilih | Teks | — | Kosong bila kolom atau nilai tidak tersedia pada sumber. |
| Indikasi Perbendaharaan | Penanda indikasi jabatan rangkap perbendaharaan. | Pencocokan pola terhadap Jabatan Rangkap. | Teks atau logika | — | Kosong pada Nama-nama bila indikasi tidak ditemukan. |
| Catatan Pemetaan | Catatan padanan bidang, formasi, atau wilayah khusus. | Hasil pemeriksaan klasifikasi dan formasi. | Teks | — | Kosong bila tidak ada catatan pemetaan. |
| Alasan Tidak Lolos Penyaringan | Alasan pertama pegawai tidak memenuhi penyaringan umum. | Urutan aturan penyaringan kandidat. | Teks | — | Kosong bila lolos penyaringan umum. |
| Urutan Prioritas | Posisi kandidat dalam urutan seleksi skenario. | Kategori, layer, sertifikat khusus Layer 3, usia, nama dan NIP. | Bilangan bulat | Urutan | Kosong bila pegawai berada di luar pool skenario. |
| Status Seleksi | Diambil, Tidak Diambil, atau Di Luar Pool Kandidat. | Keputusan akhir dan keanggotaan pool skenario. | Teks | — | Wajib terisi. |
| Alasan Tidak Diambil | Alasan eksklusi atau alasan kapasitas dan GAP. | Keputusan akhir seleksi. | Teks | — | Kosong bila pegawai diambil. |

## Rekap Layer

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Layer Prioritas | Kelompok prioritas. 1 untuk Bertalenta YA, 2 untuk SKP Sangat Baik, 3 untuk SKP Baik dengan sertifikat. Layer diterapkan secara berurutan dan saling lepas. | Aturan layer yang telah divalidasi. | Bilangan bulat atau label TOTAL | Layer | Wajib terisi. |
| Bidang JF | JF PU, JF Non PU, atau TOTAL untuk gabungan keduanya. | Bidang JF kandidat dan hasil seleksi. | Teks | — | Wajib terisi. |
| Jumlah Kandidat | Jumlah PNS unik yang memenuhi syarat pada skenario. | Hitung baris audit dengan Urutan Prioritas. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Maksimal Potensi | Kapasitas asal yang dapat dipenuhi oleh kandidat skenario sebelum mempertimbangkan GAP. | Untuk setiap kelompok asal, ambil kandidat pertama menurut Urutan Prioritas hingga Maksimal Potensi kelompok, sebelum GAP. Lalu hitung menurut layer dan bidang. Distribusi pengambilan dapat berbeda karena GAP. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |
| Jumlah Diambil | Jumlah PNS yang terpilih pada skenario. | Hitung hasil seleksi pada Nama-nama. | Bilangan bulat | Orang | Wajib terisi, termasuk nol. |

## Validasi

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Pemeriksaan atau Metrik | Nama pemeriksaan atau indikator agregat. | Validasi pipeline dan ringkasan run. | Teks | — | Wajib terisi. |
| Hasil | Status lulus atau nilai agregat indikator. | Validasi pipeline dan ringkasan run. | Teks atau bilangan bulat | Orang untuk indikator jumlah | Wajib terisi. |

## Panduan Kolom

| Nama Kolom | Definisi | Sumber Data atau Rumus | Tipe Data | Satuan | Penjelasan Nilai Kosong |
| --- | --- | --- | --- | --- | --- |
| Nama Sheet | Nama tab yang memuat kolom. | Skema keluaran workbook. | Teks | — | Wajib terisi. |
| Nama Kolom | Nama kolom tampilan. Header bertingkat ditulis sebagai indikator / kelompok / Unor bila tersedia. | Header workbook. | Teks | — | Wajib terisi. |
| Definisi | Arti informasi dalam kolom. | Kamus kolom. | Teks | — | Wajib terisi. |
| Sumber Data atau Rumus | Asal informasi atau cara menghitungnya. | Kamus kolom. | Teks | — | Wajib terisi. |
| Tipe Data | Jenis nilai yang ditampilkan. | Kamus kolom. | Teks | — | Wajib terisi. |
| Satuan | Satuan pengukuran atau tanda — bila tidak berlaku. | Kamus kolom. | Teks | — | Wajib terisi. |
| Penjelasan Nilai Kosong | Kapan sel dapat kosong atau nol. | Kamus kolom. | Teks | — | Wajib terisi. |
