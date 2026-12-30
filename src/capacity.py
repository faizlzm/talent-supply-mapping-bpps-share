"""Eksisting aktif, threshold kelompok asal, dan GAP bersama."""
from fractions import Fraction

import pandas as pd

from .sources import normalize, require


def source_capacity(pegawai, rule):
    keys = rule["kunci_kelompok"]
    scoped = pegawai.loc[pegawai["dalam_eksisting"]]
    table = scoped.groupby(keys, dropna=False)["dalam_rev1"].agg(
        eksisting_awal="size", nip_rev1="sum"
    ).reset_index()
    table["eksisting_aktif"] = table["eksisting_awal"] - table["nip_rev1"]
    proportion = Fraction(str(rule["proporsi"]))
    table["threshold"] = table["eksisting_aktif"].map(
        lambda amount: int(amount) * proportion.numerator // proportion.denominator
    ).astype(int)
    return table


def gap_table(demand, rev1, rules, areas, aliases):
    rev = rev1.copy()
    rev["wilayah_tujuan"] = normalize(rev["provinsi_tujuan"]).replace(aliases)
    rev["jenis_jf"] = normalize(rev["jenis_jf"]).map(rules["jenis_jf"]["bezetting_bpps"])
    require(rev["wilayah_tujuan"].isin(areas).all() and rev["jenis_jf"].notna().all(),
            "Ada wilayah atau jenis JF Rev1 yang tidak terpetakan.")
    keys = rules["gap"]["kunci_tujuan"]
    existing = rev.groupby(keys, dropna=False).size().rename("bezetting").reset_index()
    gap = demand.merge(existing, how="left", on=keys, validate="one_to_one")
    gap["bezetting"] = gap["bezetting"].fillna(0).astype(int)
    require(gap["bezetting"].sum() == len(rev), "Bezetting Rev1 tidak terekonsiliasi.")
    gap["gap_awal"] = (gap["kebutuhan"] - gap["bezetting"]).clip(lower=0)

    # Nama Balai tujuan untuk pelaporan ditarik dari nilai eksplisit dan unik di Rev1.
    rev["balai_tujuan_std"] = normalize(rev["balai_tujuan"])
    named = rev.loc[rev["balai_tujuan_std"].ne("")]
    groups = named.groupby("wilayah_tujuan")
    unique = groups["balai_tujuan_std"].nunique()
    labels = groups["balai_tujuan"].first()
    labels = labels.loc[unique.eq(1)].to_dict()
    return gap, labels, int(rev["balai_tujuan_std"].eq("").sum())
