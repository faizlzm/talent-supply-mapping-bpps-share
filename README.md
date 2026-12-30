# Talent Supply Mapping BPPS

Proyek ini memetakan ketersediaan talenta pegawai Balai Kementerian PU untuk mendukung pembahasan kebutuhan BPPS. Cakupannya meliputi Ditjen Sumber Daya Air, Bina Marga, Cipta Karya, dan Bina Konstruksi. Ketentuan data, analisis, dan persetujuan setiap tahap tercantum di [AGENTS.md](AGENTS.md).

## Pipeline reusable BPPS

Gunakan environment `bpps-talent` dari akar proyek.

```bash
conda activate bpps-talent
python main.py --config config.yaml
```

### Memakai snapshot baru

1. Siapkan Python 3.11 atau lebih baru dalam environment `bpps-talent`. Instal dependensi dengan `python -m pip install -r requirements.txt`.
2. Letakkan workbook pegawai terbaru, KAMUS, dan Rev1 aktual pada penyimpanan lokal berakses terbatas. Pastikan kolom NIP berupa teks 18 digit dan unik pada masing-masing sumber pegawai dan Rev1.
3. Ubah `period`, `path`, `sheet`, serta letak header atau nama kolom yang berbeda pada [config.yaml](config.yaml). Sesuaikan `rules.threshold.proporsi` hanya bila kebijakan threshold berubah. Pastikan label jenis JF, wilayah, dan kebutuhan pada KAMUS sesuai konfigurasi. Workbook Rev1 tetap perlu memiliki kedua sheet referensi hijau dengan susunan kolom yang didokumentasikan.
4. Jalankan `python main.py --config config.yaml`. Gunakan `ringkasan_proses.json` untuk memeriksa checksum input, jumlah agregat dan status validasi. Setiap run mendapat direktori baru di `outputs/pipeline/<periode>/<run>/`.
5. Buka dua workbook pada subdirektori `internal/` untuk peninjauan berwenang. Periksa `Audit Kandidat` dan `Validasi` sebelum membagikan rekap agregat. Workbook internal memuat identitas pegawai.

### Pengujian dan keluaran agregat

Jalankan `python -m pytest tests/ -q` pada environment yang sama. Uji sintetis memakai direktori sementara. Uji regresi Tahap 2 berlaku pada tiga checksum snapshot awal dan dilewati jika snapshot diganti.

- [Diagram pipeline](outputs/visualizations/Data_Pipeline_BPPS_Rev2.png)
- [Laporan validasi dan unit testing](outputs/reports/Laporan_Validasi_dan_Unit_Testing_BPPS_Rev2.md)
- [Laporan analisis Revisi 2](outputs/reports/Laporan_Analisis_Talent_Supply_BPPS_Rev2.docx)
- [Presentasi perbandingan skenario](outputs/reports/Presentasi_Talent_Supply_BPPS_Rev2.pptx)

Untuk membuat ulang artefak Revisi 2 dari snapshot yang sama, hasilkan JUnit dengan `python -m pytest tests/ -q --junitxml=/tmp/bpps-tests.xml` lalu jalankan perintah berikut. Isi dua variabel direktori dengan direktori run yang telah dibuat, pada level yang memuat `ringkasan_proses.json`.

```bash
python -m src.final_reporting --config config.yaml \
  --run "$BPPS_RUN_FINAL" --tahap2 "$BPPS_RUN_TAHAP2" \
  --junit /tmp/bpps-tests.xml
```


Kedua skenario memakai eksisting aktif, threshold, kebutuhan, bezetting Rev1, dan GAP awal yang sama. Pembatasan Ahli Pertama/Terampil berlaku pada pool kandidat Versi B. NIP Rev1 keluar dari eksisting aktif dan pool tambahan. Pengambilan hanya menggunakan GAP BPPS wilayah asal dan jenis JF yang sama dengan kandidat.

