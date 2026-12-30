"""Validasi independen atas total dan format workbook."""
from collections import Counter
from fractions import Fraction

import pandas as pd
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

from .output_schema import (
    CAPACITY, GUIDE, KINDS, LAYER, RECAP, RECAP_BREAKDOWNS, RECAP_GROUPS, RECAP_METRICS,
    RECAP_PATHS, UNOR_LABELS, dictionary_rows, recap_header_layout, schema,
)
from .sources import norm, require

SHEETS = [
    "Rekap BPPS", "Potensi per Unor", "Pengambilan per Unor", "Threshold Balai Asal",
    "Jumlah Perjabatan", "Nama-nama", "Audit Kandidat", "Validasi",
]
PENDING = {
    "Diambil", "GAP BPPS tujuan habis", "Kapasitas Balai asal habis",
    "Kapasitas Balai dan GAP tujuan habis",
}
SOURCE_KEY = ["Unor asal", "Balai asal", "Nomenklatur jabatan", "Jenjang"]
RECAP_TYPES = {"JF PU": "JF PU", "JF Non PU": "Non JF PU"}
RECAP_COLUMNS = ["Wilayah BPPS", "Jenis JF", *(column.name for column in RECAP_METRICS.values())]
LEGACY_RECAP_COLUMNS = {"Wilayah BPPS", "Jenis JF", "Kebutuhan", "Bezetting", "GAP awal", "Diambil", "Sisa GAP"}


def read_sheet(sheet):
    rows = sheet.iter_rows()
    header = [cell.value for cell in next(rows)]
    data = []
    for row in rows:
        require(all(cell.data_type not in {"e", "f"} for cell in row),
                "Workbook hasil memuat formula atau error Excel pada tabel statis.")
        if "NIP" in header:
            nip = row[header.index("NIP")]
            require(nip.data_type == "s" and isinstance(nip.value, str) and len(nip.value) == 18
                    and nip.value.isascii() and nip.value.isdigit(),
                    "NIP workbook bukan teks 18 digit.")
        data.append(tuple(cell.value for cell in row))
    return pd.DataFrame(data, columns=header)


def recap_body(rows):
    contents = list(rows)
    require(len(contents) > 1 and contents[-1][0] == "TOTAL", "Baris TOTAL Rekap BPPS tidak tersedia.")
    regions = [row[0] for row in contents[:-1]]
    require(all(isinstance(area, str) and area.strip() and area != "TOTAL" for area in regions)
            and len(set(regions)) == len(regions), "Wilayah Rekap BPPS kosong atau berulang.")
    require(all(type(value) is int and value >= 0 for _, *values in contents for value in values),
            "Rekap BPPS harus memuat angka bulat nonnegatif, termasuk nol.")
    totals = tuple(sum(column) for column in zip(*(row[1:] for row in contents[:-1]), strict=True))
    require(totals == contents[-1][1:], "Jumlah kolom Rekap BPPS berbeda dari baris TOTAL.")
    return contents


def read_recap_detail(sheet):
    rows = sheet.values
    expected_headers = [[None] * (1 + len(RECAP_PATHS)) for _ in range(3)]
    for row, col, _, _, label in recap_header_layout():
        expected_headers[row - 1][col - 1] = label
    require(all(next(rows, None) == tuple(header) for header in expected_headers),
            "Header tiga tingkat Rekap BPPS tidak sesuai.")
    contents = recap_body(rows)
    detail = pd.DataFrame([row[1:] for row in contents], index=[row[0] for row in contents],
                          columns=pd.MultiIndex.from_tuples(RECAP_PATHS))
    for metric in RECAP_BREAKDOWNS:
        for group in RECAP_GROUPS[metric]:
            require(detail[metric, group, "TOTAL"].eq(detail.loc[:, [
                (metric, group, label) for label in UNOR_LABELS.values()]].sum(axis=1)).all(),
                "Subtotal Rekap BPPS berbeda dari jumlah empat Unor.")
    return detail


