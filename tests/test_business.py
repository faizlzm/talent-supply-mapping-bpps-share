import pandas as pd
import pytest

from conftest import AREA, employee
from src.capacity import gap_table, source_capacity
from src.fulfillment import run_scenario, validate_scenario
from src.sources import norm
from src.talent import NON_PU, PU, prepare_talent


def prepare(rows, config, refs, classification=None):
    if classification is None:
        classification = {norm(row["jabatan_lengkap"]): PU for row in rows}
        classification["SIMULASI NON PU TERAMPIL"] = NON_PU
    return prepare_talent(pd.DataFrame(rows), classification, config["rules"], *refs[1:])


@pytest.mark.parametrize(("overrides", "reason"), [
    ({"balai_asal": "Kantor"}, "Unit kerja atau Unor di luar cakupan Balai"),
    ({"unor_asal": "UNIT SINTETIS LAIN"}, "Unit kerja atau Unor di luar cakupan Balai"),
    ({"golongan": None}, "Golongan kosong, perlu konfirmasi"),
    ({"golongan": "IV/a"}, "Golongan di luar cakupan"),
    ({"bertalenta": "TIDAK", "skp": "Baik || Lengkap"}, "Tidak memenuhi salah satu layer"),
    ({"jenis_jabatan": "JABATAN PELAKSANA"}, "Jabatan utama bukan Jabatan Fungsional"),
    ({"status": "PPPK"}, "Status di luar cakupan PNS"),
    ({"bertalenta": None}, ""),
    ({"bertalenta": "BELUM DINILAI"}, ""),
    ({"usia": None}, "Usia atau nama belum valid untuk pengurutan"),
    ({"jenjang": None}, "Jenjang jabatan kosong atau tidak terpetakan"),
    ({}, ""),
])
def test_screening(config, refs, overrides, reason):
    row = prepare([employee(1, **overrides)], config, refs).iloc[0]
    assert row["alasan_screening"] == reason


@pytest.mark.parametrize(("given", "expected"), [
    ("PELAKSANA TERAMPIL", "TERAMPIL"), ("PELAKSANA LANJUTAN (MAHIR)", "MAHIR"),
])
def test_level_uses_column(config, refs, given, expected):
    row = prepare([employee(1, jenjang=given)], config, refs).iloc[0]
    assert row["jenjang"] == expected
    assert row["jenjang_sumber"] == given


@pytest.mark.parametrize("area", ["GORONTALO", "SULAWESI UTARA"])
def test_combined_area_and_gap_from_kamus(config, refs, area):
    rows = prepare([employee(1, provinsi_asal=area)], config, refs)
    assert rows["wilayah_tujuan"].tolist() == [AREA]
    assert rows["provinsi_asal"].tolist() == [area]
    gap = gap_table(refs[0]).set_index(["wilayah_tujuan", "jenis_jf"])
    assert tuple(gap.loc[(AREA, NON_PU), ["kebutuhan", "bezetting", "gap_awal"]]) == (10, 1, 9)
    assert tuple(gap.loc[(AREA, PU), ["kebutuhan", "bezetting", "gap_awal"]]) == (40, 2, 38)
    assert not gap_table(refs[0].assign(bezetting=100))["gap_awal"].any()


