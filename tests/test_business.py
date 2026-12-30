import pandas as pd
import pytest

from conftest import AREA, employee
from src.capacity import gap_table, source_capacity
from src.fulfillment import run_scenario, validate_scenario
from src.talent import prepare_talent


def prepare(rows, config, refs, rev=()):
    return prepare_talent(pd.DataFrame(rows), set(rev), config["rules"], *refs[1:])


@pytest.mark.parametrize(("overrides", "reason"), [
    ({"balai_asal": "Kantor"}, "Unit kerja atau Unor di luar cakupan Balai"),
    ({"unor_asal": "UNIT SINTETIS LAIN"}, "Unit kerja atau Unor di luar cakupan Balai"),
    ({"golongan": None}, "Golongan kosong, perlu konfirmasi"),
    ({"golongan": "IV/a"}, "Golongan di luar cakupan"),
    ({"skp": "Baik || Lengkap"}, "Predikat SKP di luar cakupan"),
    ({"jenis_jabatan": "JABATAN PELAKSANA"}, "Jabatan utama bukan Jabatan Fungsional"),
    ({"status": "PPPK"}, "Status di luar cakupan PNS"),
    ({"bertalenta": None}, "BERTALENTA belum valid"),
    ({"usia": None}, "Usia atau nama belum valid untuk pengurutan"),
    ({}, ""),
])
def test_screening(config, refs, overrides, reason):
    row = prepare([employee(1, **overrides)], config, refs).iloc[0]
    assert row["alasan_screening"] == reason


@pytest.mark.parametrize("area", ["GORONTALO", "SULAWESI UTARA"])
def test_combined_area(config, refs, area):
    rows = prepare([employee(1, provinsi_asal=area)], config, refs)
    assert rows["wilayah_tujuan"].tolist() == [AREA]
    assert rows["provinsi_asal"].tolist() == [area]
    rev = pd.DataFrame([["0" * 18, area, "NON BIDANG PU", None]],
                       columns=["nip", "provinsi_tujuan", "jenis_jf", "balai_tujuan"])
    gap, _, missing = gap_table(refs[0], rev, config["rules"], refs[1], refs[2])
    assert missing == 1
    assert gap.set_index(["wilayah_tujuan", "jenis_jf"]).loc[(AREA, "JF Non PU"), "bezetting"] == 1


@pytest.mark.parametrize(("title", "kind", "province", "category", "eligible"), [
    (" jabatan  sintetis ahli pertama ", "JF BIDANG PU", "GORONTALO", "JF PU Formasi", True),
    ("SIMULASI NON PU TERAMPIL", "JF BIDANG NON PU", "GORONTALO", "JF Non PU Formasi", True),
    ("JABATAN SINTETIS TERAMPIL", "JF BIDANG PU", "GORONTALO", "JF PU Non Formasi", True),
    ("JABATAN SINTETIS TERAMPIL", "JF BIDANG NON PU", "GORONTALO", "", False),
    ("SIMULASI NON PU TERAMPIL", "JF BIDANG PU", "GORONTALO", "JF PU Non Formasi", False),
    ("KHUSUS AHLI MUDA", "JF BIDANG PU", "DKI JAKARTA", "JF PU Formasi", True),
    ("KHUSUS AHLI MUDA", "JF BIDANG PU", "GORONTALO", "JF PU Non Formasi", True),
    ("KHUSUS AHLI PERTAMA", "JF BIDANG PU", "DKI JAKARTA", "JF PU Formasi", True),
    ("KHUSUS AHLI PERTAMA", "JF BIDANG PU", "GORONTALO", "JF PU Non Formasi", True),
])
def test_mapping_exact_and_dki(config, refs, title, kind, province, category, eligible):
    row = prepare([employee(1, jabatan_lengkap=title, kategori_jf=kind, provinsi_asal=province)],
                  config, refs).iloc[0]
    assert row["kategori"] == category
    assert (row["alasan_screening"] == "") == eligible


