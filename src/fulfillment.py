"""Pengambilan deterministik dengan dua batas yang dijalankan bersamaan."""
from collections import Counter

from .sources import normalize, require


def run_scenario(pegawai, capacity, gap, scenario, rules):
    origins = rules["threshold"]["kunci_kelompok"]
    destinations = rules["gap"]["kunci_tujuan"]
    ranking = rules["ranking"]
    audit = pegawai.copy()
    audit["keputusan"] = audit["alasan_screening"]
    allowed = scenario["jenjang_kandidat"]
    if allowed is not None:
        outside = ~audit["jenjang"].isin(allowed)
        audit.loc[audit["keputusan"].eq("") & outside, "keputusan"] = "Jenjang di luar skenario"
    pool = audit.loc[audit["keputusan"].eq("")].copy()
    counts = pool.groupby(origins).size().rename("talenta").reset_index()
    source = capacity.merge(counts, on=origins, how="left", validate="one_to_one")
    source["talenta"] = source["talenta"].fillna(0).astype(int)
    require(source["talenta"].sum() == len(pool), "Ada kandidat tanpa kelompok eksisting asal.")
    source["maksimal_potensi"] = source[["threshold", "talenta"]].min(axis=1)
    remainder_source = source.set_index(origins)["maksimal_potensi"].to_dict()
    remainder_gap = gap.set_index(destinations)["gap_awal"].to_dict()

    pool["prioritas_kategori"] = pool["kategori"].map({k: i for i, k in enumerate(ranking["kategori"])})
    require(pool["prioritas_kategori"].notna().all(), "Urutan kategori belum lengkap.")
    pool["prioritas_sertifikat"] = -pool["jumlah_sertifikat"].where(pool["layer"].eq(3), 0)
    tie_columns = {"usia": "usia_urut", "nama": "nama_urut", "nip": "nip"}
    pool = pool.sort_values(["prioritas_kategori", "layer", "prioritas_sertifikat",
                             *[tie_columns[k] for k in ranking["tie_breakers"]]])
    chosen = []
    decisions = {}
    for row in pool.itertuples():
        origin = tuple(getattr(row, key) for key in origins)
        destination = tuple(getattr(row, key) for key in destinations)
        has_capacity = remainder_source[origin] > 0
        has_gap = remainder_gap[destination] > 0
        if has_capacity and has_gap:
            chosen.append(row.Index)
            remainder_source[origin] -= 1
            remainder_gap[destination] -= 1
            decisions[row.Index] = "Diambil"
        elif not has_capacity and not has_gap:
            decisions[row.Index] = "Kapasitas Balai dan GAP tujuan habis"
        elif not has_capacity:
            decisions[row.Index] = "Kapasitas Balai asal habis"
        else:
            decisions[row.Index] = "GAP BPPS tujuan habis"
    if decisions:
        audit.loc[list(decisions), "keputusan"] = list(decisions.values())
    audit["urutan_ranking"] = {index: number for number, index in enumerate(pool.index, 1)}
    selected = pool.loc[chosen].copy()
    source["diambil"] = (source["maksimal_potensi"]
                         - source.set_index(origins).index.map(remainder_source))
    source["sisa_potensi"] = source["maksimal_potensi"] - source["diambil"]
    target = gap.copy()
    target["sisa_gap"] = target.set_index(destinations).index.map(remainder_gap)
    target["diambil"] = target["gap_awal"] - target["sisa_gap"]
    return selected, audit, source, target


def validate_scenario(selected, audit, source, target, scenario, rules, aliases):
    origins = rules["threshold"]["kunci_kelompok"]
    destinations = rules["gap"]["kunci_tujuan"]
    counted_source = Counter(selected[origins].itertuples(index=False, name=None))
    counted_target = Counter(selected[destinations].itertuples(index=False, name=None))
    allowed = scenario["jenjang_kandidat"]
    restricted = selected.loc[selected["kategori"].eq("JF PU Formasi")
                              & selected["wilayah_formasi_khusus"].ne("")]
    pool = audit.loc[audit["urutan_ranking"].notna()]
    checks = {
        "NIP unik pada input dan hasil": audit["nip"].is_unique and selected["nip"].is_unique,
        "Pool dan hasil hanya PNS": pool["status_std"].eq("PNS").all() and selected["status_std"].eq("PNS").all(),
        "Pool dan hasil memiliki layer valid": pool["layer"].isin([1, 2, 3]).all()
        and selected["layer"].isin([1, 2, 3]).all(),
        "Di dalam threshold dan potensi kelompok asal": (
            source["diambil"].le(source["maksimal_potensi"]).all()
            and source["maksimal_potensi"].le(source["threshold"]).all()
            and source["sisa_potensi"].ge(0).all()),
        "Di dalam GAP wilayah dan jenis JF": (
            target["diambil"].le(target["gap_awal"]).all() and target["sisa_gap"].ge(0).all()),
        "Rekap kelompok asal sesuai NIP terambil": all(
            counted_source[key] == amount for key, amount in source.set_index(origins)["diambil"].items()),
        "Rekap GAP sesuai NIP terambil": all(
            counted_target[key] == amount for key, amount in target.set_index(destinations)["diambil"].items()),
        "GAP awal sesuai kebutuhan dan EKSITING KAMUS": target["gap_awal"].eq(
            (target["kebutuhan"] - target["bezetting"]).clip(lower=0)).all(),
        "Tujuan sama dengan wilayah asal terpetakan": (
            normalize(selected["provinsi_asal"]).replace(aliases)
            .eq(selected["wilayah_tujuan"]).all()),
        "Jenjang hasil sesuai skenario": allowed is None or selected["jenjang"].isin(allowed).all(),
        "Formasi khusus sesuai wilayah tujuan": (
            restricted["wilayah_formasi_khusus"].eq(restricted["wilayah_tujuan"]).all()),
        "Audit dan rekap pengambilan konsisten": (
            audit["keputusan"].ne("").all() and
            audit["keputusan"].eq("Diambil").sum() == len(selected) == source["diambil"].sum()
            == target["diambil"].sum()),
    }
    for name, valid in checks.items():
        require(valid, f"Validasi gagal: {name}.")
    return checks
