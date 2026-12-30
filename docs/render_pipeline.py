"""Render diagram alur untuk pimpinan."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch


def render(path):
    fig, ax = plt.subplots(figsize=(13.5, 10.8), facecolor="#F5F8FC")
    ax.set(xlim=(0, 100), ylim=(100, 0))
    ax.axis("off")

    def card(x, y, width, height, title, text, *, dark=False, fill="white"):
        ink = "#FFFFFF" if dark else "#16324D"
        detail = "#E3EFFA" if dark else "#385069"
        ax.add_patch(FancyBboxPatch(
            (x, y), width, height, boxstyle="round,pad=0.35,rounding_size=1.35",
            facecolor="#173B60" if dark else fill, edgecolor="#173B60" if dark else "#B8C9DB",
            linewidth=1.15, zorder=2,
        ))
        ax.text(x + 1.55, y + 1.55, title, va="top", color=ink, size=12, weight="bold", zorder=3)
        ax.text(x + 1.55, y + 4.5, text, va="top", color=detail, size=9.8, linespacing=1.37, zorder=3)

    def connector(start, end):
        ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=13,
                                    linewidth=1.45, shrinkA=0, shrinkB=0, color="#557692", zorder=1))

    ax.text(3, 4.0, "Talent Supply Mapping BPPS", fontsize=28, weight="bold", color="#16324D", va="top")
    ax.text(3, 9.4, "Dari data Balai Kementerian PU ke simulasi pemenuhan kebutuhan BPPS",
            fontsize=12.5, color="#385069", va="top")

    card(3, 14, 29, 9, "Snapshot pegawai", "PNS dan PPPK pada sheet Terpilih")
    card(35.5, 14, 29, 9, "KAMUS", "BALAI untuk kebutuhan dan bezetting\nJF untuk daftar formasi")
    card(68, 14, 29, 9, "Referensi bidang JF", "Padanan nama jabatan ke bidang JF\nTanpa identitas pegawai")
    for x in (17.5, 50, 82.5):
        connector((x, 23.4), (x, 27.5))

    card(3, 28, 94, 8.5, "Validasi dan standardisasi", "Periksa skema, tipe serta keunikan NIP, padanan jabatan, jenjang, dan wilayah.",
         dark=True)
    for x in (17.5, 50, 82.5):
        connector((x, 36.9), (x, 41.5))

    card(3, 42, 29, 19.5, "Eksisting dan kapasitas asal",
         "PNS + PPPK berjabatan fungsional\ndi Balai dalam cakupan.\n\n"
         "PPPK hanya berkontribusi pada\nthreshold. Bulatkan ke bawah\nhasil 50% × eksisting.",
         fill="#EBF4F9")
    card(35.5, 42, 29, 19.5, "Kandidat dan prioritas",
         "PNS JF Balai, golongan III/a–III/d.\n"
         "Kategori: JF PU Formasi, JF Non PU\n"
         "Formasi, dan JF PU Non Formasi.\n"
         "Layer: Bertalenta YA, SKP Sangat Baik,\n"
         "atau SKP Baik dengan sertifikat.\n"
         "Urutkan kandidat sesuai aturan.",
         fill="#EBF4F9")
    card(68, 42, 29, 19.5, "GAP awal BPPS",
         "Kebutuhan dikurangi bezetting\ndari KAMUS, minimum nol.\n\n"
         "Dihitung per wilayah BPPS\ndan bidang JF.",
         fill="#EBF4F9")
    for x in (17.5, 50, 82.5):
        connector((x, 61.9), (x, 66.5))

    card(3, 67, 94, 9.5, "Simulasikan pengambilan PNS",
         "Potensi asal = nilai terkecil dari threshold dan jumlah kandidat. Pengambilan mengikuti urutan prioritas,\n"
         "kapasitas asal, serta sisa GAP wilayah dan bidang JF.",
         dark=True)
    for x in (25, 75):
        connector((x, 76.9), (x, 81.0))

    card(3, 81.5, 44.5, 7.5, "Skenario A · Seluruh Jenjang", "Saldo kapasitas asal dan GAP tersendiri")
    card(52.5, 81.5, 44.5, 7.5, "Skenario B · Ahli Pertama/Terampil", "Saldo kapasitas asal dan GAP tersendiri")
    for x in (25, 75):
        connector((x, 89.4), (x, 92.0))

    card(3, 92.5, 94, 7, "Dua workbook Excel dan ringkasan agregat",
         "Validasi hasil seleksi, rekonsiliasi antarsheet, dan verifikasi checksum input.", dark=True)
    fig.subplots_adjust(left=0.02, right=0.98, top=0.99, bottom=0.035)
    fig.savefig(path, dpi=170, metadata={"Title": "Data pipeline Talent Supply Mapping BPPS"})
    plt.close(fig)


if __name__ == "__main__":
    render(Path(__file__).with_name("data_pipeline.png"))
