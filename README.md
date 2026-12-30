# Talent Supply Mapping BPPS

BPPS perlu mengetahui berapa banyak kebutuhan pegawai yang dapat dipenuhi dari Balai Kementerian PU per wilayah dan bidang jabatan fungsional (JF). Pipeline ini memetakan kandidat PNS dan menyimulasikan pengambilan dengan mempertimbangkan kapasitas Balai asal serta GAP BPPS. Hasilnya mendukung peninjauan administratif. Keputusan penempatan dan mutasi resmi berada di luar simulasi.

## Alur data

```mermaid
flowchart TD
    A["Snapshot PNS dan PPPK · Terpilih"] --> V["Validasi skema, NIP, wilayah, jenjang dan klasifikasi"]
    B["KAMUS · BALAI dan JF"] --> V
    C["Referensi bidang JF tanpa identitas"] --> V
    V --> E["Eksisting asal · PNS + PPPK pada JF Balai"]
    V --> F["Saring kandidat · PNS, JF Balai, golongan III/a–III/d"]
    V --> G["GAP awal · MAX(0, kebutuhan − bezetting KAMUS)"]
    E --> H["Threshold · bulatkan ke bawah 50% dari eksisting"]
    F --> R["Kategori formasi → layer → urutan prioritas"]
    H --> P["Potensi asal · nilai terkecil dari threshold dan jumlah kandidat"]
    R --> P
    P --> S["Simulasi · batasi pengambilan menurut kapasitas asal dan GAP wilayah serta bidang JF"]
    G --> S
    S --> J["Skenario A · Seluruh Jenjang"]
    S --> T["Skenario B · Ahli Pertama/Terampil"]
    J --> O["Dua workbook Excel, validasi antarsheet, dan ringkasan agregat"]
    T --> O
```

[Diagram PNG untuk pimpinan](docs/data_pipeline.png)

## Aturan bisnis

- Cakupan meliputi pegawai JF pada unit berawalan `BALAI` di Ditjen SDA, Bina Marga, Cipta Karya, dan Bina Konstruksi. Eksisting dihitung dari NIP unik PNS dan PPPK per Unor, Balai asal, nama jabatan lengkap, dan jenjang JF. PPPK hanya berkontribusi pada eksisting untuk perhitungan threshold.
- Kandidat pengambilan adalah PNS bergolongan III/a–III/d. Jenjang berasal dari kolom `JENJANG JABATAN` dengan padanan Pelaksana Terampil → Terampil dan Pelaksana Lanjutan (Mahir) → Mahir. Golongan kosong dikeluarkan dari pool dan tercatat di audit.
- Prioritas kategori adalah **JF PU Formasi**, **JF Non PU Formasi**, dan **JF PU Non Formasi**. Bidang JF ditentukan melalui referensi nomenklatur. Status formasi mengikuti KAMUS. JF Non PU Non Formasi berada di luar pool. Sulawesi Utara dan Gorontalo digabung. Dua formasi Analis Pembiayaan Infrastruktur Pekerjaan Umum dan Perumahan jenjang Ahli Muda dan Ahli Pertama berlaku untuk DKI Jakarta.
- Layer 1 mencakup kandidat Bertalenta YA dengan predikat SKP apa pun. Layer 2 mencakup kandidat lainnya dengan SKP Sangat Baik. Layer 3 mencakup kandidat lainnya dengan SKP Baik dan setidaknya satu jenis sertifikat PNT, SNT, BNT, atau PBJ. Nilai kosong dan placeholder diabaikan. Kandidat Layer 1 dengan SKP tidak tersedia diberi penanda konfirmasi.
- Kandidat diurutkan menurut kategori, layer, jumlah jenis sertifikat terbanyak khusus Layer 3, usia termuda, nama A–Z, lalu NIP teks. Indikasi rangkap perbendaharaan tercatat dalam audit.
- Threshold asal adalah `FLOOR(50% × Eksisting)`. Maksimal potensi asal adalah nilai terkecil antara threshold dan jumlah kandidat PNS. GAP awal adalah `MAX(0, Kebutuhan − Bezetting)` per wilayah dan bidang JF dari KAMUS. Kandidat hanya dapat mengisi GAP di wilayah asal terpetakan untuk bidang JF yang sesuai, dengan batas kapasitas kelompok asal dan satu pengambilan per NIP. Saldo kedua skenario dihitung secara independen tanpa kuota proporsional per Unor.

