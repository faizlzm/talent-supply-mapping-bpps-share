"""Nama tampilan dan definisi kolom workbook BPPS."""
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path


@dataclass(frozen=True)
class Column:
    name: str
    definition: str
    source: str
    kind: str = "Teks"
    unit: str = "—"
    blank: str = "Wajib terisi."


def count(name, definition, source, blank="Wajib terisi, termasuk nol.", unit="Orang"):
    return Column(name, definition, source, "Bilangan bulat", unit, blank)


SOURCE = "Workbook pegawai, sheet Terpilih"
OPTIONAL = "Kosong bila kolom atau nilai tidak tersedia pada sumber."
GROUPED = "Kosong pada lanjutan sel gabungan dan pada total keseluruhan."
KINDS = ("JF PU", "JF Non PU")
RECAP = "Rekap BPPS"
CAPACITY = "Batas Pengambilan Balai Asal"
GUIDE = "Panduan Kolom"
LAYER = "Rekap Layer"

RECAP_METRICS = {
    "kebutuhan": Column("Kebutuhan", "Jumlah kebutuhan BPPS di wilayah dan bidang terkait.", "KAMUS, sheet BALAI, bagian Kebutuhan."),
    "bezetting": Column("Bezetting", "Jumlah pengisi formasi BPPS yang tercatat.", "KAMUS, sheet BALAI, bagian EKSITING."),
    "gap_awal": Column("GAP Awal", "Kebutuhan BPPS yang belum terpenuhi sebelum simulasi.", "MAX(0, Kebutuhan − Bezetting)."),
    "diambil": Column("Diambil", "Jumlah PNS terambil untuk wilayah dan bidang terkait.", "Hitung hasil seleksi pada Nama-nama."),
    "sisa_gap": Column("Sisa GAP", "Kebutuhan BPPS yang masih belum terpenuhi setelah simulasi.", "GAP Awal − Diambil."),
}

UNOR_LABELS = {
    "DIREKTORAT JENDERAL SUMBER DAYA AIR": "SDA",
    "DIREKTORAT JENDERAL BINA MARGA": "BM",
    "DIREKTORAT JENDERAL CIPTA KARYA": "CK",
    "DIREKTORAT JENDERAL BINA KONSTRUKSI": "BK",
}
UNOR_TOTALS = (*UNOR_LABELS.values(), "TOTAL")
POTENTIAL_CATEGORIES = ("JF PU Formasi", "JF PU Non Formasi", "JF Non PU Formasi")
RECAP_GROUPS = {
    "kebutuhan": KINDS,
    "bezetting": KINDS,
    "gap_awal": KINDS,
    "potensi": POTENTIAL_CATEGORIES,
    "diambil": KINDS,
    "sisa_gap": KINDS,
}
RECAP_BREAKDOWNS = ("potensi", "diambil")
RECAP_PATHS = tuple(
    (metric, group, unor)
    for metric, groups in RECAP_GROUPS.items()
    for group in groups
    for unor in (UNOR_TOTALS if metric in RECAP_BREAKDOWNS else ("",))
)


def recap_metric_label(metric):
    return "Potensi" if metric == "potensi" else RECAP_METRICS[metric].name


def recap_group_label(group):
    return "Non JF PU" if group == "JF Non PU" else group


def recap_header_layout():
    """Kembalikan koordinat awal dan akhir serta label setiap blok header."""
    layout = [(1, 1, 3, 1, "Wilayah BPPS")]
    start = 2
    for metric, groups in RECAP_GROUPS.items():
        span = len(UNOR_TOTALS) if metric in RECAP_BREAKDOWNS else 1
        layout.append((1, start, 1, start + span * len(groups) - 1, recap_metric_label(metric)))
        for group in groups:
            layout.append((2, start, 2 if span > 1 else 3, start + span - 1, recap_group_label(group)))
            if span > 1:
                layout.extend((3, start + i, 3, start + i, label) for i, label in enumerate(UNOR_TOTALS))
            start += span
    return layout


