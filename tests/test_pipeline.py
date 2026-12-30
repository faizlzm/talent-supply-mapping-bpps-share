from io import BytesIO
from xml.etree import ElementTree
from zipfile import ZipFile

from openpyxl import Workbook, load_workbook
import pytest
import yaml

from conftest import AREA, ROOT, employee
from main import run
from src.output_schema import (
    CAPACITY, GUIDE, KINDS, LAYER, RECAP_BREAKDOWNS, RECAP_GROUPS, UNOR_LABELS,
    dictionary_markdown, dictionary_rows, schema,
)
from src.reporting import green_header
from src.sources import PipelineError, checksum, norm, read_sources
from src.verification import read_recap, read_recap_detail, verify_output

BASELINE = {
    "bersama": {"pegawai_sumber": 14927, "pegawai_pns": 6639, "pegawai_pppk": 8288,
               "pns_balai": 4919, "pppk_balai": 7535, "eksisting_balai": 12454,
               "kebutuhan": 3731, "bezetting": 889, "gap_awal": 2842},
    "seluruh_jenjang": {"talenta": 2371, "maksimal_potensi": 1843, "diambil": 1363, "sisa_gap": 1479},
    "ahli_pertama_terampil": {"talenta": 1274, "maksimal_potensi": 1211, "diambil": 1040, "sisa_gap": 1802},
}
LAYERS = {"seluruh_jenjang": (257, 997, 109), "ahli_pertama_terampil": (61, 892, 87)}
SNAPSHOT = {
    "pegawai": "e5b0b5ac160595a110f2bd36734b2d63060e130146761adb21b76cf3d13e0bf1",
    "kamus": "1bcfe043a21ab12aedf498bde5f5a3c94e6cafc7a9034c700f0b55f4aeadeef1",
}


def save_config(folder, config):
    path = folder / "config.yaml"
    path.write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")
    return path


def set_pegawai(path, spec, rows):
    book = Workbook()
    sheet = book.active
    sheet.title = spec["sheet"]
    sheet.append(list(spec["columns"].values()))
    for row in rows:
        sheet.append([row[k] for k in spec["columns"]])
    ignored = book.create_sheet("Sheet1")
    ignored.append(["BARIS DI LUAR SNAPSHOT"])
    book.save(path)
    book.close()


@pytest.fixture
def local_sources(tmp_path, config):
    sources = config["sources"]
    for key in ("pegawai", "kamus"):
        sources[key]["path"] = key + "-sintetis.xlsx"
    sources["klasifikasi_jf"]["path"] = "jenis-sintetis.csv"
    (tmp_path / sources["klasifikasi_jf"]["path"]).write_text(
        "jabatan_lengkap,jenis_jf\nJABATAN SINTETIS AHLI PERTAMA,JF PU\n"
        "JABATAN SINTETIS AHLI MUDA,JF PU\n", encoding="utf-8")
    spec = sources["pegawai"]
    spec["sheet"] = "Snapshot Sintetis"
    spec["columns"]["bertalenta"] = "PRIORITAS SINTETIS"
    people = [employee(1), employee(2),
              employee(3, jabatan_lengkap="JABATAN SINTETIS AHLI MUDA", jenjang="AHLI MUDA"),
              employee(4, jabatan_lengkap="JABATAN SINTETIS AHLI MUDA", jenjang="AHLI MUDA")]
    set_pegawai(tmp_path / spec["path"], spec, people)

    book = Workbook()
    sheet = book.active
    sheet.title = "JF"
    sheet.append(["JF PU", None, None, "NON JF PU"])
    sheet.append(["JABATAN SINTETIS AHLI PERTAMA"])
    sheet.append(["JABATAN SINTETIS AHLI MUDA"])
    areas = book.create_sheet("BALAI")
    areas.append(["BALAI PPS", "Kebutuhan", None, "EKSITING"])
    areas.append([None, "JF PU", "NON JF PU", "JF PU", "NON JF PU"])
    areas.append([AREA, 12, 6, 1, 0])
    book.save(tmp_path / sources["kamus"]["path"])
    book.close()

    config["period"] = "uji"
    return save_config(tmp_path, config), people, config


