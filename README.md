# Talent Supply Mapping BPPS Revisi 2

## 1. Project Overview

Pipeline ini memetakan pasokan talenta dari Balai Kementerian PU dan menyimulasikan pemenuhan kekurangan pegawai (GAP) BPPS. Hasilnya mendukung peninjauan administratif. Keputusan resmi penempatan dan mutasi berada di luar pipeline.

Satu eksekusi menghasilkan simulasi **seluruh jenjang** dan **Ahli Pertama/Terampil** dari tiga workbook Excel yang disediakan secara lokal. Ketentuan proyek tercantum di [AGENTS.md](AGENTS.md).

## 2. Business Rules

1. **Cakupan dan kelayakan.** Pool mencakup PNS berjabatan fungsional pada unit kerja berawalan `BALAI` di Ditjen SDA, Bina Marga, Cipta Karya, dan Bina Konstruksi. Kandidat harus bergolongan III/a–III/d, berpredikat SKP Sangat Baik, dan memiliki wilayah, jenjang, jenis JF, serta atribut ranking yang valid. Golongan kosong dan atribut ranking yang tidak valid dicatat dalam audit dan dikeluarkan dari pool. Pipeline menyaring berdasarkan predikat SKP. Kelengkapan SKP dan pengiriman ke BKN bersifat informatif. Rangkap perbendaharaan tetap boleh masuk pool dan ditandai berdasarkan teks sumber.
2. **Formasi dan prioritas.** Nomenklatur lengkap beserta jenjang dicocokkan persis setelah normalisasi kapitalisasi dan spasi. Urutan kategori adalah **JF PU Formasi → JF Non PU Formasi → JF PU Non Formasi**. JF Non PU Non Formasi dan konflik jenis JF dikeluarkan dari pool. Nomenklatur tanpa padanan dicatat dalam audit. JF PU tanpa padanan dapat masuk kategori Non Formasi jika memenuhi syarat lain. Padanan akhiran `PELAKSANA LANJUTAN` menjadi `MAHIR` berlaku dalam penentuan jenjang. Dalam tiap kategori, urutannya adalah `BERTALENTA = YA` sebelum `TIDAK`, usia termuda, nama A–Z, lalu NIP teks sebagai pembeda terakhir. Usia berfungsi sebagai kunci urutan administratif.
3. **Wilayah.** Tujuan BPPS mengikuti wilayah asal yang dipetakan lewat KAMUS. Sulawesi Utara dan Gorontalo digabung sebagai `SULAWESI UTARA - GORONTALO`. Formasi **Analis Pembiayaan Infrastruktur Pekerjaan Umum dan Perumahan Ahli Muda** dan **Ahli Pertama** berlaku hanya untuk DKI Jakarta sesuai catatan pada sheet `JF`. Di luar DKI Jakarta, kedua nomenklatur masuk kategori JF PU Non Formasi bila jenis JF sesuai, dengan catatan audit. Atribut Balai dan provinsi asal dicatat terpisah dari wilayah dan Balai tujuan.
4. **Eksisting dan kapasitas asal.** Eksisting awal menghitung PNS berjabatan fungsional sebelum filter golongan, SKP, dan ranking. Kelompoknya terdiri atas Unor asal, Balai asal, nomenklatur lengkap, dan jenjang. Pegawai yang cocok dengan Rev1 dikeluarkan dari eksisting aktif dan pool tambahan. Per kelompok, `threshold = FLOOR(0,50 × eksisting aktif)` dan `maksimal potensi = MIN(threshold, jumlah kandidat skenario)`. Kandidat lintas wilayah dalam satu kelompok memakai kapasitas asal yang sama.
5. **Bezetting dan pemenuhan GAP.** Bezetting aktual dihitung dari NIP unik Rev1 berdasarkan provinsi penugasan yang dipetakan dan jenis JF. Baris dengan Balai Penugasan kosong tetap dihitung bila wilayah dan jenis JF valid. Pada tiap kombinasi wilayah dan jenis JF, `GAP awal = MAX(0, kebutuhan BPPS − bezetting Rev1)`. Kandidat diproses dalam satu urutan untuk semua Unor dan hanya dapat diambil sekali per skenario, selama kapasitas asal dan sisa GAP wilayah serta jenis JF yang sesuai masih tersedia. Pipeline menerapkan aturan seragam untuk semua Unor tanpa alokasi proporsional.
6. **Skenario independen.** Keduanya memakai kebutuhan, bezetting, GAP awal, dan threshold yang sama, dengan saldo kapasitas dan GAP terpisah. Pembatasan Ahli Pertama/Terampil hanya menyaring kandidat skenario tersebut.