@pytest.mark.parametrize(("title", "kind", "province", "category", "eligible"), [
    (" jabatan  sintetis ahli pertama ", PU, "GORONTALO", "JF PU Formasi", True),
    ("SIMULASI NON PU TERAMPIL", NON_PU, "GORONTALO", "JF Non PU Formasi", True),
    ("JABATAN SINTETIS TERAMPIL", PU, "GORONTALO", "JF PU Non Formasi", True),
    ("JABATAN SINTETIS TERAMPIL", NON_PU, "GORONTALO", "", False),
    ("SIMULASI NON PU TERAMPIL", PU, "GORONTALO", "JF PU Non Formasi", False),
    ("KHUSUS AHLI MUDA", PU, "DKI JAKARTA", "JF PU Formasi", True),
    ("KHUSUS AHLI MUDA", PU, "GORONTALO", "JF PU Non Formasi", True),
    ("KHUSUS AHLI PERTAMA", PU, "DKI JAKARTA", "JF PU Formasi", True),
    ("KHUSUS AHLI PERTAMA", PU, "GORONTALO", "JF PU Non Formasi", True),
])
def test_mapping_exact_and_dki(config, refs, title, kind, province, category, eligible):
    row = prepare([employee(1, jabatan_lengkap=title, provinsi_asal=province)],
                  config, refs, {norm(title): kind}).iloc[0]
    assert row["kategori"] == category
    assert (row["alasan_screening"] == "") == eligible


def test_exclusive_layers_and_certificates(config, refs):
    overrides = [
        dict(pnt="1"), dict(skp="Tidak Ada"), dict(bertalenta="TIDAK", pnt="1", snt="2"),
        dict(bertalenta="TIDAK", skp="BAIK", pnt="1", snt="2", bnt="3", pbj="4"),
        dict(bertalenta="TIDAK", skp="BAIK", pnt=" - ", snt="N/A", bnt=0, pbj="Tidak Ada"),
        dict(bertalenta="TIDAK", skp="KURANG", pnt="1"),
        dict(status="PPPK", pnt="1"),
    ]
    p = prepare([employee(i, **values) for i, values in enumerate(overrides)], config, refs)
    assert p["layer"].tolist() == [1, 1, 2, 3, 0, 0, 0]
    assert p["jumlah_sertifikat"].tolist() == [1, 0, 2, 4, 0, 1, 1]
    assert p["konfirmasi_skp"].tolist() == [False, True, False, False, False, False, False]
    assert p["alasan_screening"].iloc[1] == ""


def test_pppk_only_in_existing_and_potential_bounded_by_pns(config, refs):
    p = prepare([employee(i, status="PNS" if i < 6 else "PPPK",
                          jabatan_rangkap="Kuasa Pengguna Anggaran sementara") for i in range(16)],
                config, refs)
    rules = config["rules"]
    cap = source_capacity(p, rules["threshold"])
    scenario = config["scenarios"]["seluruh_jenjang"]
    result = run_scenario(p, cap, gap_table(refs[0]), scenario, rules)
    selected, audit, origin, _ = result
    assert tuple(origin.loc[0, ["eksisting_pns", "eksisting_pppk", "eksisting", "threshold",
                                "talenta", "maksimal_potensi", "diambil"]]) == (6, 10, 16, 8, 6, 6, 6)
    assert selected["indikasi_rangkap"].all()
    assert selected["status_std"].eq("PNS").all()
    assert audit.loc[audit["status_std"].eq("PPPK"), "urutan_ranking"].isna().all()
    assert all(validate_scenario(*result, scenario, rules, refs[2]).values())


@pytest.mark.parametrize(("existing", "talent", "threshold", "potential"), [
    (20, 15, 10, 10), (20, 3, 10, 3), (1, 1, 0, 0), (5, 5, 2, 2),
])
def test_floor_and_potential(config, refs, existing, talent, threshold, potential):
    rows = [employee(i, bertalenta="TIDAK", skp="SANGAT BAIK" if i <= talent else "BAIK")
            for i in range(1, existing + 1)]
    p = prepare(rows, config, refs)
    rules = config["rules"]
    source = source_capacity(p, rules["threshold"])
    selected, _, cap, _ = run_scenario(p, source, gap_table(refs[0]),
                                       config["scenarios"]["seluruh_jenjang"], rules)
    assert (cap.iloc[0]["threshold"], cap.iloc[0]["maksimal_potensi"], len(selected)) == (
        threshold, potential, potential)