def test_reusability_and_output(local_sources, tmp_path):
    path, people, conf = local_sources
    files = {key: tmp_path / value["path"] for key, value in conf["sources"].items()}
    hashes = {key: checksum(value) for key, value in files.items()}
    folder, first = run(path)
    original_path = tmp_path / folder / first["skenario"]["seluruh_jenjang"]["workbook"]
    saved_hash = checksum(original_path)
    copied, rerun = run(path)
    assert copied != folder and checksum(original_path) == saved_hash
    assert rerun["input"] == first["input"]
    assert set(first["input"]) == {"pegawai", "kamus", "klasifikasi_jf"}
    assert {key: checksum(value) for key, value in files.items()} == hashes
    assert [v["diambil"] for v in first["skenario"].values()] == [2, 1]
    assert first["bersama"]["eksisting_balai"] == 4 and first["bersama"]["bezetting"] == 1
    book = load_workbook(original_path, read_only=True)
    try:
        assert next(book["Nama-nama"].iter_rows(min_row=2, values_only=True))[2] == people[0]["nip"]
    finally:
        book.close()
    for key, metrics in first["skenario"].items():
        tested = verify_output(tmp_path / folder / metrics["workbook"], 0.50, conf["scenarios"][key],
                               None, conf["rules"]["wilayah"]["alias"])
        assert tested["diambil"] == metrics["diambil"]
    people += [employee(5), employee(6)]
    set_pegawai(files["pegawai"], conf["sources"]["pegawai"], people)
    new_hashes = {key: checksum(value) for key, value in files.items()}
    _, grown = run(path)
    assert grown["bersama"]["pegawai_sumber"] == 6
    assert [v["diambil"] for v in grown["skenario"].values()] == [3, 2]
    conf["rules"]["threshold"]["proporsi"] = 0.25
    save_config(tmp_path, conf)
    _, reduced = run(path)
    assert [v["diambil"] for v in reduced["skenario"].values()] == [1, 1]
    assert {key: checksum(value) for key, value in files.items()} == new_hashes
    assert checksum(original_path) == saved_hash


def test_pipeline_supports_empty_valid_input(local_sources, tmp_path):
    config_path, _, config = local_sources
    spec = config["sources"]["pegawai"]
    set_pegawai(tmp_path / spec["path"], spec, [])
    folder, manifest = run(config_path)
    assert manifest["bersama"]["pegawai_sumber"] == 0
    assert manifest["bersama"]["bezetting"] == 1
    assert manifest["bersama"]["gap_awal"] == 17
    for key, result in manifest["skenario"].items():
        assert result["diambil"] == result["talenta"] == result["maksimal_potensi"] == 0
        assert result["sisa_gap"] == 17
        path = tmp_path / folder / result["workbook"]
        assert verify_output(path, 0.5, config["scenarios"][key], None, config["rules"]["wilayah"]["alias"])["diambil"] == 0


def test_recap_scenarios_have_separate_gap_balances(local_sources, tmp_path):
    config_path, _, config = local_sources
    kamus_path = tmp_path / config["sources"]["kamus"]["path"]
    book = load_workbook(kamus_path)
    try:
        sheet = book["BALAI"]
        sheet["B3"] = 2
        sheet.append(["DKI JAKARTA", 0, 2, 0, 0])
        book.save(kamus_path)
    finally:
        book.close()

    folder, manifest = run(config_path)
    for key, result in manifest["skenario"].items():
        assert result["diambil"] == 1
        path = tmp_path / folder / result["workbook"]
        book = load_workbook(path, read_only=True)
        try:
            recap = read_recap(book["Rekap BPPS"])
            assert list(recap.itertuples(index=False, name=None)) == [
                (AREA, "JF PU", 2, 1, 1, 1, 0), (AREA, "JF Non PU", 6, 0, 6, 0, 6),
                ("DKI JAKARTA", "JF PU", 0, 0, 0, 0, 0),
                ("DKI JAKARTA", "JF Non PU", 2, 0, 2, 0, 2),
            ]
        finally:
            book.close()
        assert verify_output(path, 0.5, config["scenarios"][key], None,
                             config["rules"]["wilayah"]["alias"])["sisa_gap"] == 8


