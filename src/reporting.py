"""Pembuatan workbook internal dan verifikasi hasil setelah ditulis."""
from collections import Counter
from copy import copy
from numbers import Integral, Real

import pandas as pd
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill
from openpyxl.utils import get_column_letter

from .sources import norm, require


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


def plain_sheet(book, name, frame):
    sheet = book.create_sheet(name)
    write_row(sheet, 1, frame.columns)
    for number, row in enumerate(frame.itertuples(index=False, name=None), 2):
        write_row(sheet, number, row)
    for cell in sheet[1]:
        cell.fill = PatternFill("solid", fgColor="234565")
        cell.font = Font(color="FFFFFF", bold=True)
    for i, header in enumerate(frame.columns, 1):
        sample = frame.iloc[:100, i - 1].dropna().astype(str).str.len().tolist()
        sheet.column_dimensions[get_column_letter(i)].width = min(62, max(12, len(header) + 2, *sample))
        if norm(header) == "NIP":
            for row in range(2, sheet.max_row + 1):
                sheet.cell(row, i).number_format = "@"
    sheet.freeze_panes = "A2"
    sheet.auto_filter.ref = sheet.dimensions
    return sheet


def copy_style(destination, source):
    for field in ("font", "fill", "border", "alignment", "number_format", "protection"):
        setattr(destination, field, copy(getattr(source, field)))


def reference_sheet(book, template, expected):
    keys = [norm(cell.value) for cell in template[1]]
    require(keys == expected, "Susunan header sheet hijau Rev1 berbeda dari format yang didukung.")
    sheet = book.create_sheet(template.title)
    write_row(sheet, 1, [cell.value for cell in template[1]])
    sheet.sheet_properties.tabColor = copy(template.sheet_properties.tabColor)
    sheet.row_dimensions[1].height = template.row_dimensions[1].height
    for key, dimension in template.column_dimensions.items():
        output = sheet.column_dimensions[key]
        output.width = dimension.width
        output.min, output.max = dimension.min, dimension.max
    for dest, source in zip(sheet[1], template[1], strict=True):
        copy_style(dest, source)
    sheet.freeze_panes = "A2"
    return sheet


def green_names(book, template, selected, labels):
    fields = {
        "NO": None, "NAMA LENGKAP": "nama", "NIP": "nip", "PANGKAT": "pangkat",
        "GOLONGAN": "golongan", "TMT": "tmt", "NAMA JABATAN": "jabatan_lengkap_sumber",
        "JENJANG JABATAN": "jenjang", "UNIT ORGANISASI": "unor_asal_sumber",
        "UNIT KERJA": "balai_asal_sumber", "PROPINSI": "provinsi_asal", "TIPE": None,
        "SKP": "predikat_skp", "PROVINSI PENUGASAN": "wilayah_tujuan",
        "BALAI PENUGASAN": None, "PNT": "pnt", "SNT": "snt", "BNT": "bnt", "PBJ": "pbj",
        "SERTIFIKAT": None, "USIA": "usia_urut", "SUMBER": "predikat_skp",
        "POTENSI PERBENDAHARAAN": None, "TAHUN MASUK": "tahun_masuk",
    }
    sheet = reference_sheet(book, template, list(fields))
    for number, record in enumerate(selected.to_dict("records"), 1):
        values = {key: record[field] for key, field in fields.items() if field}
        values.update({
            "NO": number, "TIPE": "BIDANG PU" if record["jenis_jf"] == "JF PU" else "NON BIDANG PU",
            "BALAI PENUGASAN": labels.get(record["wilayah_tujuan"]),
            "POTENSI PERBENDAHARAAN": "INDIKASI" if record["indikasi_rangkap"] else None,
        })
        write_row(sheet, number + 1, [values.get(key) for key in fields])
        for dest, source in zip(sheet[number + 1], template[2], strict=True):
            copy_style(dest, source)
        sheet.cell(number + 1, 3).number_format = "@"
    sheet.auto_filter.ref = sheet.dimensions
    return sheet


def green_positions(book, template, selected):
    headers = ["NO", "PROVINSI PENUGASAN", "UNIT ORGANISASI", "UNIT KERJA",
               "TOTAL", "NAMA JABATAN", "JUMLAH"]
    sheet = reference_sheet(book, template, headers)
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
                for dest, source in zip(sheet[sheet.max_row], template[2], strict=True):
                    copy_style(dest, source)
            if sheet.max_row > unit_start:
                for col in (3, 4, 5):
                    sheet.merge_cells(start_row=unit_start, start_column=col,
                                      end_row=sheet.max_row, end_column=col)
        if sheet.max_row > area_start:
            for col in (1, 2):
                sheet.merge_cells(start_row=area_start, start_column=col,
                                  end_row=sheet.max_row, end_column=col)
    write_row(sheet, sheet.max_row + 1, ["TOTAL", None, None, None, len(selected), None, len(selected)])
    for cell in sheet[sheet.max_row]:
        copy_style(cell, template.cell(template.max_row, cell.column))
    return sheet


