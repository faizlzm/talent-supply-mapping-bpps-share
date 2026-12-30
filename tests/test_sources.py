from openpyxl import Workbook
import pytest

from src.sources import PipelineError, read_frame

SPEC = {"sheet": "Data", "header_row": 1, "columns": {"nip": "NIP", "nama": "Nama"}}


@pytest.mark.parametrize(("header", "rows", "message"), [
    (["NIP", "Bukan nama"], [], "Kolom wajib"),
    (["NIP", "Nama", "Nama"], [], "Header ganda"),
    (["NIP", "Nama"], [[1, "TOKEN"]], "NIP harus"),
    (["NIP", "Nama"], [[None, "TOKEN"]], "NIP harus"),
    (["NIP", "Nama"], [["0" * 18, "a"], ["0" * 18, "b"]], "NIP duplikat"),
    (["NIP", "Nama"], [["0" * 18, "#REF!"]], "Error Excel"),
])
def test_schema_and_invalid_data(header, rows, message):
    book = Workbook()
    sheet = book.active
    sheet.title = "Data"
    sheet.append(header)
    for row in rows:
        sheet.append(row)
    with pytest.raises(PipelineError, match=message):
        read_frame(book, SPEC, "uji")


def test_empty_sheet_with_headers_is_valid():
    book = Workbook()
    sheet = book.active
    sheet.title = "Data"
    sheet.append(["NIP", "Nama"])
    sheet.append([None, None])
    frame = read_frame(book, SPEC, "uji")
    assert frame.empty and frame.columns.tolist() == ["baris_sumber", "nip", "nama"]


def test_dictionary_sections_detect_swapped_columns():
    book = Workbook()
    sheet = book.active
    sheet.title = "BALAI"
    sheet.append(["Wilayah", "EKSITING", "Kebutuhan"])
    sheet.append([None, "JF PU", "JF PU"])
    spec = {
        "sheet": "BALAI", "header_rows": [1, 2],
        "columns": {"kebutuhan": "B", "eksisting": "C"},
        "expected_headers": {"kebutuhan": "JF PU", "eksisting": "JF PU"},
        "expected_sections": {"kebutuhan": "Kebutuhan", "eksisting": "EKSITING"},
    }
    with pytest.raises(PipelineError, match="Header bagian kamus"):
        read_frame(book, spec, "balai", positional=True)


def test_classification_reference_rejects_conflicting_duplicate(tmp_path):
    from src.sources import read_sources

    path = tmp_path / "klasifikasi.csv"
    path.write_text("jabatan_lengkap,jenis_jf\nJF SINTETIS,JF PU\n jf   sintetis ,JF Non PU\n",
                    encoding="utf-8")
    with pytest.raises(PipelineError, match="duplikat"):
        read_sources({"klasifikasi_jf": {"path": path.name}}, tmp_path)