## 3. Data Pipeline Architecture

```mermaid
flowchart TD
    C["config.yaml"] --> I["Baca Excel, validasi skema dan hitung checksum"]
    P["Workbook pegawai"] --> I
    K["KAMUS"] --> I
    R["Rev1"] --> I
    I --> M["Petakan wilayah dan formasi, saring kandidat"]
    M --> A["Hitung eksisting aktif dan threshold asal"]
    I --> G["Hitung bezetting dan GAP awal per wilayah dan jenis JF"]
    M --> S["Pool kandidat per skenario"]
    A --> S
    G --> S
    S --> X["Seluruh jenjang"]
    S --> Y["Ahli Pertama / Terampil"]
    X --> V["Urutkan, alokasikan, dan validasi setiap skenario"]
    Y --> V
    V --> W["Tulis dan baca ulang workbook setiap skenario"]
    W --> O["Simpan workbook internal dan ringkasan_proses.json"]
```

## 4. Project Structure

| Berkas atau direktori | Fungsi |
|---|---|
| [AGENTS.md](AGENTS.md) | Ketentuan bisnis, validasi, dan privasi proyek. |
| [config.yaml](config.yaml) | Snapshot, pemetaan sumber, aturan, skenario, dan pengaturan keluaran. |
| [requirements.txt](requirements.txt) | Dependensi Python untuk pipeline, pengujian, dan pelaporan. |
| [main.py](main.py) | CLI yang mengorkestrasi pembacaan, dua simulasi, validasi, dan penyimpanan run. |
| [src/\_\_init\_\_.py](src/__init__.py) | Penanda paket modul pipeline. |
| [src/sources.py](src/sources.py) | Memuat konfigurasi, memvalidasi skema Excel dan NIP, serta menghitung checksum. |
| [src/talent.py](src/talent.py) | Memetakan wilayah, formasi, dan jenjang serta menyaring kandidat dan mencatat alasan eksklusi. |
| [src/capacity.py](src/capacity.py) | Menghitung eksisting, threshold asal, bezetting, dan GAP awal. |
| [src/fulfillment.py](src/fulfillment.py) | Memeringkat kandidat, menjalankan pengambilan, dan memvalidasi batas skenario. |
| [src/reporting.py](src/reporting.py) | Menulis workbook skenario dan membacanya kembali untuk rekonsiliasi. |
| [src/verification.py](src/verification.py) | Menghitung ulang metrik dari workbook dan memeriksa format, saldo, serta konsistensi antar-sheet. |
| [src/final_reporting.py](src/final_reporting.py) | Membuat laporan validasi, laporan analisis, presentasi, dan diagram agregat untuk validasi akhir. |
| [tests/](tests/) | Fixture sintetis di `conftest.py`, uji skema di `test_sources.py`, uji aturan bisnis di `test_business.py`, serta uji integrasi dan regresi di `test_pipeline.py`. |

## 5. Installation & Quick Start

Siapkan Git dan Conda, lalu jalankan dari terminal.

