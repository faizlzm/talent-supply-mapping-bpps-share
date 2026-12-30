"""Pembacaan Excel lokal, validasi skema, dan checksum."""
from hashlib import file_digest
import re

import pandas as pd
import yaml
from openpyxl import load_workbook
from openpyxl.utils import column_index_from_string


class PipelineError(Exception):
    """Pesan aman untuk terminal, tanpa nilai identitas sumber."""


def require(condition, message):
    if not condition:
        raise PipelineError(message)


def checksum(path):
    with path.open("rb") as file:
        return file_digest(file, "sha256").hexdigest()


def load_config(path):
    with path.open(encoding="utf-8") as file:
        config = yaml.safe_load(file)
    require(isinstance(config, dict) and config.get("version") == 1,
            "Versi atau struktur konfigurasi tidak didukung.")
    require(re.fullmatch(r"[A-Za-z0-9_-]+", config["period"]),
            "Periode harus berupa label direktori yang aman.")
    scenarios = config["scenarios"].values()
    workbooks = [item["workbook"] for item in scenarios]
    require(len(workbooks) == len(set(workbooks)) and all(
        re.fullmatch(r"[A-Za-z0-9_-]+\.xlsx", name) for name in workbooks
    ), "Nama workbook skenario harus unik dan aman.")
    rules = config["rules"]
    eligibility = rules["eligibility"]
    require(norm(eligibility["status"]) == "PNS"
            and {norm(value) for value in eligibility["status_eksisting"]} == {"PNS", "PPPK"},
            "Status kandidat harus PNS dan eksisting asal harus mencakup PNS serta PPPK.")
    certs = rules["sertifikat"]["kolom"]
    require(len(certs) == 4 and set(certs) == {"pnt", "snt", "bnt", "pbj"},
            "Jenis sertifikat harus PNT, SNT, BNT, dan PBJ.")
    proportion = rules["threshold"]["proporsi"]
    require(type(proportion) in (float, int) and 0 <= proportion <= 1,
            "Proporsi threshold harus antara 0 dan 1.")
    internal = config["outputs"]["internal"]
    require(re.fullmatch(r"[A-Za-z0-9_-]+", internal),
            "Nama direktori internal tidak valid.")
    return config


def norm(value):
    return " ".join(str(value).split()).upper() if pd.notna(value) else ""


def normalize(series):
    return series.map(norm)


def read_frame(book, spec, label, positional=False):
    sheet_name = spec["sheet"]
    require(sheet_name in book.sheetnames, f"Sheet sumber tidak tersedia untuk {label}.")
    sheet = book[sheet_name]
    header = max(spec["header_rows"]) if "header_rows" in spec else spec["header_row"]
    cells = next(sheet.iter_rows(min_row=header, max_row=header), ())
    required = spec["columns"]
    optional = spec.get("optional_columns", {})
    if positional:
        positions = {key: column_index_from_string(value) - 1 for key, value in required.items()}
        require(all(i < len(cells) for i in positions.values()),
                f"Struktur kolom kamus berubah pada {label}.")
        expected = spec.get("expected_headers", {})
        require(all(norm(cells[positions[key]].value) == norm(value)
                    for key, value in expected.items()),
                f"Header kamus tidak sesuai konfigurasi pada {label}.")
    else:
        headings = [norm(cell.value) for cell in cells]
        filled = [value for value in headings if value]
        require(len(filled) == len(set(filled)), f"Header ganda pada {label}.")
        require(all(norm(value) in headings for value in required.values()),
                f"Kolom wajib tidak lengkap pada {label}.")
        positions = {key: headings.index(norm(value)) for key, value in
                     {**required, **optional}.items() if norm(value) in headings}
    if spec.get("expected_sections"):
        section = next(sheet.iter_rows(min_row=spec["header_rows"][0], max_row=spec["header_rows"][0]))
        require(all(norm(section[positions[key]].value) == norm(value)
                    for key, value in spec["expected_sections"].items()),
                f"Header bagian kamus tidak sesuai konfigurasi pada {label}.")
    rows = []
    for number, row in enumerate(sheet.iter_rows(min_row=header + 1), header + 1):
        if all(row[i].value in (None, "") for i in positions.values()):
            if "nip" not in positions or not any(c.value not in (None, "") for c in row):
                continue
        record = {"baris_sumber": number}
        for key, i in positions.items():
            cell = row[i]
            require(cell.data_type != "e", f"Error Excel pada {label}, kolom {key}, baris {number}.")
            if key == "nip":
                require(cell.data_type == "s" and isinstance(cell.value, str)
                        and re.fullmatch(r"[0-9]{18}", cell.value),
                        f"NIP harus berupa teks 18 digit pada {label}, baris {number}.")
            record[key] = cell.value
        rows.append(record)
    frame = pd.DataFrame(rows, columns=["baris_sumber", *required, *optional])
    if "nip" in frame:
        require(frame["nip"].is_unique, f"NIP duplikat pada {label}.")
    return frame


def read_sources(specs, root):
    paths = {key: root / source["path"] for key, source in specs.items()}
    require(all(path.is_file() for path in paths.values()), "Berkas sumber tidak lengkap.")
    hashes = {key: checksum(path) for key, path in paths.items()}
    frames = {}
    for key, path in paths.items():
        if key == "klasifikasi_jf":
            mapping = pd.read_csv(path, dtype=str, keep_default_na=False)
            require(list(mapping) == ["jabatan_lengkap", "jenis_jf"],
                    "Skema referensi klasifikasi JF tidak valid.")
            mapping["jabatan_lengkap"] = normalize(mapping["jabatan_lengkap"])
            require(mapping["jabatan_lengkap"].ne("").all() and mapping["jabatan_lengkap"].is_unique
                    and mapping["jenis_jf"].isin(["JF PU", "JF Non PU"]).all(),
                    "Nomenklatur kosong, duplikat, atau jenis JF tidak valid pada referensi.")
            frames[key] = mapping.set_index("jabatan_lengkap")["jenis_jf"].to_dict()
            continue
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            if key == "kamus":
                for dictionary in ("jf", "balai"):
                    frames[dictionary] = read_frame(book, specs[key][dictionary], dictionary, True)
            else:
                frames[key] = read_frame(book, specs[key], key)
        finally:
            book.close()
    return frames, paths, hashes
