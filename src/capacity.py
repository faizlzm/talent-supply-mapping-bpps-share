"""Eksisting asal, threshold kelompok, dan GAP BPPS dari KAMUS."""
from fractions import Fraction


def source_capacity(pegawai, rule):
    keys = rule["kunci_kelompok"]
    scoped = pegawai.loc[pegawai["dalam_eksisting"]].assign(
        eksisting_pns=lambda rows: rows["status_std"].eq("PNS"),
        eksisting_pppk=lambda rows: rows["status_std"].eq("PPPK"),
    )
    table = scoped.groupby(keys, dropna=False).agg(
        eksisting_pns=("eksisting_pns", "sum"),
        eksisting_pppk=("eksisting_pppk", "sum"),
    ).reset_index()
    table["eksisting"] = table["eksisting_pns"] + table["eksisting_pppk"]
    proportion = Fraction(str(rule["proporsi"]))
    table["threshold"] = table["eksisting"] * proportion.numerator // proportion.denominator
    return table


def gap_table(demand):
    return demand.assign(gap_awal=(demand["kebutuhan"] - demand["bezetting"]).clip(lower=0))
