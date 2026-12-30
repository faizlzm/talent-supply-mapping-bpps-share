"""Pembuatan workbook internal dan verifikasi hasil setelah ditulis."""
from numbers import Integral, Real
from textwrap import wrap

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from .output_schema import (
    CAPACITY, GUIDE, KINDS, LAYER, RECAP, RECAP_METRICS, RECAP_PATHS,
    UNOR_LABELS, dictionary_rows, recap_header_layout, schema,
)
from .sources import norm, require
from .verification import read_recap, verify_output


def cell_value(value):
    if pd.isna(value):
        return None
    if isinstance(value, bool):
        return value
    if isinstance(value, Integral):
        return int(value)
    if isinstance(value, Real) and value % 1 == 0:
        return int(value)
    return value


def write_row(sheet, number, values):
    for column, value in enumerate(values, 1):
        cell = sheet.cell(number, column, cell_value(value))
        if isinstance(cell.value, str):
            cell.data_type = "s"


def emphasize_total(sheet, number):
    for cell in sheet[number]:
        cell.fill = PatternFill("solid", fgColor="17324D")
        cell.font = Font(color="FFFFFF", bold=True)


def plain_sheet(book, name, frame, columns, totals=False):
    sheet = book.create_sheet(name)
    frame = frame[list(columns)].rename(columns={key: c.name for key, c in columns.items()})
    write_row(sheet, 1, frame.columns)
    for number, row in enumerate(frame.itertuples(index=False, name=None), 2):
        write_row(sheet, number, row)
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="234565")
        cell.font = Font(color="FFFFFF", bold=True)
    if totals:
        for number, value in enumerate(frame.iloc[:, 0], 2):
            if value == "TOTAL":
                emphasize_total(sheet, number)
    for i, (header, spec) in enumerate(zip(frame.columns, columns.values(), strict=True), 1):
        sample = frame.iloc[:100, i - 1].dropna().astype(str).str.len().tolist()
        sheet.column_dimensions[get_column_letter(i)].width = min(62, max(12, len(header) + 2, *sample))
        if spec.kind in {"Teks 18 digit", "Bilangan bulat"}:
            for row in range(2, sheet.max_row + 1):
                sheet.cell(row, i).number_format = "@" if spec.kind == "Teks 18 digit" else "#,##0"
        if name == GUIDE:
            for row in range(2, sheet.max_row + 1):
                sheet.cell(row, i).alignment = Alignment(wrap_text=True, vertical="top")
                width = sheet.column_dimensions[get_column_letter(i)].width
                value = str(sheet.cell(row, i).value)
                height = 15 * max(1, len(wrap(value, int(width * 0.85))))
                sheet.row_dimensions[row].height = max(sheet.row_dimensions[row].height or 30, height)
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    return sheet


