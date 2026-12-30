"""Bangun diagram, laporan dan presentasi agregat dari run yang diverifikasi."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from xml.etree import ElementTree

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
from docx import Document
from docx.shared import Inches as DocInches
from openpyxl import load_workbook
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.util import Inches, Pt

from .sources import checksum, load_config, read_frame, require
from .verification import verify_output


LABELS = ("Seluruh jenjang", "Ahli Pertama/Terampil")
SLIDE_TITLE = "Talent Supply BPPS · Revisi 2"
NAVY, TEAL, BLUE, PALE, GRAY = "#142D45", "#007B74", "#326095", "#EEF4F7", "#486071"
SCREENING = [
    ("NIP sudah termasuk Rev1", ("Sudah termasuk bezetting Rev1",)),
    ("Status PNS", ("Status di luar cakupan PNS",)),
    ("Cakupan Balai dan Unor", ("Unit kerja atau Unor di luar cakupan Balai",)),
    ("Jabatan Fungsional", ("Jabatan utama bukan Jabatan Fungsional",)),
    ("Golongan III/a–III/d", ("Golongan kosong, perlu konfirmasi", "Golongan di luar cakupan")),
    ("Predikat SKP Sangat Baik", ("Predikat SKP di luar cakupan",)),
    ("Pemetaan wilayah, jenjang, dan jenis JF", ("Wilayah asal tidak terpetakan",
     "Jenjang jabatan kosong atau tidak terpetakan", "Jenis JF tidak valid atau konflik dengan kamus")),
    ("Kecocokan formasi", ("JF Non PU Non Formasi",)),
    ("Kelengkapan atribut ranking", ("BERTALENTA belum valid", "Usia atau nama belum valid untuk pengurutan")),
]
METRICS = [("talenta", "Kandidat"), ("maksimal_potensi", "Maksimal potensi"),
           ("diambil", "Diambil"), ("sisa_gap", "Sisa GAP")]


def n(value):
    return f"{value:,}".replace(",", ".")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def inspect_run(path, config, config_path, rev_ids):
    manifest = read_json(path / "ringkasan_proses.json")
    for key, item in manifest["input"].items():
        require(checksum(config_path.parent / config["sources"][key]["path"]) == item["sha256"],
                "Snapshot laporan berbeda dari checksum manifest.")
    require(manifest["checksum_input_terverifikasi"], "Checksum belum terverifikasi pada run.")
    results = []
    for key, scenario in config["scenarios"].items():
        summary = manifest["skenario"][key]
        data = verify_output(path / summary["workbook"], config["rules"]["threshold"]["proporsi"], scenario,
                             rev_ids, config["rules"]["wilayah"]["alias"])
        require(all(data[metric] == summary[metric] for metric, _ in METRICS)
                and data["bezetting"] == manifest["bersama"]["bezetting_rev1"]
                and data["gap_awal"] == manifest["bersama"]["gap_awal"],
                "Rekap workbook berbeda dari manifest run.")
        results.append(data)
    return manifest, results


def funnel(non_pu):
    initial = non_pu["sumber_berlabel_non_pu"]
    rows = [("Sumber berlabel JF Non PU", "—", n(initial))]
    for label, reasons in [*SCREENING, ("Pembatasan jenjang skenario", ("Jenjang di luar skenario",))]:
        excluded = sum(non_pu["alasan"].get(reason, 0) for reason in reasons)
        initial -= excluded
        rows.append((label, n(excluded), n(initial)))
    require(initial == non_pu["talenta"], "Alur penyaringan JF Non PU tidak terekonsiliasi.")
    return rows


def render_diagram(path, shared, results, config):
    a = results[0]
    fig, ax = plt.subplots(figsize=(13.5, 9), facecolor="#FFFFFF")
    ax.set(xlim=(0, 100), ylim=(0, 100))
    ax.axis("off")
    ax.text(4, 96, "Alur data Talent Supply BPPS", color=NAVY, fontsize=24, weight="bold")
    ax.text(4, 91.5, f"Revisi 2  •  Periode {config['period']}  •  Kandidat dihitung per NIP unik",
            color=GRAY, fontsize=11)

    def box(x, y, w, h, title, body, color=NAVY):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.4",
                                    facecolor=PALE, edgecolor="none"))
        ax.text(x + 2, y + h - 2.4, title, weight="bold", color=color, fontsize=12, va="top")
        ax.text(x + 2, y + h - 6.3, body, color=NAVY, fontsize=9.3, va="top", linespacing=1.35)

    def arrow(x1, y1, x2, y2):
        ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                    arrowprops={"arrowstyle": "-|>", "color": BLUE, "lw": 1.4, "shrinkA": 0, "shrinkB": 0})

    box(4, 76, 28, 11.5, "Snapshot pegawai", f'{n(shared["pegawai_sumber"])} NIP unik\nStatus, jabatan, SKP, Bertalenta')
    box(36, 76, 28, 11.5, "KAMUS · JF dan BALAI", f'{n(shared["kebutuhan"])} kebutuhan BPPS\nFormasi, wilayah, dan jenis JF')
    box(68, 76, 28, 11.5, "Rev1 · Nama-nama", f'{n(shared["bezetting_rev1"])} NIP bezetting aktual\nProvinsi penugasan dan tipe JF')
    arrow(18, 75, 18, 71.5)
    arrow(50, 75, 45, 71.5)
    arrow(50, 75, 55, 71.5)
    arrow(82, 75, 82, 71.5)
    eligible = a["talenta"]
    box(4, 52, 44, 19, "Penyaringan dan pemetaan",
        f'{n(shared["nip_cocok_rev1_dan_pegawai"])} NIP Rev1 keluar dari kandidat tambahan\n'
        'PNS, unit Balai dalam cakupan, JF, golongan III/a–III/d,\n'
        'SKP Sangat Baik, padanan formasi, dan data ranking\n'
        f'Sulut–Gorontalo digabung; formasi khusus mengikuti DKI\n{n(eligible)} kandidat sebelum pembatasan jenjang')
    box(52, 52, 44, 19, "Kapasitas dan GAP awal",
        f'{n(shared["eksisting_awal_balai"])} eksisting awal − {n(shared["nip_rev1_dikeluarkan_dari_eksisting"])} dari Rev1\n'
        f'{n(shared["eksisting_aktif_balai"])} eksisting aktif; {n(shared["threshold"])} total threshold\n'
        f'Threshold = floor({config["rules"]["threshold"]["proporsi"]:.0%} × eksisting per kelompok asal)\n'
        f'GAP per wilayah dan jenis JF = max(0, kebutuhan − bezetting)\n{n(shared["gap_awal"])} GAP awal bersama')
    arrow(26, 51.5, 26, 49.5)
    arrow(74, 51.5, 74, 49.5)
    box(4, 32, 92, 17, "Pembatasan jenjang, ranking, dan pengambilan",
        "Versi B memfilter Ahli Pertama/Terampil sebelum ranking. Potensi = min(threshold, talenta)\n"
        "JF PU Formasi → JF Non PU Formasi → JF PU Non Formasi\n"
        "Bertalenta YA → usia termuda → nama A–Z → NIP\n"
        "Saldo kapasitas Balai asal dan GAP wilayah asal menurut jenis JF terpisah per skenario.")
    arrow(26, 31.5, 26, 30)
    arrow(74, 31.5, 74, 30)
    for x, name, result in zip((4, 52), LABELS, results, strict=True):
        box(x, 14, 44, 15.5, name,
            f'{n(result["talenta"])} kandidat  •  {n(result["maksimal_potensi"])} maksimal potensi\n'
            f'{n(result["diambil"])} diambil  •  {n(result["sisa_gap"])} sisa GAP',
            TEAL if x == 4 else BLUE)
    ax.text(4, 6.5, "Keluaran per skenario  ·  Rekap BPPS, rincian pengambilan, audit kandidat, dan validasi",
            fontsize=10, color=GRAY)
    fig.savefig(path, dpi=180, bbox_inches="tight", pad_inches=0.25, facecolor="white")
    plt.close(fig)


def comparison_chart(results):
    fig, ax = plt.subplots(figsize=(8, 3.15), facecolor="white")
    categories = ["Kandidat", "Maksimal potensi", "Diambil"]
    for index, (label, data, color) in enumerate(zip(LABELS, results, (TEAL, BLUE), strict=True)):
        sizes = [data[key] for key, _ in METRICS[:3]]
        y = [j + 0.30 * index for j in range(len(categories))]
        bars = ax.barh(y, sizes, color=color, height=0.25, label=label)
        for bar, count in zip(bars, sizes, strict=True):
            ax.annotate(n(count), (bar.get_width(), bar.get_y() + bar.get_height() / 2),
                        xytext=(6, 0), textcoords="offset points", va="center", color=NAVY)
    ax.set_yticks([i + 0.15 for i in range(len(categories))], categories)
    ax.invert_yaxis()
    ax.set_xlim(0, max(result["talenta"] for result in results) * 1.18 or 1)
    ax.tick_params(axis="both", length=0, colors=GRAY)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x", alpha=0.16)
    ax.set_axisbelow(True)
    ax.legend(frameon=False, loc="lower right")
    fig.tight_layout()
    stream = BytesIO()
    fig.savefig(stream, format="png", dpi=190, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    stream.seek(0)
    return stream


def report_table(doc, headers, rows):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Light Shading Accent 1"
    for cell, heading in zip(table.rows[0].cells, headers, strict=True):
        cell.text = heading
    for row in rows:
        for cell, content in zip(table.add_row().cells, row, strict=True):
            cell.text = str(content)


def analysis_doc(path, manifest, results, chart):
    a, b = results
    shared = manifest["bersama"]
    doc = Document()
    doc.add_heading("Laporan Analisis Talent Supply BPPS Revisi 2", 0)
    doc.add_paragraph(f'Snapshot {manifest["periode"]} | Simulasi administratif pemenuhan GAP BPPS')
    doc.add_heading("Ringkasan hasil", 1)
    doc.add_paragraph(
        f'Kebutuhan BPPS sebanyak {n(shared["kebutuhan"])} dan bezetting aktual Rev1 sebanyak '
        f'{n(shared["bezetting_rev1"])} menghasilkan GAP awal {n(shared["gap_awal"])}. '
        f'Kedua skenario memakai eksisting aktif Balai {n(shared["eksisting_aktif_balai"])} dan '
        f'jumlah threshold antarkelompok {n(shared["threshold"])}.')
    report_table(doc, ("Ukuran", *LABELS), [
        *[(name, n(a[key]), n(b[key])) for key, name in METRICS],
        ("Pengambilan JF PU", n(a["jenis"].get("JF PU", 0)), n(b["jenis"].get("JF PU", 0))),
        ("Pengambilan JF Non PU", n(a["non_pu"]["diambil"]), n(b["non_pu"]["diambil"])),
    ])
    chart.seek(0)
    doc.add_picture(chart, width=DocInches(6.1))
    doc.add_paragraph(
        f'Selisih pengambilan antarskenario sebesar {n(a["diambil"] - b["diambil"])}. '
        'Perbandingan menggunakan dua simulasi independen dengan saldo awal yang sama.')
    doc.add_page_break()
    doc.add_heading("Mengapa pengambilan JF Non PU rendah", 1)
    doc.add_paragraph("Skenario A mencakup seluruh jenjang. Skenario B membatasi kandidat pada Ahli Pertama dan Terampil.")
    f_a, f_b = funnel(a["non_pu"]), funnel(b["non_pu"])
    report_table(doc, ("Checkpoint JF Non PU", "Keluar A", "Tersisa A", "Keluar B", "Tersisa B"),
                 [(left[0], left[1], left[2], right[1], right[2])
                  for left, right in zip(f_a, f_b, strict=True)])
    for label, result in zip(LABELS, results, strict=True):
        non = result["non_pu"]
        doc.add_heading(label, 2)
        doc.add_paragraph(
            f'{n(non["talenta"])} kandidat tersebar di {n(non["wilayah_dengan_kandidat"])} wilayah. '
            f'Batas kapasitas asal menyisakan potensi {n(non["potensi"])}. '
            f'Sebanyak {n(non["diambil"])} terambil di {n(non["wilayah_dengan_pengambilan"])} wilayah. '
            f'Dari GAP awal JF Non PU sebesar {n(non["gap_awal"])}, '
            f'{n(non["gap_di_wilayah_tanpa_kandidat"])} berada di wilayah tanpa kandidat skenario.')
        reasons = non["alasan"]
        doc.add_paragraph(
            f'Audit keputusan mencatat {n(reasons.get("Kapasitas Balai asal habis", 0))} kandidat '
            f'tertahan kapasitas saja, {n(reasons.get("GAP BPPS tujuan habis", 0))} tertahan GAP saja, '
            f'dan {n(reasons.get("Kapasitas Balai dan GAP tujuan habis", 0))} tertahan kedua batas. '
            f'Sisa GAP JF Non PU adalah {n(non["sisa_gap"])}.')
    doc.add_paragraph(
        'Tabel menggunakan alasan eksklusi pertama menurut urutan pipeline. Populasi awal terdiri '
        'dari pegawai yang berlabel JF Non PU pada snapshot sumber.')
    doc.add_page_break()
    doc.add_heading("Metode, cakupan, dan jejak verifikasi", 1)
    doc.add_paragraph(
        f'{n(shared["nip_cocok_rev1_dan_pegawai"])} NIP yang cocok dengan Rev1 dikeluarkan dari pool. '
        f'Di antaranya, {n(shared["nip_rev1_dikeluarkan_dari_eksisting"])} juga dikeluarkan dari '
        f'eksisting Balai. Sebanyak {n(shared["rev1_tanpa_balai_penugasan"])} baris bezetting yang '
        'tidak berisi Balai Penugasan tetap dihitung sesuai provinsi penugasan yang valid.')
    for paragraph in (
        "Kandidat diurutkan menurut kategori JF, Bertalenta, usia, nama, lalu NIP. Potensi ditentukan per Unor, Balai asal, jabatan lengkap, dan jenjang. Pengambilan memerlukan kapasitas kelompok asal dan GAP di wilayah asal serta jenis JF yang sama.",
        "Pencocokan nomenklatur mengandalkan label lengkap dari KAMUS. Label tanpa padanan atau konflik tetap dapat ditelusuri pada audit internal. Unit Balai ditentukan dari label dan cakupan Unor pada konfigurasi.",
        "Hasil merepresentasikan satu snapshot dan aturan administratif. Rincian kebutuhan per jenjang tidak tersedia pada KAMUS. Versi Ahli Pertama/Terampil memakai GAP yang sama dan membatasi jenjang kandidat.",
        "Workbook memuat nilai hasil perhitungan yang disimpan secara statis. Validasi menghitung ulang threshold, potensi, GAP, dan sisa kapasitas dari tabel serta mencocokkan identitas secara lokal.",
    ):
        doc.add_paragraph(paragraph)
    doc.add_heading("Provenans sumber", 2)
    report_table(doc, ("Sumber", "SHA-256"), [(key, item["sha256"]) for key, item in manifest["input"].items()])
    doc.save(path)


def make_presentation(path, manifest, results, chart, diagram):
    deck = Presentation()
    deck.slide_width, deck.slide_height = Inches(13.33), Inches(7.5)
    deck.core_properties.title = SLIDE_TITLE
    deck.core_properties.subject = "Perbandingan dua skenario pemenuhan GAP BPPS"
    shared = manifest["bersama"]
    a, b = results

    def rgb(color):
        return RGBColor.from_string(color.removeprefix("#"))

    def text(slide, x, y, w, h, content, size=18, color=NAVY, bold=False):
        frame = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h)).text_frame
        frame.word_wrap = True
        p = frame.paragraphs[0]
        p.text = content
        p.font.name, p.font.size, p.font.bold = "Aptos", Pt(size), bold
        p.font.color.rgb = rgb(color)

    def page(title, subtitle):
        slide = deck.slides.add_slide(deck.slide_layouts[6])
        text(slide, 0.65, 0.43, 12, 0.65, title, 34, bold=True)
        text(slide, 0.67, 1.15, 12, 0.45, subtitle, 16, GRAY)
        text(slide, 0.68, 7.02, 12, 0.25,
             f'BPPS · Snapshot {manifest["periode"]} · {len(deck.slides)}', 10, GRAY)
        return slide

    def card(slide, x, y, w, h, title, value, note, color=TEAL):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
        shape.fill.solid()
        shape.fill.fore_color.rgb = rgb(PALE)
        shape.line.fill.background()
        text(slide, x + 0.24, y + 0.25, w - 0.48, 0.4, title, 17, color, True)
        text(slide, x + 0.24, y + 0.71, w - 0.48, 0.85, value, 46, color, True)
        text(slide, x + 0.24, y + 1.6, w - 0.48, h - 1.6, note, 16)

    first = page(SLIDE_TITLE, "Perbandingan pemenuhan GAP dari dua pool kandidat yang dijalankan independen")
    card(first, 0.75, 2.15, 3.75, 2.7, "GAP awal bersama", n(shared["gap_awal"]),
         f'{n(shared["kebutuhan"])} kebutuhan · {n(shared["bezetting_rev1"])} bezetting Rev1')
    card(first, 4.78, 2.15, 3.75, 2.7, LABELS[0], n(a["diambil"]),
         f'Kandidat terambil · {n(a["sisa_gap"])} sisa GAP')
    card(first, 8.81, 2.15, 3.75, 2.7, LABELS[1], n(b["diambil"]),
         f'Kandidat terambil · {n(b["sisa_gap"])} sisa GAP', BLUE)
    text(first, 0.78, 5.45, 11.9, 0.8, "Seleksi administratif memakai kapasitas kelompok asal dan GAP di wilayah asal.", 21)

    second = page("Kandidat, potensi, dan pengambilan", "GAP awal dan threshold bersama. Kedua skenario memakai saldo terpisah.")
    chart.seek(0)
    second.shapes.add_picture(chart, Inches(0.8), Inches(1.9), width=Inches(8.35))
    for y, label, data, color in zip((2.05, 4.1), LABELS, results, (TEAL, BLUE), strict=True):
        text(second, 9.25, y, 3.65, 0.5, label, 18, color, True)
        text(second, 9.25, y + 0.55, 3.65, 1.35,
             f'{n(data["jenis"].get("JF PU", 0))} JF PU terambil\n'
             f'{n(data["non_pu"]["diambil"])} JF Non PU terambil\n'
             f'{n(data["sisa_gap"])} sisa GAP', 17)

    third = page("JF Non PU tertahan terutama di kapasitas asal",
                 "Penyaringan berdasarkan alasan pertama dan kecocokan GAP pada wilayah asal")
    for x, label, data, color in zip((0.76, 6.83), LABELS, results, (TEAL, BLUE), strict=True):
        non = data["non_pu"]
        card(third, x, 1.84, 5.76, 2.58, label, f'{n(non["talenta"])} → {n(non["potensi"])} → {n(non["diambil"])}',
             "Kandidat → maksimal potensi → diambil", color)
        text(third, x + 0.03, 4.61, 5.73, 1.12,
             f'{n(non["gap_di_wilayah_tanpa_kandidat"])} dari {n(non["gap_awal"])} GAP awal JF Non PU berada di wilayah tanpa kandidat.',
             17)
    non = a["non_pu"]
    text(third, 0.8, 5.9, 11.9, 0.72,
         f'Dari {n(non["sumber_berlabel_non_pu"])} pegawai berlabel JF Non PU, '
         f'{n(non["alasan"].get("Predikat SKP di luar cakupan", 0))} keluar pada SKP dan '
         f'{n(non["alasan"].get("JF Non PU Non Formasi", 0))} keluar pada formasi.', 16)

    fourth = page("Checkpoint pipeline", "Kapasitas Balai asal dipakai bersama oleh kandidat dari kelompok asal yang sama.")
    fourth.shapes.add_picture(str(diagram), Inches(2.25), Inches(1.58), height=Inches(5.2))

    fifth = page("Cara membaca hasil", "Batas interpretasi untuk pemeriksaan mentor")
    for i, (heading, body) in enumerate((
        ("Kebutuhan per jenjang", "KAMUS menyajikan kebutuhan menurut wilayah dan jenis JF. Versi terbatas memfilter kandidat."),
        ("Unit Balai dan padanan jabatan", "Cakupan mengikuti label unit dan Unor pada konfigurasi. Formasi diperiksa dengan nama jabatan lengkap."),
        ("Kapasitas dan penugasan", "Satu kandidat dapat terpilih sekali per skenario, dalam batas threshold kelompok asal dan GAP yang sesuai."),
        ("Penggunaan keluaran", "Laporan dan slide menyajikan angka agregat. Workbook beridentitas berada di direktori internal."),
    )):
        y = 1.89 + i * 1.17
        text(fifth, 0.78, y, 4, 0.5, heading, 20, TEAL, True)
        text(fifth, 4.9, y, 7.55, 0.92, body, 19)
    deck.save(path)


def validation_report(path, manifest, results, old_run, current, junit):
    root = ElementTree.parse(junit).getroot()
    suites = [root] if root.tag == "testsuite" else list(root.findall("testsuite"))
    stats = {k: sum(int(item.get(k, 0)) for item in suites) for k in ("tests", "failures", "errors", "skipped")}
    passed = stats["tests"] - stats["failures"] - stats["errors"] - stats["skipped"]
    require(stats["tests"] and not (stats["failures"] or stats["errors"] or stats["skipped"]),
            "Laporan final membutuhkan seluruh pengujian lulus untuk snapshot ini.")
    report = [
        "# Laporan Validasi dan Unit Testing BPPS Revisi 2", "",
        f'Snapshot {manifest["periode"]}. Run Tahap 2 {old_run.name} dan run final {current.name} '
        "diperiksa ulang dari workbook yang tersimpan.", "",
        "## Perintah dan hasil", "",
        "    python -m pytest tests/ -q", "    python main.py --config config.yaml", "",
        f"**{passed} lulus, {stats['failures']} gagal, {stats['errors']} error, {stats['skipped']} dilewati.** "
        "Nilai tersebut dibaca dari hasil JUnit pytest.", "",
        "| Cakupan | Pemeriksaan |", "|---|---|",
        "| Penyaringan | Status, Unor dan unit Balai, golongan, predikat SKP, jabatan fungsional, dan data ranking kosong. |",
        "| Pemetaan | Nomenklatur eksak, konflik bidang, dua formasi khusus DKI, dan gabungan Sulawesi Utara–Gorontalo. |",
        "| Kapasitas | Eksklusi NIP Rev1, populasi sebelum screening, pembulatan ke bawah, dan kelompok asal lintas wilayah. |",
        "| Pengambilan | Prioritas kategori, Bertalenta, usia, nama, NIP, batas GAP per jenis JF, dan batas asal. |",
        "| Sumber dan skenario | Header salah, NIP numerik, kosong dan duplikat, error Excel, data kosong valid, serta skenario terbatas. |",
        "| Workbook | Baca ulang dan hitung ulang kapasitas, GAP, saldo, serta rekap per Unor dan jabatan dari data detail. |",
        "", "## Regresi snapshot Tahap 2", "",
        "| Skenario | Kandidat | Maksimal potensi | Diambil | Sisa GAP |",
        "|---|---:|---:|---:|---:|",
    ]
    for label, outcome in zip(LABELS, results, strict=True):
        report.append("| " + " | ".join([label, *[n(outcome[key]) for key, _ in METRICS]]) + " |")
    shared = manifest["bersama"]
    report += [
        "", f'Bezetting **{n(shared["bezetting_rev1"])}**, GAP awal **{n(shared["gap_awal"])}**. '
        "Semua metrik cocok dengan baseline pytest yang dibatasi ke checksum snapshot Tahap 2.",
        "", "## Reusability", "",
        "Uji integrasi memakai tiga workbook sintetis tanpa identitas nyata. Berkas dan sheet snapshot diganti "
        "serta nama kolom prioritas diubah melalui konfigurasi. Penambahan populasi mengubah hasil, perubahan "
        "proporsi threshold mengubah kapasitas dan pengambilan, dan skenario kedua dimulai dari saldo awal sendiri. "
        "Run ulang memakai direktori berbeda. Checksum sumber sintetis dan hasil run sebelumnya tetap cocok.",
        "", "## Pemeriksaan kedua workbook Tahap 2 dan kedua workbook final", "",
        "Kedelapan sheet hadir pada setiap workbook. Tab Jumlah Perjabatan dan Nama-nama berwarna hijau. "
        "NIP terbaca ulang sebagai teks 18 digit. Pemeriksaan lokal mencocokkan NIP terambil dengan audit dan "
        "mengonfirmasi bahwa NIP Rev1 tidak terambil serta jenjang pada versi terbatas sesuai konfigurasi.",
        "", "Workbook menyimpan nilai perhitungan statis. Verifikasi menghitung ulang floor threshold, "
        "batas potensi, GAP, dan sisa GAP. Pemeriksaan tabular juga memastikan tidak ada formula aktif atau error Excel "
        "di tabel hasil, serta bahwa Nama-nama dan Jumlah Perjabatan cocok menurut wilayah, Balai asal dan jabatan.",
        "", "Sumber laporan dan presentasi adalah manifest serta rekap workbook hasil yang diverifikasi. "
        "Baseline angka tersimpan hanya dalam pengujian regresi.", "",
    ]
    path.write_text("\n".join(report), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Bangun laporan agregat Tahap 3 BPPS")
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--tahap2", type=Path, required=True)
    parser.add_argument("--junit", type=Path, required=True)
    args = parser.parse_args()
    config = load_config(args.config)
    rev = config["sources"]["bezetting_bpps"]
    book = load_workbook(args.config.parent / rev["path"], read_only=True, data_only=True)
    try:
        rev_ids = set(read_frame(book, rev, "bezetting_bpps")["nip"])
    finally:
        book.close()
    old, original = inspect_run(args.tahap2, config, args.config, rev_ids)
    manifest, current = inspect_run(args.run, config, args.config, rev_ids)
    require(old["bersama"] == manifest["bersama"] and original == current,
            "Run Tahap 2 berbeda dari run final. Tinjau audit sebelum menerbitkan laporan.")
    reports = args.config.parent / "outputs/reports"
    diagram = args.config.parent / "outputs/visualizations/Data_Pipeline_BPPS_Rev2.png"
    reports.mkdir(parents=True, exist_ok=True)
    diagram.parent.mkdir(parents=True, exist_ok=True)
    validation_report(reports / "Laporan_Validasi_dan_Unit_Testing_BPPS_Rev2.md",
                      manifest, current, args.tahap2, args.run, args.junit)
    render_diagram(diagram, manifest["bersama"], current, config)
    chart = comparison_chart(current)
    analysis_doc(reports / "Laporan_Analisis_Talent_Supply_BPPS_Rev2.docx", manifest, current, chart)
    make_presentation(reports / "Presentasi_Talent_Supply_BPPS_Rev2.pptx", manifest, current, chart, diagram)
    print("Empat artefak agregat Tahap 3 berhasil dibuat.")


if __name__ == "__main__":
    main()