```bash
git clone https://github.com/faizlzm/talent-supply-mapping-bpps-share.git
cd talent-supply-mapping-bpps-share
conda create -n bpps-talent python=3.12
conda activate bpps-talent
python -m pip install -r requirements.txt
mkdir -p data/raw
```

1. Salin tiga workbook dari penyimpanan berakses terbatas ke `data/raw/`.
2. Buka [config.yaml](config.yaml) dan cocokkan ketiga nilai `sources.*.path`, nama sheet, header, dan pemetaan kolom dengan workbook yang tersedia.
3. Jalankan pipeline dan pengujian dari akar repository.

```bash
python main.py --config config.yaml
python -m pytest tests/ -q
```

Buka `ringkasan_proses.json` dan dua workbook skenario di direktori run yang dicetak CLI, di bawah `outputs/pipeline/<periode>/<run>/`. Langkah pembuatan laporan final tersedia di bagian Running the Pipeline. Uji sintetis dapat dijalankan segera setelah instalasi, sebelum workbook lokal disiapkan.

## 6. Input Dataset Requirements

| Sumber di konfigurasi | Sheet dan persyaratan |
|---|---|
| `sources.pegawai` | `Terpilih`, header baris 1 secara default. Menyediakan identitas, status, golongan, nomenklatur lengkap, jenis dan kategori jabatan, Unor, Balai, provinsi asal, SKP, usia, Bertalenta, dan jabatan rangkap. Gunakan `columns` untuk daftar wajib dan `optional_columns` untuk atribut pelengkap. |
| `sources.kamus` | `JF` memakai kolom A untuk JF PU, B untuk catatan wilayah formasi khusus, dan D untuk JF Non PU. `BALAI` memakai dua baris header dengan wilayah di A dan kebutuhan JF PU serta JF Non PU di B dan C. Wilayah dan nomenklatur harus unik pada daftar masing-masing. Kebutuhan harus berupa bilangan bulat nonnegatif. Kolom eksisting historis berada di luar perhitungan bezetting. |
| `sources.bezetting_bpps` | `Nama-nama` menjadi sumber bezetting aktual. Jenis JF dan provinsi penugasan harus dapat dipetakan. Rev1 juga menjadi template keluaran. Pertahankan kedua sheet hijau `Nama-nama` dan `Jumlah Perjabatan`, termasuk susunan lengkap header pada baris 1 dan gaya template. Daftar header tersedia pada [uji integrasi](tests/test_pipeline.py). |

Pada workbook pegawai dan Rev1, simpan kolom NIP sebagai **teks 18 digit** yang unik pada masing-masing sumber. Isi kolom yang dipakai dengan nilai Excel yang terbaca dan bebas dari error Excel. Jika memakai formula, pastikan hasil terakhir tersimpan di workbook karena pembacaan memakai nilai yang tersimpan.

## 7. Configuration

Semua jalur relatif dihitung dari direktori yang memuat file konfigurasi.

| Kunci | Pengaturan |
|---|---|
| `version`, `environment`, `period` | Skema yang didukung adalah versi `1`. Gunakan environment `bpps-talent` dan label periode berisi huruf, angka, garis bawah, atau tanda hubung. |
| `sources` | Jalur tiga workbook, nama sheet, baris header, dan kolom. Workbook pegawai dan Rev1 memakai nama header. KAMUS memakai posisi kolom Excel dan memeriksa label yang ditentukan di `expected_headers`. |
| `rules` | Cakupan, label jenis JF, ranking, jenjang, alias wilayah, proporsi threshold, serta kunci asal dan tujuan. Pertahankan aturan baseline saat mengganti snapshot, kecuali ada perubahan kebijakan yang disetujui. |
| `scenarios` | `seluruh_jenjang` memakai `jenjang_kandidat: null`. `ahli_pertama_terampil` membatasi kandidat pada `AHLI PERTAMA` dan `TERAMPIL`. Nama workbook harus berbeda. |
| `outputs` | Akar hasil default `outputs/pipeline`, subdirektori `internal`, dan nama kedua sheet referensi Rev1. |