## Input dan struktur proyek

| Input | Persyaratan |
|---|---|
| `data/raw/pegawai-pns-dan-pppk-terpilih.xlsx` | Sheet `Terpilih` berisi data gabungan PNS dan PPPK. NIP harus unik dan disimpan sebagai teks 18 digit. Kolom wajib, nama header, dan posisi header tercantum pada `sources.pegawai` dalam konfigurasi. Pangkat, TMT, dan Tahun Masuk bersifat opsional. |
| `data/raw/KAMUS.xlsx` | Sheet `BALAI` berisi wilayah unik serta kebutuhan dan `EKSITING` berupa angka bulat nonnegatif per bidang JF. Sheet `JF` berisi nama jabatan formasi dan catatan wilayah khusus. |
| [klasifikasi_jf.csv](klasifikasi_jf.csv) | Referensi tanpa identitas untuk memetakan nama jabatan lengkap ke JF PU atau JF Non PU. Padanan harus unik setelah normalisasi kapitalisasi dan spasi. |

Format workbook dibuat dari kode dan skema kolom. Paket ini menyertakan referensi klasifikasi. Untuk menjalankan snapshot aktual, tempatkan workbook pegawai dan KAMUS yang diperoleh melalui akses berwenang di `data/raw/`. Pengujian sintetis membuat workbook sumbernya sendiri.

| Lokasi | Isi |
|---|---|
| `main.py`, `config.yaml` | Perintah untuk menjalankan pipeline, sumber, aturan, dan skenario. |
| `src/` | Pembacaan sumber, pemetaan kandidat, kapasitas asal, seleksi, pembuatan dan validasi Excel. |
| `tests/` | Pengujian sintetis, format workbook, dan regresi snapshot. |
| `docs/` | Data Dictionary, diagram PNG, dan kode untuk merender ulang diagram. |
| `data/raw/`, `outputs/pipeline/` | Penyimpanan lokal untuk input dan run baru. |

## Instalasi dan cara menjalankan

Dari akar proyek, gunakan Python 3.11 atau lebih baru dalam environment `bpps-talent`. Jika environment belum tersedia, buat dengan `conda create -n bpps-talent python=3.11`.

```bash
conda activate bpps-talent
python -m pip install -r requirements.txt
python main.py --config config.yaml
```

Setiap run mendapat direktori baru di `outputs/pipeline/<periode>/<run>/`. Buka `ringkasan_proses.json` untuk metrik agregat, checksum input, dan status validasi. Kedua workbook disimpan pada subfolder `internal/`.

Untuk snapshot baru, simpan kedua workbook sumber secara lokal lalu sesuaikan `period`, jalur, sheet, dan pemetaan header dalam [config.yaml](config.yaml). Periksa nama jabatan baru terhadap referensi klasifikasi sebelum memperbarui padanan. Jalankan pipeline, tinjau alasan eksklusi dan pemetaan pada audit, lalu bandingkan hasil dengan benchmark yang sesuai dengan snapshot. Bezetting KAMUS berbentuk agregat sehingga pemeriksaan NIP pegawai yang sudah ditempatkan memerlukan daftar identitas bezetting aktual yang terpisah.

## Workbook hasil

`Talent_Supply_BPPS_Semua_Jenjang.xlsx` memuat skenario semua jenjang. `Talent_Supply_BPPS_Pertama_Terampil.xlsx` membatasi pool pada Ahli Pertama dan Terampil. Keduanya memakai kebutuhan, bezetting, GAP awal, dan threshold asal yang sama.