def test_ranking_all_priority_levels(config, refs):
    rows = [
        employee(1, usia=21, nama="A", bertalenta="TIDAK", pnt="1"),
        employee(2, usia=35, nama="A"),
        employee(3, usia=30, nama="B"),
        employee(5, usia=30, nama="A", pnt="1"),
        employee(4, usia=30, nama="A"),
        employee(6, jabatan_lengkap="SIMULASI NON PU TERAMPIL", jenjang="TERAMPIL", usia=20),
        employee(7, jabatan_lengkap="SIMULASI PU TERAMPIL", jenjang="TERAMPIL", usia=19),
        employee(8, usia=19, bertalenta=None),
        employee(9, usia=18, bertalenta="BELUM DINILAI"),
        employee(10, usia=20, bertalenta="TIDAK", skp="BAIK", pnt="1"),
        employee(11, usia=35, bertalenta="TIDAK", skp="BAIK", pnt="1", snt="2"),
    ]
    p = prepare(rows, config, refs)
    rules = config["rules"]
    cap = source_capacity(p, rules["threshold"])
    _, audit, _, _ = run_scenario(p, cap, gap_table(refs[0]), config["scenarios"]["seluruh_jenjang"], rules)
    assert audit.sort_values("urutan_ranking")["nip"].map(int).tolist() == [4, 5, 3, 2, 9, 8, 1, 11, 10, 6, 7]


def test_competing_capacity_and_type_specific_gap(config, refs):
    p = prepare([employee(1), employee(2, provinsi_asal="DKI JAKARTA"),
                 employee(3, balai_asal="Balai Sintetis B"),
                 employee(4, balai_asal="Balai Sintetis B", bertalenta="TIDAK", skp="BAIK"),
                 employee(5, jabatan_lengkap="SIMULASI NON PU TERAMPIL", jenjang="TERAMPIL"),
                 employee(6, jabatan_lengkap="SIMULASI NON PU TERAMPIL", jenjang="TERAMPIL")],
                config, refs)
    rules = config["rules"]
    cap = source_capacity(p, rules["threshold"])
    gap = gap_table(refs[0].assign(kebutuhan=[1, 0, 0, 9], bezetting=0))
    scenario = config["scenarios"]["seluruh_jenjang"]
    result = run_scenario(p, cap, gap, scenario, rules)
    selected, audit, origin, target = result
    assert selected["nip"].map(int).tolist() == [1]
    assert origin["diambil"].sum() == target["diambil"].sum() == 1
    assert audit.iloc[1]["keputusan"] == "Kapasitas Balai dan GAP tujuan habis"
    assert audit.iloc[2]["keputusan"] == "GAP BPPS tujuan habis"
    assert all(validate_scenario(*result, scenario, rules, refs[2]).values())


def test_layer_potential_counts_shared_capacity_once():
    from src.reporting import layer_totals, potential_candidates

    pool = pd.DataFrame([
        ("A", 1, PU, 1), ("A", 2, PU, 2), ("A", 3, PU, 3), ("B", 3, NON_PU, 4),
    ], columns=["kelompok", "layer", "jenis_jf", "urutan_ranking"])
    capacity = pd.DataFrame([("A", 2), ("B", 1)], columns=["kelompok", "maksimal_potensi"])
    selected = pool.iloc[[1, 2, 3]]
    potential = potential_candidates(pool, capacity, ["kelompok"])
    recap = layer_totals(pool, selected, potential).set_index(["layer", "jenis_jf"])
    assert tuple(recap.loc[(1, PU)]) == (1, 1, 0)
    assert tuple(recap.loc[(2, PU)]) == (1, 1, 1)
    assert tuple(recap.loc[(3, PU)]) == (1, 0, 1)
    assert tuple(recap.loc[(3, NON_PU)]) == (1, 1, 1)
    assert tuple(recap.loc[("TOTAL", "TOTAL")]) == (4, 3, 3)
