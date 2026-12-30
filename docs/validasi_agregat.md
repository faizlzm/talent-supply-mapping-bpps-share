# Ringkasan validasi agregat

## Snapshot acuan

Snapshot 29 Desember 2026 memuat 14.927 pegawai, terdiri dari 6.639 PNS dan 8.288 PPPK. Eksisting JF Balai berjumlah 12.454, terdiri dari 4.919 PNS dan 7.535 PPPK. Kebutuhan BPPS 3.731, bezetting 889, dan GAP awal 2.842.

| Skenario | Kandidat | Maksimal potensi | Diambil | Sisa GAP | Diambil Layer 1 / 2 / 3 |
|---|---:|---:|---:|---:|---|
| Seluruh Jenjang | 2.371 | 1.843 | 1.363 | 1.479 | 257 / 997 / 109 |
| Ahli Pertama/Terampil | 1.274 | 1.211 | 1.040 | 1.802 | 61 / 892 / 87 |

## Aturan yang divalidasi

- Eksisting mencakup NIP unik PNS dan PPPK pada jabatan fungsional Balai dalam empat Unor. Threshold dihitung per kelompok asal dengan membulatkan ke bawah 50% dari eksisting. Maksimal potensi adalah nilai terkecil antara threshold dan jumlah kandidat PNS.
- Kandidat adalah PNS JF bergolongan III/a–III/d. Kategori formasi diperiksa terhadap KAMUS dan referensi bidang JF. Layer prioritas mengikuti Bertalenta YA, SKP Sangat Baik, atau SKP Baik dengan sertifikat. Urutan kandidat dan keputusan seleksi dibandingkan dengan run internal acuan.
- GAP dihitung per wilayah dan bidang JF dari kebutuhan dikurangi bezetting KAMUS dengan batas bawah nol. Skenario Ahli Pertama/Terampil menghitung saldo pengambilan secara independen dari skenario Seluruh Jenjang.

## Reproduksibilitas

Pengujian menggunakan Python 3.12.16 dan versi dependensi pada `requirements.txt`.

| Lingkungan | Lulus | Gagal | Dilewati |
|---|---:|---:|---:|
| Paket share tanpa dataset internal, dengan fixture sintetis | 51 | 0 | 1 |
| Salinan sementara dengan snapshot internal yang sah | 52 | 0 | 0 |

Uji yang dilewati memerlukan snapshot acuan dengan checksum yang cocok. Run sementara menghasilkan kedua workbook dan lulus validasi skema, NIP unik dan bertipe teks, batas pengambilan, rekonsiliasi antarsheet, dan checksum input. Isi kedua workbook sama dengan hasil internal acuan, termasuk urutan prioritas dan keputusan seleksi.

## Keterbatasan

Bezetting KAMUS tersedia sebagai agregat wilayah dan bidang JF. Pencocokan NIP terhadap pegawai yang sudah ditempatkan memerlukan daftar identitas bezetting aktual yang berwenang. Hasil pipeline adalah simulasi administratif dan digunakan sebagai bahan peninjauan.