def recap_sheet(book, target, potential, selected):
    sheet = book.create_sheet(RECAP)
    regions = target["wilayah_tujuan"].drop_duplicates()
    gap = target.set_index(["wilayah_tujuan", "jenis_jf"])
    breakdowns = {}
    for metric, rows, group in (("potensi", potential, "kategori"), ("diambil", selected, "jenis_jf")):
        owners = rows["unor_asal"].map(UNOR_LABELS)
        require(owners.notna().all(), "Unor asal kandidat belum tersedia pada Rekap BPPS.")
        breakdowns[metric] = rows.assign(unor=owners).groupby(["wilayah_tujuan", group, "unor"]).size()
    wide = pd.DataFrame(index=regions)
    for metric, group, unor in RECAP_PATHS:
        if unor == "TOTAL":
            values = wide.loc[:, [(metric, group, label) for label in UNOR_LABELS.values()]].sum(axis=1)
        elif unor:
            index = pd.MultiIndex.from_product([regions, [group], [unor]])
            values = breakdowns[metric].reindex(index, fill_value=0).to_numpy()
        else:
            index = pd.MultiIndex.from_product([regions, [group]])
            values = gap[metric].reindex(index).to_numpy()
        wide[metric, group, unor] = values
    for row, col, end_row, end_col, label in recap_header_layout():
        sheet.cell(row, col, label)
        if (row, col) != (end_row, end_col):
            sheet.merge_cells(start_row=row, start_column=col, end_row=end_row, end_column=end_col)
    for number, row in enumerate(wide.itertuples(), 4):
        write_row(sheet, number, row)
    write_row(sheet, sheet.max_row + 1, ["TOTAL", *wide.sum()])

    colors = {metric: color for metric, color in zip(
        ("kebutuhan", "bezetting", "gap_awal", "potensi", "diambil", "sisa_gap"),
        ("17324D", "234565", "17324D", "1D4162", "244C70", "17324D"), strict=True)}
    centered = Alignment(horizontal="center", vertical="center")
    separator = Side(style="medium", color="7892AB")
    stripe = PatternFill("solid", fgColor="EEF4F9")
    subtotal = PatternFill("solid", fgColor="DFEAF3")
    last_row = sheet.max_row
    for i, path in enumerate([("", "", ""), *RECAP_PATHS], 1):
        metric, _, unor = path
        edge = i == 1 or i == sheet.max_column or metric != RECAP_PATHS[i - 1][0] or unor == "TOTAL"
        for row in range(1, last_row + 1):
            cell = sheet.cell(row, i)
            right = separator if edge else None
            if row <= 3:
                color = "17324D" if unor == "TOTAL" and row == 3 else colors.get(metric, "17324D")
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = Font(color="FFFFFF", bold=True)
                cell.alignment = centered
            elif row == last_row:
                cell.fill = PatternFill("solid", fgColor="17324D")
                cell.font = Font(color="FFFFFF", bold=True)
            elif unor == "TOTAL":
                cell.fill = subtotal
                cell.font = Font(bold=True, color="17324D")
            elif row % 2 == 0:
                cell.fill = stripe
            cell.border = Border(right=right)
            if i > 1 and row > 3:
                cell.number_format = "#,##0"
        sheet.column_dimensions[get_column_letter(i)].width = 12 if i > 1 else max(24, regions.str.len().max() + 3)
    for row in (1, 2, 3, last_row):
        sheet.row_dimensions[row].height = 24
    sheet.freeze_panes = "B4"
    sheet.sheet_view.showGridLines = False
    return sheet


GREEN_FONT = Font(name="Aptos Narrow", size=11)
GREEN_HEADER_FONT = Font(name="Aptos Narrow", size=11, bold=True, color="17324D")
GREEN_HEADER_FILL = PatternFill("solid", fgColor="EAF3DF")
GREEN_GRID = Border(bottom=Side(style="thin", color="D8E2D3"))
GREEN_HEADER_ALIGNMENT = Alignment(horizontal="center", vertical="center", wrap_text=True)
GREEN_ROW_ALIGNMENT = Alignment(vertical="center")
GREEN_WIDTHS = {
    "nama": 46, "nip": 22, "jabatan_lengkap": 63, "unor_asal": 32, "balai_asal": 65,
    "wilayah_tujuan": 28, "provinsi_asal": 28, "balai_tujuan": 40,
}


def green_header(book, title, columns):
    sheet = book.create_sheet(title)
    write_row(sheet, 1, [column.name for column in columns.values()])
    sheet.sheet_properties.tabColor = "FF92D050"
    sheet.row_dimensions[1].height = 30
    for index, (key, column) in enumerate(columns.items(), 1):
        cell = sheet.cell(1, index)
        cell.font = GREEN_HEADER_FONT
        cell.fill = GREEN_HEADER_FILL
        cell.border = GREEN_GRID
        cell.alignment = GREEN_HEADER_ALIGNMENT
        sheet.column_dimensions[get_column_letter(index)].width = max(12, len(column.name) + 3,
                                                                       GREEN_WIDTHS.get(key, 0))
    sheet.freeze_panes = "A2"
    return sheet


def style_green_row(sheet, number, columns):
    for cell, key in zip(sheet[number], columns, strict=True):
        cell.font = GREEN_FONT
        cell.border = GREEN_GRID
        cell.alignment = GREEN_ROW_ALIGNMENT
        if key == "nip":
            cell.number_format = "@"
        elif key in {"no", "jumlah_sertifikat", "usia", "layer", "subtotal", "diambil"}:
            cell.number_format = "0"