def test_recap_unor_and_potential_before_gap(local_sources, tmp_path):
    config_path, _, config = local_sources
    unors = config["rules"]["eligibility"]["unor"]
    specs = config["sources"]
    rows = [
        employee(1, unor_asal=unors[0], usia=25, provinsi_asal="DKI JAKARTA"),
        employee(2, unor_asal=unors[0], usia=30),
        employee(3, unor_asal=unors[1]), employee(4, unor_asal=unors[1]),
        employee(5, unor_asal=unors[2], jabatan_lengkap="SINTETIS PU NON FORMASI"),
        employee(6, unor_asal=unors[2], jabatan_lengkap="SINTETIS PU NON FORMASI"),
        employee(7, unor_asal=unors[3], jabatan_lengkap="SINTETIS NON PU FORMASI"),
        employee(8, unor_asal=unors[3], jabatan_lengkap="SINTETIS NON PU FORMASI"),
    ]
    set_pegawai(tmp_path / specs["pegawai"]["path"], specs["pegawai"], rows)
    lookup = tmp_path / specs["klasifikasi_jf"]["path"]
    with lookup.open("a", encoding="utf-8") as stream:
        stream.write("SINTETIS PU NON FORMASI,JF PU\nSINTETIS NON PU FORMASI,JF Non PU\n")

    kamus = tmp_path / specs["kamus"]["path"]
    book = load_workbook(kamus)
    try:
        book["BALAI"].append(["DKI JAKARTA", 0, 0, 0, 0])
        book["JF"]["D2"] = "SINTETIS NON PU FORMASI"
        book.save(kamus)
    finally:
        book.close()

    folder, manifest = run(config_path)
    key = "seluruh_jenjang"
    path = tmp_path / folder / manifest["skenario"][key]["workbook"]
    book = load_workbook(path)
    try:
        sheet = book["Rekap BPPS"]
        detail = read_recap_detail(sheet)
        assert detail.loc["DKI JAKARTA", ("potensi", "JF PU Formasi", "SDA")] == 1
        assert detail.loc[AREA, ("potensi", "JF PU Formasi", "SDA")] == 0
        assert detail.loc[AREA, ("diambil", "JF PU", "SDA")] == 1
        assert detail.loc[AREA, ("potensi", "JF PU Formasi", "BM")] == 1
        assert detail.loc[AREA, ("potensi", "JF PU Non Formasi", "CK")] == 1
        assert detail.loc[AREA, ("potensi", "JF Non PU Formasi", "BK")] == 1
        assert detail.loc[AREA, ("diambil", "JF PU", "TOTAL")] == 3
        assert detail.loc[AREA, ("diambil", "JF Non PU", "TOTAL")] == 1
        assert manifest["skenario"][key]["maksimal_potensi"] == manifest["skenario"][key]["diambil"] == 4

        verify_args = (0.5, config["scenarios"][key], None, config["rules"]["wilayah"]["alias"])
        wrong_subtotal = tmp_path / "subtotal-salah.xlsx"
        for row in (4, sheet.max_row):
            sheet[f"AA{row}"] = 4
        book.save(wrong_subtotal)
        with pytest.raises(PipelineError, match="jumlah empat Unor"):
            verify_output(wrong_subtotal, *verify_args)
        wrong_potential = tmp_path / "potensi-salah.xlsx"
        for row in (4, sheet.max_row):
            sheet[f"AA{row}"] = 3
            sheet[f"I{row}"] = 0
            sheet[f"J{row}"] = 1
        book.save(wrong_potential)
        with pytest.raises(PipelineError, match="Rincian potensi"):
            verify_output(wrong_potential, *verify_args)
        wrong_picked = tmp_path / "diambil-salah.xlsx"
        for row in (4, sheet.max_row):
            sheet[f"I{row}"] = 1
            sheet[f"J{row}"] = 0
            sheet[f"X{row}"] = 0
            sheet[f"Z{row}"] = 1
        book.save(wrong_picked)
        with pytest.raises(PipelineError, match="Rincian diambil"):
            verify_output(wrong_picked, *verify_args)
    finally:
        book.close()