DETAIL = {
    "no": count("Nomor", "Nomor urut baris hasil.", "Urutan pengambilan.", unit="Urutan"),
    "nama": Column("Nama Lengkap", "Nama lengkap pegawai.", SOURCE),
    "nip": Column("NIP", "Nomor Induk Pegawai dengan 18 digit.", SOURCE, "Teks 18 digit", "Identitas"),
    "pangkat": Column("Pangkat", "Pangkat pegawai sebagaimana tercatat.", SOURCE, blank=OPTIONAL),
    "golongan": Column("Golongan", "Golongan kepegawaian sebagaimana tercatat.", SOURCE, blank="Kosong bila golongan tidak tercatat."),
    "tmt": Column("Tanggal Mulai Terhitung", "Tanggal mulai terhitung sesuai kolom TMT sumber.", SOURCE, "Tanggal atau teks sumber", blank=OPTIONAL),
    "jabatan_lengkap": Column("Nama Jabatan", "Nama lengkap jabatan fungsional, termasuk jenjang yang tertulis.", SOURCE),
    "jenjang": Column("Jenjang JF", "Jenjang jabatan fungsional setelah normalisasi.", "Kolom JENJANG JABATAN dan padanan di konfigurasi.", blank="Kosong bila jenjang tidak tersedia."),
    "unor_asal": Column("Unor Asal", "Unit organisasi asal pegawai.", SOURCE),
    "balai_asal": Column("Balai Asal", "Balai atau satuan kerja asal pegawai.", SOURCE),
    "provinsi_asal": Column("Provinsi Asal", "Provinsi asal sebagaimana tercatat.", SOURCE, blank=OPTIONAL),
    "jenis_jf": Column("Bidang JF", "Klasifikasi JF PU atau JF Non PU.", "Padanan nama jabatan pada klasifikasi_jf.csv.", blank="Kosong bila padanan tidak tersedia."),
    "predikat_skp": Column("Predikat SKP", "Bagian predikat dari nilai SKP tahun lalu.", "Bagian pertama SKP Tahun Lalu sebelum pemisah.", blank="Kosong bila sumber tidak memuat predikat."),
    "wilayah_tujuan": Column("Wilayah BPPS Tujuan", "Wilayah BPPS yang dipakai sebagai tujuan simulasi.", "Pemetaan Provinsi Asal ke wilayah pada sheet BALAI dan alias konfigurasi.", blank="Kosong bila provinsi tidak tercatat. Wilayah tanpa padanan ditampilkan untuk pemeriksaan."),
    "balai_tujuan": Column("Balai BPPS Tujuan", "Nama Balai BPPS tujuan penugasan.", "Snapshot pegawai dan KAMUS tidak menetapkan nama Balai tujuan per kandidat.", blank="Selalu kosong pada run ini karena data tujuan hanya tersedia pada tingkat wilayah."),
    **{key: Column(key.upper(), f"Nilai sertifikat {key.upper()} sebagaimana tercatat.", SOURCE, "Nilai sumber", blank=OPTIONAL)
       for key in ("pnt", "snt", "bnt", "pbj")},
    "jumlah_sertifikat": count("Jumlah Sertifikat", "Jumlah jenis sertifikat tercatat, dari 0 sampai 4.", "Hitung jenis PNT, SNT, BNT, dan PBJ yang berisi nilai selain placeholder.", unit="Jenis"),
    "usia": Column("Usia", "Usia pegawai yang digunakan untuk pengurutan administratif.", SOURCE, "Bilangan bulat atau teks sumber", "Tahun", "Kosong bila usia tidak tercatat."),
    "layer": count("Layer Prioritas", "Kelompok prioritas. 1 untuk Bertalenta YA, 2 untuk SKP Sangat Baik, 3 untuk SKP Baik dengan sertifikat. Layer diterapkan secara berurutan dan saling lepas.", "Aturan layer yang telah divalidasi.", "Kosong pada audit bila tidak ada layer yang terpenuhi.", "Layer"),
    "indikasi_rangkap": Column("Indikasi Perbendaharaan", "Penanda indikasi jabatan rangkap perbendaharaan.", "Pencocokan pola terhadap Jabatan Rangkap.", "Teks atau logika", blank="Kosong pada Nama-nama bila indikasi tidak ditemukan."),
    "tahun_masuk": Column("Tahun Masuk", "Tahun masuk pegawai sebagaimana tercatat.", SOURCE, "Tahun atau teks sumber", "Tahun", OPTIONAL),
}
COUNTS = {
    "eksisting_pns": count("Eksisting PNS", "Jumlah PNS berjabatan fungsional dalam kelompok asal.", "Hitung NIP unik PNS dalam cakupan eksisting."),
    "eksisting_pppk": count("Eksisting PPPK", "Jumlah PPPK berjabatan fungsional dalam kelompok asal.", "Hitung NIP unik PPPK dalam cakupan eksisting."),
    "eksisting": count("Total Eksisting Balai Asal", "Jumlah PNS dan PPPK dalam cakupan eksisting asal.", "Eksisting PNS + Eksisting PPPK."),
    "threshold": count("Batas Pengambilan ({persentase})", "Batas per kelompok sebelum mempertimbangkan kandidat dan GAP.", "Bulatkan ke bawah proporsi konfigurasi × Total Eksisting Balai Asal pada setiap kelompok, lalu jumlahkan untuk rekap."),
    "talenta": count("Jumlah Kandidat", "Jumlah PNS unik yang memenuhi syarat pada skenario.", "Hitung baris audit dengan Urutan Prioritas."),
    "maksimal_potensi": count("Maksimal Potensi", "Kapasitas asal yang dapat dipenuhi oleh kandidat skenario sebelum mempertimbangkan GAP.", "MIN(Batas Pengambilan, Jumlah Kandidat) per kelompok asal."),
    "diambil": count("Jumlah Diambil", "Jumlah PNS yang terpilih pada skenario.", "Hitung hasil seleksi pada Nama-nama."),
    "sisa_potensi": count("Sisa Potensi", "Potensi asal yang belum digunakan.", "Maksimal Potensi − Jumlah Diambil."),
}
AUDIT_EXTRA = {
    "baris_sumber": count("Baris Sumber", "Nomor baris asal pegawai pada workbook.", SOURCE, unit="Baris"),
    "kategori": Column("Kategori Formasi JF", "Kategori prioritas berdasarkan bidang dan status formasi.", "Klasifikasi bidang, KAMUS sheet JF, dan ketentuan wilayah khusus.", blank="Kosong bila kategori tidak dapat ditetapkan atau JF Non PU Non Formasi."),
    "wilayah_formasi_khusus": Column("Wilayah Formasi Khusus", "Wilayah yang membatasi status formasi jabatan tertentu.", "Catatan formasi pada KAMUS, sheet JF.", blank="Kosong bila tidak ada pembatasan khusus."),
    "bertalenta": Column("Status Bertalenta", "Label Bertalenta sesuai sumber pegawai.", SOURCE, blank=OPTIONAL),
    "status": Column("Status Pegawai", "Status kepegawaian, seperti PNS atau PPPK.", SOURCE),
    "dalam_eksisting": Column("Dalam Cakupan Eksisting", "Penanda bahwa pegawai termasuk denominator Balai asal.", "Status, jenis jabatan, Unor dan awalan unit kerja sesuai aturan.", "Logika"),
    "wilayah_asal": Column("Wilayah Asal", "Wilayah analisis asal setelah pemetaan provinsi.", "Provinsi Asal dan alias wilayah di konfigurasi.", blank=OPTIONAL),
    "jenjang_sumber": Column("Jenjang JF Sumber", "Jenjang sebelum penerapan padanan.", SOURCE, blank=OPTIONAL),
    "skp": Column("SKP Tahun Lalu", "Isi kolom SKP tahun lalu sebelum pemisahan predikat.", SOURCE, blank=OPTIONAL),
    "konfirmasi_skp": Column("Perlu Konfirmasi SKP", "Penanda Layer 1 dengan predikat SKP tidak tersedia.", "Layer Prioritas dan Predikat SKP.", "Logika"),
    "jabatan_rangkap": Column("Jabatan Rangkap", "Keterangan jabatan rangkap pada snapshot.", SOURCE, blank=OPTIONAL),
    "catatan_mapping": Column("Catatan Pemetaan", "Catatan padanan bidang, formasi, atau wilayah khusus.", "Hasil pemeriksaan klasifikasi dan formasi.", blank="Kosong bila tidak ada catatan pemetaan."),
    "alasan_screening": Column("Alasan Tidak Lolos Penyaringan", "Alasan pertama pegawai tidak memenuhi penyaringan umum.", "Urutan aturan penyaringan kandidat.", blank="Kosong bila lolos penyaringan umum."),
    "urutan_ranking": count("Urutan Prioritas", "Posisi kandidat dalam urutan seleksi skenario.", "Kategori, layer, sertifikat khusus Layer 3, usia, nama dan NIP.", "Kosong bila pegawai berada di luar pool skenario.", "Urutan"),
    "status_seleksi": Column("Status Seleksi", "Diambil, Tidak Diambil, atau Di Luar Pool Kandidat.", "Keputusan akhir dan keanggotaan pool skenario."),
    "alasan_tidak_diambil": Column("Alasan Tidak Diambil", "Alasan eksklusi atau alasan kapasitas dan GAP.", "Keputusan akhir seleksi.", blank="Kosong bila pegawai diambil."),
}
POSITION = {
    "no": Column("Nomor", "Nomor urut wilayah tujuan atau penanda TOTAL.", "Urutan wilayah pada sheet.", "Bilangan bulat atau label TOTAL", "Urutan", "Kosong pada lanjutan sel gabungan."),
    "wilayah_tujuan": Column("Wilayah BPPS Tujuan", "Wilayah tujuan pengambilan.", "Nama-nama.", blank=GROUPED),
    "unor_asal": Column("Unor Asal", "Unit organisasi asal pegawai yang terambil.", "Nama-nama.", blank=GROUPED),
    "balai_asal": Column("Balai Asal", "Balai asal pegawai yang terambil.", "Nama-nama.", blank=GROUPED),
    "subtotal": count("Subtotal Balai Asal", "Jumlah terambil per wilayah, Unor, dan Balai asal.", "Jumlah Diambil pada kelompok wilayah dan Balai. Pada TOTAL berisi jumlah seluruhnya.", "Kosong pada lanjutan sel gabungan."),
    "jabatan_lengkap": Column("Nama Jabatan", "Nama jabatan fungsional yang terambil.", "Nama-nama.", blank="Kosong pada baris TOTAL."),
    "diambil": COUNTS["diambil"],
}
GUIDE_COLUMNS = {
    "sheet": Column("Nama Sheet", "Nama tab yang memuat kolom.", "Skema keluaran workbook."),
    "column": Column("Nama Kolom", "Nama kolom tampilan. Header dua tingkat ditulis sebagai indikator / bidang.", "Header workbook."),
    "definition": Column("Definisi", "Arti informasi dalam kolom.", "Kamus kolom."),
    "source": Column("Sumber Data atau Rumus", "Asal informasi atau cara menghitungnya.", "Kamus kolom."),
    "type": Column("Tipe Data", "Jenis nilai yang ditampilkan.", "Kamus kolom."),
    "unit": Column("Satuan", "Satuan pengukuran atau tanda — bila tidak berlaku.", "Kamus kolom."),
    "blank": Column("Penjelasan Nilai Kosong", "Kapan sel dapat kosong atau nol.", "Kamus kolom."),
}