Sheet hijau memakai susunan kolom dan gaya Rev1. `Nama-nama` menampilkan kandidat tambahan yang terambil. Kolom tanpa sumber eksplisit dibiarkan kosong, termasuk total sertifikat. `POTENSI PERBENDAHARAAN` merupakan penanda indikasi dari teks rangkap. Kolom `SUMBER` menampilkan predikat SKP yang dipakai saat penyaringan. Nilai sumber dan alasan keputusan tersedia pada `Audit Kandidat`.

[Laporan Project Preparation](outputs/reports/08_project_preparation_reusable_pipeline.md) mencatat audit awal. Bagian berikut mendokumentasikan alur notebook historis.

## Sumber data

| Sumber | Peran |
|---|---|
| `data/raw/pegawai-terpilih-2026-12-29.xlsx` | Sumber utama informasi pegawai. |
| `data/raw/KAMUS.xlsx` | Sheet `JF` untuk nomenklatur formasi dan sheet `BALAI` untuk wilayah dan kebutuhan BPPS. |
| `data/raw/Rev1_Nama-nama Penugasan BPPS.xlsx` | Sheet `Nama-nama` untuk bezetting BPPS. |
| `references/Proposal_Implementasi_Talent_Supply_Mapping_BPPS.docx` | Rancangan implementasi dan baseline eksplorasi historis. |

## Reproduksi dari Git

Gunakan sumber pegawai dan workbook beridentitas dari penyimpanan internal yang berakses terbatas. Aturan [.gitignore](.gitignore) mencakup sumber lokal dan hasil beridentitas. Git tetap menyimpan versi yang sudah ada di riwayat. Periksa status pelacakan serta akses repositori sebelum membagikannya.

Untuk menghitung ulang EDA historis dari workbook internal yang diperlukan, gunakan environment `bpps-talent` dan jalankan Tahap 6:

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/06_talent_analysis.ipynb
```

Tahap 6 memerlukan `data/processed/pegawai_ranked.xlsx`, workbook tahap sebelumnya, dan `data/raw/KAMUS.xlsx`. Berkas tersebut hanya tersedia bagi pengguna yang berwenang. Menjalankan Tahap 1–5 memerlukan sumber pegawai `data/raw/pegawai-terpilih-2026-12-29.xlsx`, `data/raw/KAMUS.xlsx`, proposal, referensi historis, dan output antar tahap. Letakkan sumber dengan nama dan struktur tersebut pada clone lokal sebelum menjalankan tahap terkait. Pertahankan NIP sebagai teks dan jangan mengunggah sumber atau workbook internal ke repository publik.

Untuk demonstrasi kepada pimpinan tanpa akses data individual, gunakan workbook rekap dan laporan yang sudah dipublikasikan di bawah. Untuk reproduksi penuh, berikan sumber melalui penyimpanan internal berakses terbatas, lalu jalankan notebook berurutan dalam Conda `bpps-talent`.

## Menjalankan Tahap 1

Jalankan perintah ini dari direktori utama proyek dengan environment Conda `bpps-talent` yang sudah tersedia.

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/01_data_understanding.ipynb
```

Untuk menjalankan secara interaktif, aktifkan `bpps-talent`, jalankan `jupyter lab`, buka [notebook Tahap 1](notebooks/01_data_understanding.ipynb), pilih kernel Python dari environment tersebut, lalu jalankan semua sel. Notebook membaca file secara lokal melalui jalur relatif dan menyimpan rekap agregat di dalam notebook.

[Laporan Tahap 1](outputs/reports/01_data_understanding_report.md) merangkum struktur sumber, validasi baseline, dan temuan yang perlu ditinjau.

## Menjalankan Tahap 2