| Sheet | Isi |
|---|---|
| Rekap BPPS | Kebutuhan, bezetting, GAP awal, potensi, pengambilan, dan sisa GAP per wilayah. Potensi dirinci menurut kategori formasi dan Unor. Pengambilan dirinci menurut bidang JF dan Unor. Header tiga tingkat mencakup SDA, BM, CK, BK, dan TOTAL pada kelompok terkait. |
| Potensi per Unor | Eksisting, batas pengambilan, jumlah kandidat, dan maksimal potensi per Unor asal. |
| Pengambilan per Unor | Maksimal potensi dan pengambilan aktual per Unor asal. |
| Batas Pengambilan Balai Asal | Eksisting PNS dan PPPK, threshold, kandidat, potensi, pengambilan, serta sisa potensi per kelompok asal. |
| Jumlah Perjabatan | Ringkasan hasil pengambilan per wilayah tujuan, Unor, Balai asal, dan jabatan. |
| Nama-nama | Rincian pegawai terambil sesuai urutan seleksi. Akses internal saja. |
| Audit Kandidat | Jejak baris sumber dan alasan penyaringan atau keputusan setiap pegawai. Akses internal saja. |
| Rekap Layer | Jumlah kandidat, maksimal potensi sebelum GAP, dan pengambilan per layer dan bidang JF. |
| Validasi | Status pemeriksaan pipeline dan metrik agregat skenario. |
| Panduan Kolom | Definisi, sumber atau rumus, tipe, satuan, dan makna nilai kosong. Menggunakan referensi yang sama dengan [Data Dictionary](docs/data_dictionary.md). |

Pelaporan potensi mengambil kandidat berperingkat teratas hingga batas potensi setiap kelompok asal sebelum GAP diterapkan. Kapasitas tiap kelompok dihitung sekali. Distribusi pengambilan aktual dapat berbeda menurut saldo GAP tujuan.

## Hasil snapshot 29 Desember 2026

Snapshot berisi **14.927 pegawai**, terdiri dari **6.639 PNS** dan **8.288 PPPK**. Eksisting JF Balai berjumlah **12.454**. Kebutuhan BPPS **3.731**, bezetting **889**, dan GAP awal **2.842**.

| Skenario | Kandidat | Maksimal potensi | Diambil | Sisa GAP | Diambil Layer 1 / 2 / 3 |
|---|---:|---:|---:|---:|---:|
| Seluruh Jenjang | 2.371 | 1.843 | 1.363 | 1.479 | 257 / 997 / 109 |
| Ahli Pertama/Terampil | 1.274 | 1.211 | 1.040 | 1.802 | 61 / 892 / 87 |

Lihat [ringkasan validasi agregat](docs/validasi_agregat.md) untuk hasil pengujian publikasi dan keterbatasan interpretasi.

## Pengujian dan pemeliharaan dokumentasi

```bash
python -m pytest tests/ -q
python -m src.output_schema
python docs/render_pipeline.py
```

Pengujian mencakup integritas sumber dan NIP, aturan kandidat, kedua skenario, rekonsiliasi Excel, serta privasi format kosong yang dibangun dari kode. Tanpa sumber internal, uji sintetis tetap berjalan dan satu uji regresi snapshot dilewati. Dengan kedua workbook sumber di jalur konfigurasi, uji regresi berjalan jika checksum cocok. Perintah kedua membuat ulang Data Dictionary dari skema yang dipakai workbook. Perintah ketiga merender ulang diagram PNG.

## Privasi data

Simpan workbook sumber dan hasil Excel internal pada penyimpanan berakses terbatas. Workbook utuh memuat sheet beridentitas meskipun sebagian tab berisi agregat. Untuk publikasi, gunakan dokumentasi, diagram, kode, tes sintetis, referensi klasifikasi tanpa identitas, dan agregat yang sudah ditinjau. Periksa status pelacakan Git dan riwayat repositori sebelum publikasi. Simpan input dan hasil beridentitas di luar paket yang dibagikan.