def test_read_recap_supports_legacy_two_level_headers():
    book = Workbook()
    recap = book.active
    recap.append(["Wilayah BPPS", "Kebutuhan", None, "Bezetting", None,
                  "GAP Awal", None, "Diambil", None, "Sisa GAP", None])
    recap.append([None, *("JF PU", "Non JF PU") * 5])
    counts = (12, 6, 1, 0, 11, 6, 2, 0, 9, 6)
    recap.append([AREA, *counts])
    recap.append(["TOTAL", *counts])
    assert read_recap(recap, archive=True)["Sisa GAP"].tolist() == [9, 6]


def test_dictionary_markdown_is_generated_from_schema():
    path = ROOT / "docs/data_dictionary.md"
    assert path.read_text(encoding="utf-8") == dictionary_markdown()


def test_empty_generated_layout_has_only_public_headers():
    template = Workbook()
    template.remove(template.active)
    columns = schema(0.50)
    for name in ("Jumlah Perjabatan", "Nama-nama"):
        sheet = green_header(template, name, columns[name])
        assert list(sheet.values) == [tuple(column.name for column in columns[name].values())]
        assert sheet.sheet_state == "visible"
        assert sheet.sheet_properties.tabColor.value == "FF92D050"
        assert set(sheet.row_dimensions) == {1}
        assert not any(dimension.hidden for dimension in sheet.column_dimensions.values())
    archive = BytesIO()
    template.save(archive)
    template.close()
    with ZipFile(archive) as package:
        assert set(package.namelist()) == {
            "docProps/app.xml", "docProps/core.xml", "xl/theme/theme1.xml",
            "xl/worksheets/sheet1.xml", "xl/worksheets/sheet2.xml", "xl/styles.xml",
            "_rels/.rels", "xl/workbook.xml", "xl/_rels/workbook.xml.rels", "[Content_Types].xml",
        }
        metadata = ElementTree.fromstring(package.read("docProps/core.xml"))
        properties = {item.tag.rsplit("}", 1)[-1]: item.text for item in metadata}
        assert properties.pop("creator") == "openpyxl"
        assert set(properties) <= {"created", "modified"}


def test_workbook_schema_and_invalid_edits(local_sources, tmp_path):
    path, _, conf = local_sources
    folder, manifest = run(path)
    key = "seluruh_jenjang"
    workbook = tmp_path / folder / manifest["skenario"][key]["workbook"]
    book = load_workbook(workbook)
    try:
        assert book.sheetnames == list(schema(0.5))
        assert list(book[GUIDE].values)[1:] == dictionary_rows(schema(0.5))
        assert all(sheet.freeze_panes is not None for sheet in book)
        assert not any("rev1" in str(cell.value).casefold()
                       for sheet in book for cell in sheet[1])
        assert book["Nama-nama"]["C2"].number_format == "@"
        assert book["Nama-nama"]["T2"].value == 0
        assert book["Nama-nama"]["V2"].value == 1
        assert list(book[LAYER].values)[-1] == ("TOTAL", "TOTAL", 4, 2, 2)
        verify_args = (0.5, conf["scenarios"][key], None, conf["rules"]["wilayah"]["alias"])
        book[LAYER]["D2"] = 99
        incorrect_layer = tmp_path / "layer-salah.xlsx"
        book.save(incorrect_layer)
        with pytest.raises(PipelineError, match="Rekap Layer"):
            verify_output(incorrect_layer, *verify_args)
        book[GUIDE].delete_rows(2)
        missing_definition = tmp_path / "definisi-kurang.xlsx"
        book.save(missing_definition)
        with pytest.raises(PipelineError, match="Panduan Kolom"):
            verify_output(missing_definition, *verify_args)
    finally:
        book.close()