Jalankan perintah ini dari direktori utama proyek dengan environment Conda `bpps-talent`.

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/02_data_cleaning.ipynb
```

Di JupyterLab, buka [notebook Tahap 2](notebooks/02_data_cleaning.ipynb) dengan kernel Python dari `bpps-talent`, lalu jalankan semua sel. Notebook membaca data secara lokal dan menulis ulang workbook hasil Tahap 2 setelah validasi. Berkas sumber diperiksa dengan checksum.

Sheet `DATA_CLEANED` pada [pegawai_cleaned.xlsx](data/processed/pegawai_cleaned.xlsx) memuat kolom asli dan kolom turunan. Untuk membacanya dengan Pandas, gunakan `dtype={"NIP": "string"}` pada `pd.read_excel` agar tipe NIP tetap string. Workbook ini berisi informasi identitas dan digunakan di ruang kerja internal. [Laporan Tahap 2](outputs/reports/02_data_cleaning_report.md) berisi rekap agregat.

## Menjalankan Tahap 3

Jalankan perintah ini dari direktori utama proyek dengan environment Conda `bpps-talent`.

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/03_data_filtering.ipynb
```

Di JupyterLab, buka [notebook Tahap 3](notebooks/03_data_filtering.ipynb) dengan kernel Python dari `bpps-talent`, lalu jalankan semua sel. Notebook membaca `DATA_CLEANED` dan menulis ulang [pegawai_filtered.xlsx](data/processed/pegawai_filtered.xlsx) setelah validasi. Sheet `CANDIDATE_POOL` memuat pool JF awal. Sheet `EXCLUDED_DATA` mencatat alasan pertama per pegawai dan nomor baris asal pada `DATA_CLEANED`. Kedua sheet berisi informasi identitas untuk penggunaan internal.

[Laporan Tahap 3](outputs/reports/03_data_filtering_report.md) memuat hasil agregat, distribusi per Unor, serta label unit kerja yang perlu ditinjau.

## Menjalankan Tahap 5

Tahap ini memakai sheet `TALENT_POOL` pada [hasil Talent Mapping](data/processed/pegawai_mapped.xlsx). [Laporan Tahap 4](outputs/reports/04_talent_mapping_report.md) mendokumentasikan kategori, wilayah, dan catatan tinjauan yang diteruskan ke ranking.

Jalankan perintah ini dari direktori utama proyek dengan environment Conda `bpps-talent`.

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/05_talent_ranking.ipynb
```

Di JupyterLab, buka [notebook Tahap 5](notebooks/05_talent_ranking.ipynb) dengan kernel Python dari `bpps-talent`, lalu jalankan semua sel. Notebook memeriksa ulang nomenklatur dan jenjang terhadap `KAMUS.xlsx`, kemudian menulis [pegawai_ranked.xlsx](data/processed/pegawai_ranked.xlsx) setelah validasi. Sheet `RANKED_TALENT_POOL` berisi urutan administratif sementara untuk penggunaan internal. [Laporan Tahap 5](outputs/reports/05_talent_ranking_report.md) memuat validasi serta catatan konfirmasi secara agregat.

## Menjalankan Tahap 6

Jalankan perintah ini dari direktori proyek dengan Conda `bpps-talent`.

```bash
conda run -n bpps-talent jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=180 notebooks/06_talent_analysis.ipynb
```

[Notebook EDA](notebooks/06_talent_analysis.ipynb) menghasilkan [workbook ringkasan](outputs/excel/talent_analysis_summary.xlsx) dan tiga grafik PNG di `outputs/visualizations/`. Sheet `DATA_VIS_PS1`, `DATA_VIS_PS2`, dan `DATA_VIS_PS3` menyimpan tabel agregat untuk membuat kembali grafik di Excel. Rasio ketersediaan menggunakan jumlah pegawai Balai pada snapshot sumber sesuai cakupan organisasi Tahap 3. [Laporan Tahap 6](outputs/reports/06_eda_report.md) berisi temuan, definisi denominator, dan hasil validasi. Final Reporting dimulai setelah persetujuan Tahap 6.

## Panduan untuk pimpinan

[Panduan demonstrasi dan reproduksi](outputs/reports/Panduan_Demonstrasi_dan_Reproduksi_BPPS.md) mencantumkan file agregat untuk dikirim, cara menjalankan ulang analisis, kebutuhan file internal untuk reproduksi penuh, dan catatan konfirmasi yang masih terbuka.
# talent-supply-mapping-bpps