def read_recap(sheet, *, archive=False):
    """Baca indikator GAP sebagai satu baris per wilayah dan jenis JF."""
    if sheet.max_column == len(RECAP_PATHS) + 1:
        detail = read_recap_detail(sheet).iloc[:-1]
        records = [
            (area, kind, *(row[metric, kind, "TOTAL" if metric == "diambil" else ""] for metric in RECAP_METRICS))
            for area, row in detail.iterrows() for kind in KINDS
        ]
    else:
        rows = sheet.values
        area = "Wilayah BPPS" if archive else "Wilayah BPPS Tujuan"
        kinds = tuple(RECAP_TYPES.values()) if archive else KINDS
        header = (area, *(cell for column in RECAP_METRICS.values() for cell in (column.name, None)))
        subheader = (None, *kinds * len(RECAP_METRICS))
        require(next(rows, None) == header and next(rows, None) == subheader,
                "Header dua tingkat Rekap BPPS tidak sesuai.")
        records = [
            (area, kind, *values[index::len(KINDS)])
            for area, *values in recap_body(rows)[:-1]
            for index, kind in enumerate(KINDS)
        ]
    return pd.DataFrame(records, columns=RECAP_COLUMNS)


def headers(sheet):
    return tuple(cell.value for cell in sheet[1])


def check_design(book, legacy_recap=False):
    require(all(book[name].sheet_properties.tabColor is not None
                and book[name].sheet_properties.tabColor.value == "FF92D050"
                for name in ("Jumlah Perjabatan", "Nama-nama")),
            "Warna tab hijau berbeda dari referensi.")
    if not legacy_recap:
        recap = book[RECAP]
        expanded = recap.max_column == len(RECAP_PATHS) + 1
        expected_merges = {
            f"{get_column_letter(col)}{row}:{get_column_letter(end_col)}{end_row}"
            for row, col, end_row, end_col, _ in recap_header_layout()
            if (row, col) != (end_row, end_col)
        } if expanded else {"A1:A2", "B1:C1", "D1:E1", "F1:G1", "H1:I1", "J1:K1"}
        require({str(item) for item in recap.merged_cells.ranges} == expected_merges
                and recap.freeze_panes == ("B4" if expanded else "B3"),
                "Penggabungan header atau freeze panes Rekap BPPS tidak sesuai.")