def schema(proportion, *, expanded_recap=True):
    rate = (Decimal(str(proportion)) * 100).normalize()
    percent = format(rate, "f").replace(".", ",") + "%"
    counts = {**COUNTS, "threshold": replace(COUNTS["threshold"], name=f"Batas Pengambilan ({percent})")}
    audit = {**DETAIL, **AUDIT_EXTRA}
    layer = {**DETAIL, **counts,
             "layer": replace(DETAIL["layer"], kind="Bilangan bulat atau label TOTAL", blank="Wajib terisi."),
             "jenis_jf": Column("Bidang JF", "JF PU, JF Non PU, atau TOTAL untuk gabungan keduanya.", "Bidang JF kandidat dan hasil seleksi."),
             "maksimal_potensi": replace(counts["maksimal_potensi"],
                 source="Untuk setiap kelompok asal, ambil kandidat pertama menurut Urutan Prioritas hingga Maksimal Potensi kelompok, sebelum GAP. Lalu hitung menurut layer dan bidang. Distribusi pengambilan dapat berbeda karena GAP.")}
    recap = {"wilayah_tujuan": Column("Wilayah BPPS Tujuan", "Wilayah analisis BPPS atau label TOTAL.", "Wilayah pada KAMUS, sheet BALAI.")}
    for key, column in RECAP_METRICS.items():
        for kind in KINDS:
            recap[key, kind] = replace(column, name=f"{column.name} / {kind}", kind="Bilangan bulat",
                                       unit="Orang", blank="Wajib terisi, termasuk nol.")
    if expanded_recap:
        recap = {"wilayah_tujuan": replace(recap["wilayah_tujuan"], name="Wilayah BPPS")}
        for metric, group, unor in RECAP_PATHS:
            name = " / ".join(filter(None, (recap_metric_label(metric), recap_group_label(group), unor)))
            if metric == "potensi":
                definition = "Potensi sebelum GAP menurut wilayah BPPS, kategori formasi, dan Unor asal."
                source = ("Untuk tiap kelompok asal, hitung kandidat teratas menurut Urutan Prioritas hingga "
                          "Maksimal Potensi kelompok. Gunakan wilayah tujuan, kategori, dan Unor kandidat. "
                          "Kapasitas tiap kelompok dipakai sekali sebelum penerapan GAP.")
            elif metric == "diambil":
                definition = "Pengambilan aktual menurut wilayah BPPS, bidang JF, dan Unor asal."
                source = "Hitung pegawai terambil pada Nama-nama untuk wilayah, bidang, dan Unor terkait."
            else:
                definition = RECAP_METRICS[metric].definition
                source = RECAP_METRICS[metric].source
            if unor == "TOTAL":
                source += " Jumlahkan SDA, BM, CK, dan BK."
            recap[metric, group, unor] = count(name, definition, source)
    guide = dict(GUIDE_COLUMNS)
    if expanded_recap:
        guide["column"] = replace(guide["column"],
            definition="Nama kolom tampilan. Header bertingkat ditulis sebagai indikator / kelompok / Unor bila tersedia.")
    return {
        RECAP: recap,
        "Potensi per Unor": {"unor_asal": DETAIL["unor_asal"], **{key: counts[key] for key in
            ("eksisting", "threshold", "talenta", "maksimal_potensi")}},
        "Pengambilan per Unor": {"unor_asal": DETAIL["unor_asal"], **{key: counts[key] for key in
            ("maksimal_potensi", "diambil")}},
        CAPACITY: {**{key: DETAIL[key] for key in ("unor_asal", "balai_asal", "jabatan_lengkap", "jenjang")}, **counts},
        "Jumlah Perjabatan": POSITION,
        "Nama-nama": DETAIL,
        "Audit Kandidat": {key: audit[key] for key in (
            "baris_sumber", "nip", "nama", "unor_asal", "balai_asal", "provinsi_asal", "wilayah_tujuan",
            "jabatan_lengkap", "jenjang", "jenis_jf", "kategori", "wilayah_formasi_khusus", "golongan",
            "predikat_skp", "bertalenta", "usia", "status", "dalam_eksisting", "wilayah_asal",
            "jenjang_sumber", "skp", "pnt", "snt", "bnt", "pbj", "jumlah_sertifikat", "layer", "konfirmasi_skp",
            "jabatan_rangkap", "indikasi_rangkap", "catatan_mapping", "alasan_screening", "urutan_ranking",
            "status_seleksi", "alasan_tidak_diambil")},
        LAYER: {key: layer[key] for key in ("layer", "jenis_jf", "talenta", "maksimal_potensi", "diambil")},
        "Validasi": {
            "check": Column("Pemeriksaan atau Metrik", "Nama pemeriksaan atau indikator agregat.", "Validasi pipeline dan ringkasan run."),
            "value": Column("Hasil", "Status lulus atau nilai agregat indikator.", "Validasi pipeline dan ringkasan run.", "Teks atau bilangan bulat", "Orang untuk indikator jumlah"),
        },
        GUIDE: guide,
    }


def dictionary_rows(columns):
    return [(sheet, c.name, c.definition, c.source, c.kind, c.unit, c.blank)
            for sheet, fields in columns.items() for c in fields.values()]


def dictionary_markdown(proportion=0.5):
    columns = schema(proportion)
    rows = dictionary_rows(columns)
    lines = ["# Panduan Kolom Talent Supply Mapping BPPS", "",
             "Panduan ini berlaku untuk workbook kedua skenario. Header Rekap BPPS ditulis sebagai indikator / kelompok / Unor bila tersedia.", ""]
    header = [c.name for key, c in GUIDE_COLUMNS.items() if key != "sheet"]
    for sheet in columns:
        lines.extend([f"## {sheet}", "", "| " + " | ".join(header) + " |",
                      "| " + " | ".join(["---"] * len(header)) + " |"])
        lines.extend("| " + " | ".join(row[1:]) + " |" for row in rows if row[0] == sheet)
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    from .sources import load_config

    config = load_config(Path("config.yaml"))
    Path("docs/data_dictionary.md").write_text(
        dictionary_markdown(config["rules"]["threshold"]["proporsi"]), encoding="utf-8")