AUDIT_COLUMNS = {
    "baris_sumber": "Baris sumber", "nip": "NIP", "nama": "Nama", "unor_asal_sumber": "Unor asal",
    "balai_asal_sumber": "Balai asal", "provinsi_asal": "Provinsi asal", "wilayah_tujuan": "Wilayah tujuan",
    "jabatan_lengkap_sumber": "Nama jabatan sumber", "jenjang": "Jenjang", "jenis_jf": "Jenis JF",
    "kategori": "Kategori", "wilayah_formasi_khusus": "Cakupan formasi khusus",
    "golongan": "Golongan", "predikat_skp": "Predikat SKP", "bertalenta": "Bertalenta", "usia": "Usia",
    "dalam_rev1": "NIP ada di Rev1", "dalam_eksisting": "Dalam cakupan eksisting awal",
    "jabatan_rangkap": "Jabatan rangkap sumber", "indikasi_rangkap": "Indikasi perbendaharaan",
    "catatan_mapping": "Catatan mapping", "alasan_screening": "Alasan eksklusi screening",
    "urutan_ranking": "Urutan ranking skenario", "keputusan": "Keputusan atau alasan",
}


def write_workbook(path, template_book, config, selected, audit, source, target, checks, details, labels):
    book = Workbook()
    book.remove(book.active)
    plain_sheet(book, "Rekap BPPS", target.rename(columns={
        "wilayah_tujuan": "Wilayah BPPS", "jenis_jf": "Jenis JF", "kebutuhan": "Kebutuhan",
        "bezetting": "Bezetting", "gap_awal": "GAP awal", "diambil": "Diambil", "sisa_gap": "Sisa GAP",
    }))
    unor = source.groupby("unor_asal")[["eksisting_aktif", "threshold", "talenta",
                                         "maksimal_potensi", "diambil"]].sum()
    unor = unor.reindex([norm(value) for value in config["rules"]["eligibility"]["unor"]], fill_value=0)
    unor.index.name = "Unor asal"
    plain_sheet(book, "Potensi per Unor", unor.drop(columns="diambil").reset_index().rename(columns={
        "eksisting_aktif": "Eksisting aktif", "threshold": "Threshold", "talenta": "Talenta",
        "maksimal_potensi": "Maksimal potensi",
    }))
    plain_sheet(book, "Pengambilan per Unor", unor[["maksimal_potensi", "diambil"]].reset_index()
                .rename(columns={"maksimal_potensi": "Maksimal potensi", "diambil": "Diambil"}))
    plain_sheet(book, "Threshold Balai Asal", source.rename(columns={
        "unor_asal": "Unor asal", "balai_asal": "Balai asal", "jabatan_lengkap": "Nomenklatur jabatan",
        "jenjang": "Jenjang", "eksisting_awal": "Eksisting awal", "nip_rev1": "NIP Rev1 pada kelompok",
        "eksisting_aktif": "Eksisting aktif", "threshold": "Threshold", "talenta": "Talenta",
        "maksimal_potensi": "Maksimal potensi", "diambil": "Diambil", "sisa_potensi": "Sisa potensi",
    }))
    templates = config["outputs"]["reference_sheets"]
    green_positions(book, template_book[templates["perjabatan"]], selected)
    green_names(book, template_book[templates["nama_nama"]], selected, labels)
    plain_sheet(book, "Audit Kandidat", audit[list(AUDIT_COLUMNS)].rename(columns=AUDIT_COLUMNS))
    passed = [(name, "Lulus") for name in checks]
    plain_sheet(book, "Validasi", pd.DataFrame([*passed, *details.items()],
                                             columns=["Pemeriksaan atau metrik", "Hasil"]))
    book.save(path)
    book.close()


def validate_workbook(path, config, selected):
    book = load_workbook(path, read_only=True, data_only=True)
    try:
        sheets = config["outputs"]["reference_sheets"]
        names = list(book[sheets["nama_nama"]].iter_rows(min_row=2))
        require(len(names) == len(selected) and all(row[2].data_type == "s" for row in names)
                and [row[2].value for row in names] == selected["nip"].tolist(),
                "Sheet Nama-nama berbeda dari pilihan pipeline.")
        by_name = Counter((norm(row[13].value), norm(row[8].value), norm(row[9].value), norm(row[6].value))
                          for row in names)
        by_position = Counter()
        area = unor = unit = ""
        rows = book[sheets["perjabatan"]].iter_rows(min_row=2, values_only=True)
        total = None
        for number, province, office, balai, subtotal, title, count in rows:
            if number == "TOTAL":
                total = count
                continue
            area, unor, unit = norm(province) or area, norm(office) or unor, norm(balai) or unit
            by_position[area, unor, unit, norm(title)] += count
        require(total == len(selected) and by_name == by_position,
                "Jumlah Perjabatan berbeda dari Nama-nama per wilayah, asal, atau jabatan.")

        for name in ("Rekap BPPS", "Pengambilan per Unor", "Threshold Balai Asal"):
            rows = book[name].values
            position = next(rows).index("Diambil")
            total = sum(row[position] for row in rows)
            require(total == len(selected), f"Total {name} berbeda dari Nama-nama.")
    finally:
        book.close()
