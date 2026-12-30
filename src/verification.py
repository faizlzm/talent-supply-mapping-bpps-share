"""Validasi independen atas total dan format workbook."""
from collections import Counter
from fractions import Fraction

import pandas as pd
from openpyxl import load_workbook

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


def verify_output(path, proporsi, scenario, rev_ids, aliases):
    book = load_workbook(path, read_only=True, data_only=False)
    try:
        require(book.sheetnames == SHEETS, "Daftar sheet workbook berbeda dari spesifikasi.")
        data = {name: read_sheet(book[name]) for name in SHEETS}
    finally:
        book.close()
    # Mode non-streaming diperlukan untuk membaca warna tab dari metadata openpyxl.
    design = load_workbook(path, read_only=False, data_only=False)
    try:
        require(all(design[name].sheet_properties.tabColor is not None
                    and design[name].sheet_properties.tabColor.value == "FF92D050"
                    for name in ("Jumlah Perjabatan", "Nama-nama")),
                "Warna tab hijau berbeda dari referensi.")
    finally:
        design.close()

    taken = data["Nama-nama"]
    audit = data["Audit Kandidat"]
    cap = data["Threshold Balai Asal"]
    gap = data["Rekap BPPS"]
    pot = data["Potensi per Unor"]
    per_unor = data["Pengambilan per Unor"]
    positions = data["Jumlah Perjabatan"]
    rate = Fraction(str(proporsi))
    require(taken["NIP"].is_unique and audit["NIP"].is_unique and not set(taken["NIP"]) & rev_ids,
            "NIP terduplikasi atau NIP Rev1 terambil.")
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

    pool_groups = Counter(keys(pool, SOURCE_KEY))
    taken_groups = Counter(keys(taken_origin, SOURCE_KEY))
    origins = keys(cap, SOURCE_KEY)
    require(len(set(origins)) == len(origins) and set(pool_groups) <= set(origins),
            "Kunci kelompok asal tidak unik atau tidak lengkap.")
    for key, row in zip(origins, cap.itertuples(index=False, name=None), strict=True):
        item = dict(zip(cap.columns, row, strict=True))
        active = item["Eksisting awal"] - item["NIP Rev1 pada kelompok"]
        threshold = active * rate.numerator // rate.denominator
        potential = min(threshold, pool_groups[key])
        picked = taken_groups[key]
        require(active >= 0 and 0 <= picked <= potential and
                (item["Eksisting aktif"], item["Threshold"], item["Talenta"], item["Maksimal potensi"],
                 item["Diambil"], item["Sisa potensi"]) ==
                (active, threshold, pool_groups[key], potential, picked, potential - picked),
                "Perhitungan kelompok asal tidak cocok dengan audit.")
    required_types = {"BIDANG PU": "JF PU", "NON BIDANG PU": "JF Non PU"}
    target_counts = Counter(zip(taken["PROVINSI PENUGASAN"], taken["TIPE"].map(required_types), strict=True))
    gap_keys = set(zip(gap["Wilayah BPPS"], gap["Jenis JF"], strict=True))
    require(len(gap_keys) == len(gap) and set(target_counts) <= gap_keys,
            "Kunci GAP tidak unik atau tujuan pengambilan tidak tercatat.")
    for area, kind, demand, existing, initial, picked, remaining in gap[
        ["Wilayah BPPS", "Jenis JF", "Kebutuhan", "Bezetting", "GAP awal", "Diambil", "Sisa GAP"]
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
    no_initial = set(non_gap.loc[non_gap["GAP awal"].eq(0), "Wilayah BPPS"])
    selected_areas = set(non_gap.loc[non_gap["Diambil"].gt(0), "Wilayah BPPS"])
    non_decisions = {str(key): int(value) for key, value in non["Keputusan atau alasan"].value_counts().items()}
    gap_non_total = {key: int(non_gap[value].sum()) for key, value in (
        ("kebutuhan", "Kebutuhan"), ("bezetting", "Bezetting"), ("gap_awal", "GAP awal"),
        ("diambil", "Diambil"), ("sisa_gap", "Sisa GAP"))}
    non_metrics = {
        **gap_non_total, "sumber_berlabel_non_pu": len(non), "talenta": len(non_pool),
        "potensi": int(sum(amount for key, amount in zip(origins, cap["Maksimal potensi"], strict=True)
                       if kind_per_group.get(key) == "JF Non PU")),
        "wilayah_dengan_kandidat": len(areas_with_candidate), "wilayah_dengan_pengambilan": len(selected_areas),
        "kandidat_di_wilayah_gap_awal_nol": int(non_pool["Wilayah tujuan"].isin(no_initial).sum()),
        "gap_di_wilayah_tanpa_kandidat": int(non_gap.loc[
            ~non_gap["Wilayah BPPS"].isin(areas_with_candidate), "GAP awal"].sum()),
        "gap_di_wilayah_dengan_kandidat_tapi_tanpa_pengambilan": int(non_gap.loc[
            non_gap["Wilayah BPPS"].isin(areas_with_candidate - selected_areas), "GAP awal"].sum()),
        "alasan": non_decisions,
    }
    return {
        "talenta": len(pool), "maksimal_potensi": int(cap["Maksimal potensi"].sum()),
        "diambil": len(taken), "sisa_gap": int(gap["Sisa GAP"].sum()), "gap_awal": int(gap["GAP awal"].sum()),
        "bezetting": int(gap["Bezetting"].sum()),
        "alasan": {str(k): int(v) for k, v in audit["Keputusan atau alasan"].value_counts().items()},
        "jenis": {str(k): int(v) for k, v in taken["TIPE"].map(required_types).value_counts().items()},
        "jenjang": {str(k): int(v) for k, v in taken["JENJANG JABATAN"].value_counts().items()},
        "non_pu": non_metrics,
    }