def standard_data(book, proportion):
    expanded = book[RECAP].max_column == len(RECAP_PATHS) + 1
    columns = schema(proportion, expanded_recap=expanded)
    require(book.sheetnames == list(columns), "Daftar sheet workbook berbeda dari spesifikasi.")
    for name, fields in columns.items():
        sheet = book[name]
        require(sheet.freeze_panes is not None, "Freeze panes belum tersedia pada salah satu sheet.")
        if name != RECAP:
            require(headers(sheet) == tuple(c.name for c in fields.values()), f"Header {name} tidak sesuai.")
    require(list(book[GUIDE].values)[1:] == dictionary_rows(columns),
            "Panduan Kolom tidak lengkap atau berbeda dari definisi.")
    data = {}
    for name in columns:
        if name in {RECAP, GUIDE}:
            continue
        table = read_sheet(book[name])
        if "NIP" in table.columns:
            nip_column = table.columns.get_loc("NIP") + 1
            require(all(book[name].cell(i, nip_column).number_format == "@"
                        for i in range(2, len(table) + 2)), "Format kolom NIP bukan teks.")
        for index, spec in enumerate(columns[name].values()):
            if spec.kind == "Bilangan bulat":
                require(all(cell.value is None or cell.value == "TOTAL" or type(cell.value) is int
                            for row in book[name].iter_rows(min_row=2, min_col=index + 1, max_col=index + 1)
                            for cell in row), "Terdapat nilai hitungan yang tersimpan sebagai teks.")
        data[name] = table.set_axis(list(columns[name]), axis=1)

    names = data["Nama-nama"]
    audit = data["Audit Kandidat"]
    cap = data[CAPACITY]
    layer = data[LAYER]
    pot = data["Potensi per Unor"]
    per_unor = data["Pengambilan per Unor"]
    ranked = audit.loc[audit["urutan_ranking"].notna()].sort_values("urutan_ranking")
    picked = ranked.loc[ranked["status_seleksi"].eq("Diambil")]
    require(ranked["status_seleksi"].isin(["Diambil", "Tidak Diambil"]).all()
            and audit.loc[audit["urutan_ranking"].isna(), "status_seleksi"].eq("Di Luar Pool Kandidat").all()
            and audit["alasan_tidak_diambil"].isna().equals(audit["status_seleksi"].eq("Diambil"))
            and ranked["status"].map(norm).eq("PNS").all()
            and ranked["layer"].isin([1, 2, 3]).all()
            and ranked["jenis_jf"].isin(KINDS).all(),
            "Status seleksi, alasan, bidang, atau layer pada audit tidak konsisten.")
    fields = ["nip", "nama", "jumlah_sertifikat", "layer", "jenis_jf"]
    require(list(picked[fields].itertuples(index=False, name=None))
            == list(names[fields].itertuples(index=False, name=None)),
            "Identitas, bidang JF, layer, atau sertifikat pada Nama-nama berbeda dari audit.")

    keys = ["unor_asal", "balai_asal", "jabatan_lengkap", "jenjang"]
    capacity = {tuple(map(norm, row[:-1])): row[-1]
                for row in cap[[*keys, "maksimal_potensi"]].itertuples(index=False, name=None)}
    available = capacity.copy()
    counts = Counter()
    potential_recap = Counter()
    audited = [*keys, "layer", "jenis_jf", "status_seleksi", "wilayah_tujuan", "kategori"]
    for row in ranked[audited].itertuples(index=False, name=None):
        key = tuple(map(norm, row[:len(keys)]))
        level, kind, status, region, category = row[len(keys):]
        require(key in available, "Kelompok kandidat tidak ditemukan pada tabel batas pengambilan.")
        counts[level, kind, "talenta"] += 1
        if available[key] > 0:
            available[key] -= 1
            counts[level, kind, "maksimal_potensi"] += 1
            potential_recap[region, category, UNOR_LABELS.get(key[0])] += 1
        if status == "Diambil":
            counts[level, kind, "diambil"] += 1
    metrics = ["talenta", "maksimal_potensi", "diambil"]
    expected = []
    for level in (1, 2, 3):
        expected.extend((level, kind, *(counts[level, kind, metric] for metric in metrics)) for kind in KINDS)
        expected.append((level, "TOTAL", *(sum(counts[level, kind, metric] for kind in KINDS) for metric in metrics)))
    expected.append(("TOTAL", "TOTAL", *cap[metrics].sum()))
    require(list(layer.itertuples(index=False, name=None)) == expected
            and all(type(cell.value) is int for row in book[LAYER].iter_rows(min_row=2, min_col=3) for cell in row),
            "Rekap Layer tidak sesuai audit, kapasitas asal, atau hasil pengambilan.")

    if expanded:
        detail = read_recap_detail(book[RECAP])
        selected_recap = Counter(
            (region, kind, UNOR_LABELS.get(norm(unor))) for region, kind, unor in
            names[["wilayah_tujuan", "jenis_jf", "unor_asal"]].itertuples(index=False, name=None))
        for metric, expected_counts, expected_total in (
            ("potensi", potential_recap, cap["maksimal_potensi"].sum()),
            ("diambil", selected_recap, len(names)),
        ):
            columns_unor = [(group, label) for group in RECAP_GROUPS[metric] for label in UNOR_LABELS.values()]
            actual = Counter({
                (region, *column): int(amount)
                for region, row in detail[metric].iloc[:-1].iterrows()
                for column in columns_unor
                if (amount := row[column])
            })
            require(actual == expected_counts and sum(actual.values()) == expected_total,
                    f"Rincian {metric} Rekap BPPS berbeda dari kapasitas kandidat atau Nama-nama.")

    for table in (pot, per_unor):
        metrics_unor = table.columns.drop("unor_asal").tolist()
        body = table.iloc[:-1].set_index("unor_asal")
        expected_unor = cap.groupby("unor_asal")[metrics_unor].sum()
        require(body.index.is_unique and set(expected_unor.index) <= set(body.index)
                and body.to_dict() == expected_unor.reindex(body.index, fill_value=0).to_dict()
                and table.iloc[-1].tolist() == ["TOTAL", *body.sum()],
                "Rekap dan total per Unor berbeda dari kapasitas asal.")
    for name in (RECAP, LAYER, "Potensi per Unor", "Pengambilan per Unor", "Jumlah Perjabatan"):
        require(all(cell.font.bold for cell in book[name][book[name].max_row]),
                "Baris TOTAL tidak ditandai secara visual.")

    # Selaraskan struktur standar untuk merekonsiliasi grup dengan aturan yang juga dipakai untuk arsip.
    audit = audit.assign(keputusan=audit["alasan_tidak_diambil"].fillna("Diambil"))
    rename = {
        "Nama-nama": {"nip": "NIP", "nama": "NAMA LENGKAP", "jenjang": "JENJANG JABATAN",
                      "provinsi_asal": "PROPINSI", "wilayah_tujuan": "PROVINSI PENUGASAN", "jenis_jf": "TIPE",
                      "unor_asal": "UNIT ORGANISASI", "balai_asal": "UNIT KERJA", "jabatan_lengkap": "NAMA JABATAN",
                      "jumlah_sertifikat": "SERTIFIKAT", "layer": "SUMBER"},
        "Audit Kandidat": {"nip": "NIP", "status": "Status pegawai", "jenis_jf": "Jenis JF",
                           "keputusan": "Keputusan atau alasan", "jabatan_lengkap": "Nama jabatan sumber",
                           "jumlah_sertifikat": "Jumlah sertifikat", "layer": "Layer", "urutan_ranking": "Urutan ranking skenario",
                           "dalam_eksisting": "Dalam cakupan eksisting asal", "wilayah_tujuan": "Wilayah tujuan",
                           "unor_asal": "Unor asal", "balai_asal": "Balai asal", "jenjang": "Jenjang"},
        "Threshold Balai Asal": {**dict(zip(keys, SOURCE_KEY, strict=True)), "eksisting_pns": "Eksisting PNS",
                                 "eksisting_pppk": "Eksisting PPPK", "eksisting": "Eksisting", "threshold": "Threshold",
                                 "talenta": "Talenta", "maksimal_potensi": "Maksimal potensi", "diambil": "Diambil",
                                 "sisa_potensi": "Sisa potensi"},
        "Jumlah Perjabatan": {"wilayah_tujuan": "PROVINSI PENUGASAN", "unor_asal": "UNIT ORGANISASI",
                             "balai_asal": "UNIT KERJA", "jabatan_lengkap": "NAMA JABATAN",
                             "subtotal": "TOTAL", "diambil": "JUMLAH"},
    }
    old_unor = {"unor_asal": "Unor asal", "maksimal_potensi": "Maksimal potensi", "diambil": "Diambil"}
    frames = {
        "Nama-nama": names.assign(jenis_jf=names["jenis_jf"].map({"JF PU": "BIDANG PU", "JF Non PU": "NON BIDANG PU"}),
                                  layer=names["layer"].map(lambda value: f"LAYER {value}")),
        "Audit Kandidat": audit, "Threshold Balai Asal": cap, "Jumlah Perjabatan": data["Jumlah Perjabatan"],
    }
    return {**{key: frame.rename(columns=rename[key]) for key, frame in frames.items()},
            "Potensi per Unor": pot.iloc[:-1].rename(columns=old_unor),
            "Pengambilan per Unor": per_unor.iloc[:-1].rename(columns=old_unor)}