## 8. Running the Pipeline

Dari akar repository dengan environment aktif, jalankan `python main.py --config config.yaml`. Gunakan argumen `--config` untuk memilih konfigurasi snapshot. Setelah validasi lulus, CLI mencetak lokasi run dan metrik setiap skenario. Jika validasi gagal, lihat pesan terminal dan periksa input atau konfigurasi sebelum menjalankan ulang. Setiap run yang berhasil mendapat direktori baru.

### Laporan validasi akhir

Untuk mereproduksi artefak validasi akhir snapshot awal, gunakan dua direktori run yang memuat `ringkasan_proses.json`. Pelaporan memeriksa bahwa checksum ketiga sumber cocok dengan masing-masing run, hasil kedua run sama, dan seluruh tes pada JUnit lulus. Tetapkan `BPPS_RUN_TAHAP2` dan `BPPS_RUN_FINAL` ke jalur kedua direktori sebelum menjalankan perintah berikut.

```bash
python -m pytest tests/ -q --junitxml=/tmp/bpps-tests.xml
python -m src.final_reporting --config config.yaml \
  --tahap2 "$BPPS_RUN_TAHAP2" --run "$BPPS_RUN_FINAL" \
  --junit /tmp/bpps-tests.xml
```

## 9. Output Structure

Dengan pengaturan default, pipeline utama menghasilkan struktur berikut.

```text
outputs/pipeline/<periode>/<run>/
├── ringkasan_proses.json
└── internal/
    ├── Talent_Supply_BPPS_Semua_Jenjang.xlsx
    └── Talent_Supply_BPPS_Pertama_Terampil.xlsx
```

`ringkasan_proses.json` mencatat waktu UTC, checksum konfigurasi dan input, jalur sumber, metrik bersama dan per skenario, ringkasan alasan audit, serta hasil validasi. Kedua workbook memiliki delapan sheet yang sama.

| Sheet | Isi |
|---|---|
| `Rekap BPPS` | Kebutuhan, bezetting, GAP awal, pengambilan, dan sisa GAP per wilayah serta jenis JF. |
| `Potensi per Unor` | Eksisting aktif, threshold, jumlah kandidat, dan maksimal potensi per Unor asal. |
| `Pengambilan per Unor` | Maksimal potensi dan jumlah terambil per Unor asal. |
| `Threshold Balai Asal` | Eksisting awal, jumlah kecocokan Rev1, eksisting aktif, threshold, kandidat, potensi, pengambilan, dan sisa potensi per kelompok asal. |
| `Jumlah Perjabatan` | Rekap pengambilan menurut wilayah tujuan, Unor, Balai asal, dan jabatan dalam format Rev1. |
| `Nama-nama` | Daftar kandidat tambahan yang terambil dalam format Rev1. Balai tujuan diisi bila Rev1 memberi satu label Balai yang unik untuk wilayah tersebut. |
| `Audit Kandidat` | Jejak baris sumber, atribut asal, kecocokan Rev1, catatan pemetaan dan penyaringan, ranking, serta keputusan per pegawai. |
| `Validasi` | Pemeriksaan yang lulus dan metrik proses. |

Modul pelaporan akhir menghasilkan berkas berikut di jalur tetap. Eksekusi ulang dapat menimpa laporan dengan nama yang sama.

| Keluaran | Isi |
|---|---|
| `outputs/reports/Laporan_Validasi_dan_Unit_Testing_BPPS_Rev2.md` | Rekap JUnit, regresi, reusability, dan pemeriksaan workbook. |
| `outputs/reports/Laporan_Analisis_Talent_Supply_BPPS_Rev2.docx` | Analisis pasokan talenta, GAP, dan perbandingan skenario. |
| `outputs/reports/Presentasi_Talent_Supply_BPPS_Rev2.pptx` | Ringkasan analisis dan perbandingan skenario untuk presentasi. |
| `outputs/visualizations/Data_Pipeline_BPPS_Rev2.png` | Diagram agregat hasil validasi akhir. Diagram alur untuk pembaca repository tersedia langsung dalam README. |