def test_rev1_and_active_before_candidate_filters(config, refs):
    data = [employee(1), employee(2, skp="BAIK"), employee(3, golongan="IV/a"),
            employee(4, bertalenta="TIDAK"),
            employee(5, jabatan_rangkap="Kuasa Pengguna Anggaran sementara")]
    prepared = prepare(data, config, refs, rev=[data[0]["nip"]])
    cap = source_capacity(prepared, config["rules"]["threshold"]).iloc[0]
    assert (cap["eksisting_awal"], cap["nip_rev1"], cap["eksisting_aktif"], cap["threshold"]) == (5, 1, 4, 2)
    assert prepared.iloc[0]["alasan_screening"] == "Sudah termasuk bezetting Rev1"
    assert not prepared.iloc[3]["alasan_screening"]
    assert bool(prepared.iloc[4]["indikasi_rangkap"])


@pytest.mark.parametrize(("existing", "talent", "threshold", "potential"), [
    (20, 15, 10, 10), (20, 3, 10, 3), (1, 1, 0, 0), (5, 5, 2, 2),
])
def test_floor_and_potential(config, refs, existing, talent, threshold, potential):
    rows = [employee(i, skp="SANGAT BAIK" if i <= talent else "BAIK") for i in range(1, existing + 1)]
    p = prepare(rows, config, refs)
    rules = config["rules"]
    source = source_capacity(p, rules["threshold"])
    gap = refs[0].assign(gap_awal=40, bezetting=0)
    selected, _, cap, _ = run_scenario(p, source, gap, config["scenarios"]["seluruh_jenjang"], rules)
    assert (cap.iloc[0]["threshold"], cap.iloc[0]["maksimal_potensi"], len(selected)) == (
        threshold, potential, potential)


def test_ranking_all_priority_levels(config, refs):
    rows = [
        employee(1, usia=21, nama="A", bertalenta="TIDAK"),
        employee(2, usia=35, nama="A"),
        employee(3, usia=30, nama="B"),
        employee(5, usia=30, nama="A"),
        employee(4, usia=30, nama="A"),
        employee(6, jabatan_lengkap="SIMULASI NON PU TERAMPIL", kategori_jf="JF BIDANG NON PU", usia=20),
        employee(7, jabatan_lengkap="SIMULASI PU TERAMPIL", usia=19),
    ]
    rows += [employee(i, skp="BAIK", **overrides)
             for i, overrides in [
                 *[(k, {}) for k in range(8, 13)],
                 (13, dict(jabatan_lengkap="SIMULASI NON PU TERAMPIL", kategori_jf="JF BIDANG NON PU")),
                 (14, dict(jabatan_lengkap="SIMULASI PU TERAMPIL")),
             ]]
    p = prepare(rows, config, refs)
    rules = config["rules"]
    source = source_capacity(p, rules["threshold"])
    result = run_scenario(p, source, refs[0].assign(gap_awal=40, bezetting=0),
                          config["scenarios"]["seluruh_jenjang"], rules)
    assert result[0]["nip"].map(int).tolist() == [4, 5, 3, 2, 1, 6, 7]


def test_competing_capacity_and_type_specific_gap(config, refs):
    p = prepare([employee(1), employee(2, provinsi_asal="DKI JAKARTA"),
                 employee(3, balai_asal="Balai Sintetis B"),
                 employee(4, balai_asal="Balai Sintetis B", skp="BAIK"),
                 employee(5, jabatan_lengkap="SIMULASI NON PU TERAMPIL", kategori_jf="JF BIDANG NON PU"),
                 employee(6, jabatan_lengkap="SIMULASI NON PU TERAMPIL", kategori_jf="JF BIDANG NON PU")],
                config, refs)
    rules = config["rules"]
    cap = source_capacity(p, rules["threshold"])
    gap = refs[0].assign(gap_awal=[1, 9, 0, 9], bezetting=0)
    scenario = config["scenarios"]["seluruh_jenjang"]
    result = run_scenario(p, cap, gap, scenario, rules)
    selected, audit, origin, target = result
    assert selected["nip"].map(int).tolist() == [1]
    assert origin["diambil"].sum() == target["diambil"].sum() == 1
    assert audit.loc[audit["nip"].eq(employee(2)["nip"]), "keputusan"].item() == "Kapasitas Balai asal habis"
    assert audit.loc[audit["nip"].eq(employee(3)["nip"]), "keputusan"].item() == "GAP BPPS tujuan habis"
    assert all(validate_scenario(*result, pd.DataFrame({"nip": []}), scenario, rules, refs[2]).values())