def verify_output(path, proporsi, scenario, rev_ids, aliases):
    book = load_workbook(path, data_only=False)
    try:
        recap = book[RECAP]
        if GUIDE in book.sheetnames:
            gap = read_recap(recap)
            check_design(book)
            data = standard_data(book, proporsi)
        else:
            require(book.sheetnames == SHEETS, "Daftar sheet workbook arsip berbeda dari spesifikasi.")
            legacy_recap = set(next(recap.values, ())) == LEGACY_RECAP_COLUMNS
            gap = (read_sheet(recap).rename(columns={"GAP awal": "GAP Awal"})
                   if legacy_recap else read_recap(recap, archive=True))
            check_design(book, legacy_recap)
            data = {name: read_sheet(book[name]) for name in SHEETS[1:]}
    finally:
        book.close()

    taken = data["Nama-nama"]
    audit = data["Audit Kandidat"]
    cap = data["Threshold Balai Asal"]
    pot = data["Potensi per Unor"]
    per_unor = data["Pengambilan per Unor"]
    positions = data["Jumlah Perjabatan"]
    rate = Fraction(str(proporsi))
    require(taken["NIP"].is_unique and audit["NIP"].is_unique, "NIP terduplikasi.")
    current = "Eksisting PNS" in cap
    if not current:
        require(not set(taken["NIP"]) & rev_ids, "NIP Rev1 terambil pada workbook arsip.")
    require(set(taken["NIP"]) == set(audit.loc[audit["Keputusan atau alasan"].eq("Diambil"), "NIP"]),
            "NIP pengambilan berbeda dari audit.")
    if scenario["jenjang_kandidat"] is not None:
        require(taken["JENJANG JABATAN"].isin(scenario["jenjang_kandidat"]).all(),
                "Jenjang hasil tidak sesuai skenario.")
    require(taken["PROPINSI"].map(norm).replace(aliases).eq(taken["PROVINSI PENUGASAN"]).all(),
            "Wilayah tujuan tidak sama dengan wilayah asal terpetakan.")

    pool = audit.loc[audit["Keputusan atau alasan"].isin(PENDING)].copy()
    pool["Nomenklatur jabatan"] = pool["Nama jabatan sumber"]
    taken_origin = taken.rename(columns=dict(zip(
        ["UNIT ORGANISASI", "UNIT KERJA", "NAMA JABATAN", "JENJANG JABATAN"], SOURCE_KEY, strict=True)))

    def keys(frame, columns):
        return [tuple(norm(value) for value in row) for row in frame[columns].itertuples(index=False, name=None)]

    if current:
        require(pool["Status pegawai"].map(norm).eq("PNS").all() and pool["Layer"].isin([1, 2, 3]).all(),
                "Pool workbook memuat status atau layer tidak valid.")
        ranked = pool.sort_values("Urutan ranking skenario")
        picked = ranked.loc[ranked["Keputusan atau alasan"].eq("Diambil")]
        require(ranked["Urutan ranking skenario"].tolist() == list(range(1, len(ranked) + 1))
                and picked["NIP"].tolist() == taken["NIP"].tolist()
                and picked["Jumlah sertifikat"].tolist() == taken["SERTIFIKAT"].tolist()
                and picked["Layer"].map(lambda layer: f"LAYER {int(layer)}").tolist() == taken["SUMBER"].tolist(),
                "Ranking, layer, atau sertifikat pada Nama-nama berbeda dari audit.")
        scoped = audit.loc[audit["Dalam cakupan eksisting asal"].eq(True)].copy()
        scoped["Nomenklatur jabatan"] = scoped["Nama jabatan sumber"]
        existing_groups = Counter(zip(keys(scoped, SOURCE_KEY), scoped["Status pegawai"].map(norm), strict=True))

    pool_groups = Counter(keys(pool, SOURCE_KEY))
    taken_groups = Counter(keys(taken_origin, SOURCE_KEY))
    origins = keys(cap, SOURCE_KEY)
    require(len(set(origins)) == len(origins) and set(pool_groups) <= set(origins),
            "Kunci kelompok asal tidak unik atau tidak lengkap.")
    for key, row in zip(origins, cap.itertuples(index=False, name=None), strict=True):
        item = dict(zip(cap.columns, row, strict=True))
        if current:
            pns, pppk = existing_groups[key, "PNS"], existing_groups[key, "PPPK"]
            require((pns, pppk) == (item["Eksisting PNS"], item["Eksisting PPPK"]),
                    "Komposisi eksisting kelompok asal berbeda dari audit.")
            active = pns + pppk
            total_label = "Eksisting"
        else:
            active = item["Eksisting awal"] - item["NIP Rev1 pada kelompok"]
            total_label = "Eksisting aktif"
        threshold = active * rate.numerator // rate.denominator
        potential = min(threshold, pool_groups[key])
        picked = taken_groups[key]
        require(active >= 0 and 0 <= picked <= potential and
                (item[total_label], item["Threshold"], item["Talenta"], item["Maksimal potensi"],
                 item["Diambil"], item["Sisa potensi"]) ==
                (active, threshold, pool_groups[key], potential, picked, potential - picked),
                "Perhitungan kelompok asal tidak cocok dengan audit.")
    if current:
        require({key for key, _ in existing_groups} == set(origins),
                "Kelompok eksisting workbook tidak lengkap.")
    required_types = {"BIDANG PU": "JF PU", "NON BIDANG PU": "JF Non PU"}
    target_counts = Counter(zip(taken["PROVINSI PENUGASAN"], taken["TIPE"].map(required_types), strict=True))
    gap_keys = set(zip(gap["Wilayah BPPS"], gap["Jenis JF"], strict=True))
    require(len(gap_keys) == len(gap) and set(target_counts) <= gap_keys,
            "Kunci GAP tidak unik atau tujuan pengambilan tidak tercatat.")
    for area, kind, demand, existing, initial, picked, remaining in gap[
        RECAP_COLUMNS
    ].itertuples(index=False, name=None):
        require(initial == max(0, demand - existing) and picked == target_counts[area, kind]
                and remaining == initial - picked and remaining >= 0,
                "Rumus GAP atau pengambilan wilayah dan tipe berbeda dari rincian.")
    take_unor = Counter(taken["UNIT ORGANISASI"].map(norm))
    pot_unor = cap.groupby("Unor asal")["Maksimal potensi"].sum().to_dict()
    require(all(count == take_unor[norm(unor)] and potential == pot_unor.get(norm(unor), 0)
                for unor, potential, count in per_unor.itertuples(index=False, name=None))
            and all(potential == pot_unor.get(norm(unor), 0) for unor, potential in
                    pot[["Unor asal", "Maksimal potensi"]].itertuples(index=False, name=None))
            and per_unor["Diambil"].sum() == len(taken),
            "Rekap per Unor tidak cocok dengan rincian.")
    details = positions.iloc[:-1].copy()
    dimensions = ["PROVINSI PENUGASAN", "UNIT ORGANISASI", "UNIT KERJA", "NAMA JABATAN"]
    for col in dimensions[:3]:
        details[col] = details[col].ffill()
    names_by_job = Counter(keys(taken, dimensions))
    positions_by_job = Counter()
    for key, count in zip(keys(details, dimensions), details["JUMLAH"], strict=True):
        positions_by_job[key] += count
    require(names_by_job == positions_by_job and positions.iloc[-1]["JUMLAH"] == len(taken)
            and positions.iloc[-1]["TOTAL"] == len(taken),
            "Jumlah Perjabatan berbeda dari Nama-nama.")
    subtotals = Counter(key[:3] for key in keys(taken, dimensions))
    for key, subtotal in zip(keys(details, dimensions[:3]), details["TOTAL"], strict=True):
        if pd.notna(subtotal):
            require(subtotal == subtotals[key], "Subtotal Jumlah Perjabatan berbeda dari Nama-nama.")

    kind_per_group = dict(zip(keys(pool, SOURCE_KEY), pool["Jenis JF"], strict=True))
    non = audit.loc[audit["Jenis JF"].eq("JF Non PU")]
    non_pool = pool.loc[pool["Jenis JF"].eq("JF Non PU")]
    non_gap = gap.loc[gap["Jenis JF"].eq("JF Non PU")]
    areas_with_candidate = set(non_pool["Wilayah tujuan"])
    no_initial = set(non_gap.loc[non_gap["GAP Awal"].eq(0), "Wilayah BPPS"])
    selected_areas = set(non_gap.loc[non_gap["Diambil"].gt(0), "Wilayah BPPS"])
    non_decisions = {str(key): int(value) for key, value in non["Keputusan atau alasan"].value_counts().items()}
    gap_non_total = {key: int(non_gap[value].sum()) for key, value in (
        ("kebutuhan", "Kebutuhan"), ("bezetting", "Bezetting"), ("gap_awal", "GAP Awal"),
        ("diambil", "Diambil"), ("sisa_gap", "Sisa GAP"))}
    non_metrics = {
        **gap_non_total, "sumber_berlabel_non_pu": len(non), "talenta": len(non_pool),
        "potensi": int(sum(amount for key, amount in zip(origins, cap["Maksimal potensi"], strict=True)
                       if kind_per_group.get(key) == "JF Non PU")),
        "wilayah_dengan_kandidat": len(areas_with_candidate), "wilayah_dengan_pengambilan": len(selected_areas),
        "kandidat_di_wilayah_gap_awal_nol": int(non_pool["Wilayah tujuan"].isin(no_initial).sum()),
        "gap_di_wilayah_tanpa_kandidat": int(non_gap.loc[
            ~non_gap["Wilayah BPPS"].isin(areas_with_candidate), "GAP Awal"].sum()),
        "gap_di_wilayah_dengan_kandidat_tapi_tanpa_pengambilan": int(non_gap.loc[
            non_gap["Wilayah BPPS"].isin(areas_with_candidate - selected_areas), "GAP Awal"].sum()),
        "alasan": non_decisions,
    }
    return {
        "talenta": len(pool), "maksimal_potensi": int(cap["Maksimal potensi"].sum()),
        "diambil": len(taken), "sisa_gap": int(gap["Sisa GAP"].sum()), "gap_awal": int(gap["GAP Awal"].sum()),
        "bezetting": int(gap["Bezetting"].sum()),
        "alasan": {str(k): int(v) for k, v in audit["Keputusan atau alasan"].value_counts().items()},
        "jenis": {str(k): int(v) for k, v in taken["TIPE"].map(required_types).value_counts().items()},
        "jenjang": {str(k): int(v) for k, v in taken["JENJANG JABATAN"].value_counts().items()},
        "non_pu": non_metrics,
    }


