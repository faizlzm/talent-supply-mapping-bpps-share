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