def green_names(book, selected, columns):
    sheet = green_header(book, "Nama-nama", columns)
    display = selected.assign(
        no=range(1, len(selected) + 1), balai_tujuan=None,
        jabatan_lengkap=selected["jabatan_lengkap_sumber"], unor_asal=selected["unor_asal_sumber"],
        balai_asal=selected["balai_asal_sumber"], usia=selected["usia_urut"],
        indikasi_rangkap=selected["indikasi_rangkap"].map({True: "INDIKASI"}),
    )
    for number, row in enumerate(display[list(columns)].itertuples(index=False, name=None), 2):
        write_row(sheet, number, row)
        style_green_row(sheet, number, columns)
    sheet.auto_filter.ref = sheet.dimensions
    return sheet


def green_positions(book, selected, columns):
    sheet = green_header(book, "Jumlah Perjabatan", columns)
    area_keys = ["wilayah_tujuan", "unor_asal", "balai_asal"]
    ordered = selected.sort_values([*area_keys, "jabatan_lengkap"], kind="stable")
    for number, (area, area_rows) in enumerate(ordered.groupby("wilayah_tujuan"), 1):
        area_start = sheet.max_row + 1
        for _, unit_rows in area_rows.groupby(["unor_asal", "balai_asal"], sort=False):
            unit_start = sheet.max_row + 1
            for i, (_, jobs) in enumerate(unit_rows.groupby("jabatan_lengkap", sort=False)):
                row = jobs.iloc[0]
                first_area = sheet.max_row + 1 == area_start
                write_row(sheet, sheet.max_row + 1, [
                    number if first_area else None, area if first_area else None,
                    row["unor_asal_sumber"] if i == 0 else None,
                    row["balai_asal_sumber"] if i == 0 else None, len(unit_rows) if i == 0 else None,
                    row["jabatan_lengkap_sumber"], len(jobs),
                ])
                style_green_row(sheet, sheet.max_row, columns)
            if sheet.max_row > unit_start:
                for col in (3, 4, 5):
                    sheet.merge_cells(start_row=unit_start, start_column=col,
                                      end_row=sheet.max_row, end_column=col)
        if sheet.max_row > area_start:
            for col in (1, 2):
                sheet.merge_cells(start_row=area_start, start_column=col,
                                  end_row=sheet.max_row, end_column=col)
    write_row(sheet, sheet.max_row + 1, ["TOTAL", None, None, None, len(selected), None, len(selected)])
    emphasize_total(sheet, sheet.max_row)
    return sheet


def potential_candidates(pool, source, keys):
    """Atribusikan kapasitas kelompok asal menurut urutan kandidat sebelum GAP."""
    ranked = pool.sort_values("urutan_ranking").merge(
        source[[*keys, "maksimal_potensi"]], on=keys, how="left", validate="many_to_one")
    within_capacity = ranked.groupby(keys, sort=False, dropna=False).cumcount().lt(ranked["maksimal_potensi"])
    return ranked.loc[within_capacity]


def layer_totals(pool, selected, potential):
    groups = ["layer", "jenis_jf"]
    summary = pd.concat([
        pool.groupby(groups).size().rename("talenta"),
        potential.groupby(groups).size().rename("maksimal_potensi"),
        selected.groupby(groups).size().rename("diambil"),
    ], axis=1).reindex(pd.MultiIndex.from_product(((1, 2, 3), KINDS), names=groups)).fillna(0).astype(int)
    rows = []
    for layer, block in summary.groupby(level="layer"):
        rows.extend((layer, kind, *values) for (_, kind), values in zip(block.index, block.to_numpy(), strict=True))
        rows.append((layer, "TOTAL", *block.sum()))
    rows.append(("TOTAL", "TOTAL", *summary.sum()))
    return pd.DataFrame(rows, columns=[*groups, *summary.columns])


RUN_LABELS = {
    "pegawai_sumber": "Jumlah Pegawai pada Snapshot", "pegawai_pns": "Jumlah PNS pada Snapshot",
    "pegawai_pppk": "Jumlah PPPK pada Snapshot", "pns_balai": "Eksisting PNS",
    "pppk_balai": "Eksisting PPPK", "eksisting_balai": "Total Eksisting Balai Asal",
    "eksisting_jenis_jf_belum_terpetakan": "Eksisting dengan Bidang JF Belum Terpetakan",
    "kebutuhan": "Kebutuhan", "bezetting": "Bezetting", "gap_awal": "GAP Awal",
    "sisa_gap": "Sisa GAP", "talenta": "Jumlah Kandidat", "maksimal_potensi": "Maksimal Potensi",
    "diambil": "Jumlah Diambil",
}