## 10. Analysis Results & Benchmark

Snapshot awal **29 Desember 2026** memiliki **bezetting 1.738** dan **GAP awal 1.993** pada kedua skenario.

| Skenario | Kandidat | Maksimal potensi | Terambil | Sisa GAP |
|---|---:|---:|---:|---:|
| Seluruh jenjang | 746 | 518 | 321 | 1.672 |
| Ahli Pertama/Terampil | 404 | 310 | 249 | 1.744 |

Kandidat adalah jumlah talenta yang memenuhi aturan skenario. Maksimal potensi adalah penjumlahan batas pengambilan per kelompok asal sebelum penerapan GAP tujuan. Angka di atas berasal dari laporan validasi Revisi 2 dan diperiksa oleh [uji regresi snapshot](tests/test_pipeline.py). Pipeline produksi menghitung kembali metrik dari input tiap run.

## 11. Unit Testing & Validation

```bash
python -m pytest tests/ -q -rs
```

| Lingkungan | Hasil |
|---|---|
| Validasi internal dengan snapshot awal | **38 passed** |
| Repository share dengan sumber lokal kosong | **37 passed, 1 skipped** |

`test_regression_current_snapshot` memeriksa ketiga file sumber. Tes memanggil `pytest.skip` jika salah satu file tidak tersedia atau checksum SHA-256 berbeda dari snapshot Tahap 2. Uji sintetis tetap berjalan pada clone baru dan saat mengganti snapshot. [Implementasi uji regresi](tests/test_pipeline.py)

Pengujian mencakup skema dan error Excel, NIP numerik atau duplikat, aturan penyaringan dan ranking, pemetaan wilayah dan formasi, batas kapasitas dan GAP, serta perubahan hasil saat input atau threshold berubah. Pipeline merekonsiliasi jumlah, memeriksa batas skenario, membaca kembali workbook, dan memverifikasi bahwa checksum input dan konfigurasi tetap sama selama run.

## 12. Using a New Dataset

1. Simpan snapshot baru di `data/raw/` dan pertahankan salinan sumber sebelumnya.
2. Salin `config.yaml` ke konfigurasi baru pada akar repository. Perbarui `period` dan ketiga jalur sumber. Sesuaikan nama sheet, header, atau pemetaan kolom bila struktur sumber berubah. Pertahankan format kedua sheet referensi Rev1.
3. Jalankan `python main.py --config config-baru.yaml` dan `python -m pytest tests/ -q -rs`. Ganti `config-baru.yaml` dengan nama file konfigurasi yang dibuat.
4. Periksa metrik dan checksum di `ringkasan_proses.json`, lalu tinjau `Audit Kandidat`, `Threshold Balai Asal`, dan `Rekap BPPS` melalui akses berwenang. Evaluasi perubahan berdasarkan snapshot yang dipakai.

## 13. Data Privacy & Security

- Simpan workbook sumber dan seluruh keluaran `internal/` di penyimpanan lokal berakses terbatas. Kedua workbook skenario memuat identitas pegawai.
- Gunakan data sintetis untuk demonstrasi dan pengujian. Bagikan hasil agregat setelah meninjau risiko identifikasi, termasuk jalur sumber dalam manifest. Pengiriman data mentah atau identitas ke layanan eksternal memerlukan izin.
- Periksa berkas yang akan dilacak sebelum publikasi. [.gitignore](.gitignore) mengecualikan `data/raw/` dan `outputs/pipeline/` pada lokasi default. Jalur keluaran khusus dan laporan agregat perlu diperiksa tersendiri. Riwayat Git tetap menyimpan berkas yang pernah dicatat.