def test_regression_current_snapshot(tmp_path, config):
    for key, spec in config["sources"].items():
        path = ROOT / spec["path"]
        if not path.is_file() or (key in SNAPSHOT and checksum(path) != SNAPSHOT[key]):
            pytest.skip("Snapshot benchmark tidak tersedia; uji sintetis tetap berlaku.")
        spec["path"] = str(path)
    frames, _, _ = read_sources(config["sources"], ROOT)
    assert len(frames["pegawai"]) == 14927
    assert frames["pegawai"]["nip"].is_unique
    assert frames["pegawai"]["nip"].str.fullmatch(r"[0-9]{18}").all()
    assert set(frames) == {"pegawai", "jf", "balai", "klasifikasi_jf"}
    demand = frames["balai"]
    regions = demand["wilayah"].map(norm).tolist()
    assert len(regions) == 33
    aliases = config["rules"]["wilayah"]["alias"]

    folder, manifest = run(save_config(tmp_path, config))
    assert {key: manifest["bersama"][key] for key in BASELINE["bersama"]} == BASELINE["bersama"]
    thresholds = []
    for key, scenario in config["scenarios"].items():
        expected = BASELINE[key]
        result = manifest["skenario"][key]
        assert {metric: result[metric] for metric in expected} == expected
        assert tuple(result["diambil_per_layer"].values()) == LAYERS[key]
        path = tmp_path / folder / result["workbook"]
        checked = verify_output(path, 0.5, scenario, None, aliases)
        assert {metric: checked[metric] for metric in expected} == expected
        book = load_workbook(path)
        try:
            recap = book["Rekap BPPS"]
            assert recap.max_column == 34
            header, subheader, units, *body, total = recap.values
            assert [value for value in header if value is not None] == [
                "Wilayah BPPS", "Kebutuhan", "Bezetting", "GAP Awal", "Potensi", "Diambil", "Sisa GAP"]
            assert [value for value in subheader if value is not None] == [
                *("JF PU", "Non JF PU") * 3, "JF PU Formasi", "JF PU Non Formasi", "JF Non PU Formasi",
                *("JF PU", "Non JF PU") * 2]
            assert [value for value in units if value is not None] == ["SDA", "BM", "CK", "BK", "TOTAL"] * 5
            assert [row[0] for row in body] == regions
            assert total == ("TOTAL", *(sum(column) for column in list(zip(*body, strict=True))[1:]))
            assert recap.freeze_panes == "B4"
            assert recap["A1"].fill.fgColor.rgb[-6:] == "17324D"
            assert recap["B2"].font.color.rgb[-6:] == "FFFFFF"
            assert recap.cell(recap.max_row, 1).font.bold
            assert recap["B4"].number_format == "#,##0"
            assert recap["L4"].font.bold
            columns = ["kebutuhan_jf_pu", "kebutuhan_jf_non_pu", "eksisting_jf_pu", "eksisting_jf_non_pu"]
            for row, values in zip(body, demand[columns].itertuples(index=False, name=None), strict=True):
                assert row[1:5] == values
            detail = read_recap_detail(recap)
            for metric in RECAP_BREAKDOWNS:
                for group in RECAP_GROUPS[metric]:
                    units = [(metric, group, label) for label in UNOR_LABELS.values()]
                    assert detail[metric, group, "TOTAL"].eq(detail.loc[:, units].sum(axis=1)).all()
            assert sum(detail.loc["TOTAL", ("potensi", group, "TOTAL")] for group in RECAP_GROUPS["potensi"]) == expected["maksimal_potensi"]
            thresholds.append(list(book[CAPACITY].iter_rows(
                min_row=2, max_col=8, values_only=True)))
        finally:
            book.close()
    assert thresholds[0] == thresholds[1]
