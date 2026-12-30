
from openpyxl import Workbook, load_workbook
import pytest
import yaml

from conftest import AREA, ROOT, employee
from main import run
from src.sources import checksum
from src.verification import verify_output

NAMES = ["NO", "NAMA LENGKAP", "NIP", "PANGKAT", "GOLONGAN", "TMT", "NAMA JABATAN",
         "JENJANG JABATAN", "UNIT ORGANISASI", "UNIT KERJA", "PROPINSI", "TIPE", "SKP",
         "PROVINSI PENUGASAN", "BALAI PENUGASAN", "PNT", "SNT", "BNT", "PBJ", "SERTIFIKAT",
         "USIA", "SUMBER", "POTENSI PERBENDAHARAAN", "Tahun Masuk"]
JOBS = ["NO", "PROVINSI PENUGASAN", "UNIT ORGANISASI", "UNIT KERJA", "TOTAL", "NAMA JABATAN", "JUMLAH"]

BASELINE = {
    "bersama": {"bezetting_rev1": 1738, "gap_awal": 1993},
    "seluruh_jenjang": {"talenta": 746, "maksimal_potensi": 518, "diambil": 321, "sisa_gap": 1672},
    "ahli_pertama_terampil": {"talenta": 404, "maksimal_potensi": 310, "diambil": 249, "sisa_gap": 1744},
}
SNAPSHOT = {
    "pegawai": "1e442f32f44975558b663c6877d694388e76277d174b1e7f600024dcb478d867",
    "kamus": "1bcfe043a21ab12aedf498bde5f5a3c94e6cafc7a9034c700f0b55f4aeadeef1",
    "bezetting_bpps": "125c45b3e4d87a4ac20da14db0cf2eddd69eedf32d24bfa047ef2e67ca600d78",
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
    book.save(path)
    book.close()


@pytest.fixture
def local_sources(tmp_path, config):
    sources = config["sources"]
    for key in sources:
        sources[key]["path"] = key + "-sintetis.xlsx"
    spec = sources["pegawai"]
    spec["sheet"] = "Snapshot Sintetis"
    spec["columns"]["bertalenta"] = "PRIORITAS SINTETIS"
    people = [employee(1), employee(2),
              employee(3, jabatan_lengkap="JABATAN SINTETIS AHLI MUDA"),
              employee(4, jabatan_lengkap="JABATAN SINTETIS AHLI MUDA")]
    set_pegawai(tmp_path / spec["path"], spec, people)

    book = Workbook()
    sheet = book.active
    sheet.title = "JF"
    sheet.append(["JF PU", None, None, "NON JF PU"])
    sheet.append(["JABATAN SINTETIS AHLI PERTAMA"])
    sheet.append(["JABATAN SINTETIS AHLI MUDA"])
    areas = book.create_sheet("BALAI")
    areas.append(["BALAI PPS", "Kebutuhan"])
    areas.append([None, "JF PU", "NON JF PU"])
    areas.append([AREA, 12, 6])
    book.save(tmp_path / sources["kamus"]["path"])
    book.close()

    book = Workbook()
    sheet = book.active
    sheet.title = "Nama-nama"
    sheet.append(NAMES)
    jobs = book.create_sheet("Jumlah Perjabatan")
    jobs.append(JOBS)
    for item in (sheet, jobs):
        item.sheet_properties.tabColor = "FF92D050"
    book.save(tmp_path / sources["bezetting_bpps"]["path"])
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
    assert {key: checksum(value) for key, value in files.items()} == hashes
    assert [v["diambil"] for v in first["skenario"].values()] == [2, 1]
    for key, metrics in first["skenario"].items():
        tested = verify_output(tmp_path / folder / metrics["workbook"], 0.50, conf["scenarios"][key],
                               set(), conf["rules"]["wilayah"]["alias"])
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
    assert manifest["bersama"]["pegawai_sumber"] == manifest["bersama"]["bezetting_rev1"] == 0
    assert manifest["bersama"]["gap_awal"] == 18
    for key, result in manifest["skenario"].items():
        assert result["diambil"] == result["talenta"] == result["maksimal_potensi"] == 0
        assert result["sisa_gap"] == 18
        path = tmp_path / folder / result["workbook"]
        assert verify_output(path, 0.5, config["scenarios"][key], set(), config["rules"]["wilayah"]["alias"])["diambil"] == 0


def test_regression_current_snapshot(tmp_path, config):
    for key, spec in config["sources"].items():
        path = ROOT / spec["path"]
        if not path.is_file() or checksum(path) != SNAPSHOT[key]:
            pytest.skip("Snapshot Tahap 2 tidak tersedia; uji sintetis tetap berlaku.")
        spec["path"] = str(path)
    folder, manifest = run(save_config(tmp_path, config))
    assert {key: manifest["bersama"][key] for key in BASELINE["bersama"]} == BASELINE["bersama"]
    for key, expected in BASELINE.items():
        if key != "bersama":
            result = manifest["skenario"][key]
            assert {metric: result[metric] for metric in expected} == expected
            path = tmp_path / folder / result["workbook"]
            book = load_workbook(path, read_only=True)
            try:
                sheet = book["Nama-nama"]
                assert sheet.max_row == expected["diambil"] + 1
            finally:
                book.close()