def write_workbook(path, config, selected, audit, source, target, checks, details):
    columns = schema(config["rules"]["threshold"]["proporsi"])
    book = Workbook()
    book.properties.creator = "Talent Supply Mapping BPPS"
    book.remove(book.active)
    pool = audit.loc[audit["urutan_ranking"].notna()]
    potential = potential_candidates(pool, source, config["rules"]["threshold"]["kunci_kelompok"])
    require(len(potential) == source["maksimal_potensi"].sum(),
            "Potensi sebelum GAP tidak sesuai dengan kapasitas asal.")
    recap_sheet(book, target, potential, selected)
    unor = source.groupby("unor_asal")[["eksisting", "threshold", "talenta", "maksimal_potensi", "diambil"]].sum()
    unor = unor.reindex([norm(value) for value in config["rules"]["eligibility"]["unor"]], fill_value=0)
    unor.loc["TOTAL"] = unor.sum()
    unor = unor.rename_axis("unor_asal").reset_index()
    for name in ("Potensi per Unor", "Pengambilan per Unor"):
        plain_sheet(book, name, unor, columns[name], totals=True)
    plain_sheet(book, CAPACITY, source, columns[CAPACITY])
    green_positions(book, selected, columns["Jumlah Perjabatan"])
    green_names(book, selected, columns["Nama-nama"])

    picked = audit["keputusan"].eq("Diambil")
    status = pd.Series("Di Luar Pool Kandidat", index=audit.index)
    status.loc[pool.index] = "Tidak Diambil"
    status.loc[picked] = "Diambil"
    audit_display = audit.assign(
        jabatan_lengkap=audit["jabatan_lengkap_sumber"], unor_asal=audit["unor_asal_sumber"],
        balai_asal=audit["balai_asal_sumber"], layer=audit["layer"].where(audit["layer"].gt(0)),
        status_seleksi=status, alasan_tidak_diambil=audit["keputusan"].where(~picked),
    )
    plain_sheet(book, "Audit Kandidat", audit_display, columns["Audit Kandidat"])
    layer = layer_totals(pool, selected, potential)
    layer_sheet = plain_sheet(book, LAYER, layer, columns[LAYER], totals=True)
    for number, field in enumerate(layer["jenis_jf"], 2):
        if field == "TOTAL" and layer_sheet.cell(number, 1).value != "TOTAL":
            for cell in layer_sheet[number]:
                cell.font = Font(bold=True)
                cell.fill = PatternFill("solid", fgColor="EEF4F9")

    passed = [(name, "Lulus") for name in checks]
    labels = {**RUN_LABELS, "threshold": columns[CAPACITY]["threshold"].name}
    results = [*passed, *((labels[key], value) for key, value in details.items())]
    plain_sheet(book, "Validasi", pd.DataFrame(results, columns=["check", "value"]), columns["Validasi"])
    plain_sheet(book, GUIDE, pd.DataFrame(dictionary_rows(columns), columns=list(columns[GUIDE])), columns[GUIDE])
    book.save(path)
    book.close()


def validate_workbook(path, config, selected, target, audit, scenario, aliases):
    proportion = config["rules"]["threshold"]["proporsi"]
    verified = verify_output(path, proportion, scenario, None, aliases)
    require(verified["diambil"] == len(selected)
            and verified["talenta"] == audit["urutan_ranking"].notna().sum()
            and verified["sisa_gap"] == target["sisa_gap"].sum(),
            "Total workbook berbeda dari hasil skenario.")
    book = load_workbook(path, read_only=True)
    try:
        names = book["Nama-nama"].values
        header = next(names)
        nip = header.index("NIP")
        name = header.index("Nama Lengkap")
        require([(row[nip], row[name]) for row in names] == list(
            selected[["nip", "nama"]].itertuples(index=False, name=None)),
            "Identitas pada Nama-nama berbeda dari hasil skenario.")
        keys = ["wilayah_tujuan", "jenis_jf"]
        recap = read_recap(book[RECAP]).set_axis([*keys, *RECAP_METRICS], axis=1)
        require(recap.to_dict("records") == recap[keys].merge(
            target, on=keys, how="left", validate="one_to_one")[recap.columns].to_dict("records"),
            "Rekap BPPS berbeda dari nilai KAMUS atau hasil skenario.")
    finally:
        book.close()