def compare_session_one(previous_path, current_path):
    """Bandingkan identitas, urutan kandidat, dan keputusan tanpa mengeluarkan data personal."""
    previous = load_workbook(previous_path, read_only=True, data_only=True)
    current = load_workbook(current_path, read_only=True, data_only=True)
    try:
        old_detail = read_sheet(previous["Nama-nama"])
        new_detail = read_sheet(current["Nama-nama"])
        fields = {
            "NIP": "NIP", "NAMA LENGKAP": "Nama Lengkap", "NAMA JABATAN": "Nama Jabatan",
            "JENJANG JABATAN": "Jenjang JF", "UNIT ORGANISASI": "Unor Asal", "UNIT KERJA": "Balai Asal",
            "PROPINSI": "Provinsi Asal", "PROVINSI PENUGASAN": "Wilayah BPPS Tujuan",
            "BALAI PENUGASAN": "Balai BPPS Tujuan", "SERTIFIKAT": "Jumlah Sertifikat",
            "SUMBER": "Layer Prioritas", "TIPE": "Bidang JF",
        }
        old_detail["SUMBER"] = old_detail["SUMBER"].map({"LAYER 1": 1, "LAYER 2": 2, "LAYER 3": 3})
        old_detail["TIPE"] = old_detail["TIPE"].map({"BIDANG PU": "JF PU", "NON BIDANG PU": "JF Non PU"})
        require(old_detail[list(fields)].rename(columns=fields).equals(new_detail[list(fields.values())]),
                "Identitas, urutan, atau rincian pegawai terambil berubah dari Sesi 1.")

        old_audit = read_sheet(previous["Audit Kandidat"])
        new_audit = read_sheet(current["Audit Kandidat"])
        audit_fields = {
            "Baris sumber": "Baris Sumber", "NIP": "NIP", "Nama": "Nama Lengkap", "Status pegawai": "Status Pegawai",
            "Nama jabatan sumber": "Nama Jabatan", "Jenjang": "Jenjang JF", "Jenis JF": "Bidang JF",
            "Kategori": "Kategori Formasi JF", "Jumlah sertifikat": "Jumlah Sertifikat", "Layer": "Layer Prioritas",
            "Urutan ranking skenario": "Urutan Prioritas", "Keputusan atau alasan": "Keputusan atau alasan",
        }
        old_audit["Layer"] = old_audit["Layer"].where(old_audit["Layer"].gt(0))
        new_audit["Keputusan atau alasan"] = new_audit["Alasan Tidak Diambil"].fillna("Diambil")
        require(old_audit[list(audit_fields)].rename(columns=audit_fields).equals(new_audit[list(audit_fields.values())]),
                "Identitas, urutan prioritas, atau keputusan pada audit berubah dari Sesi 1.")
    finally:
        previous.close()
        current.close()
