"""Normalisasi, referensi wilayah dan formasi, serta audit penyaringan."""
import pandas as pd

from .sources import normalize, norm, require

PU = "JF PU"
NON_PU = "JF Non PU"


def make_references(jf, balai, rules):
    areas = normalize(balai["wilayah"])
    require(len(areas) and areas.ne("").all() and areas.is_unique,
            "Wilayah pada kamus kosong atau duplikat.")
    territory = rules["wilayah"]
    aliases = {norm(a): norm(b) for a, b in territory["alias"].items()}
    require(set(aliases.values()).issubset(set(areas)), "Tujuan alias wilayah tidak ada di kamus.")
    demand = []
    for suffix, kind in (("jf_pu", PU), ("jf_non_pu", NON_PU)):
        block = {"wilayah_tujuan": areas, "jenis_jf": kind}
        for metric, output in (("kebutuhan", "kebutuhan"), ("eksisting", "bezetting")):
            amounts = balai[f"{metric}_{suffix}"]
            require(amounts.map(lambda x: type(x) in (int, float) and x >= 0 and x % 1 == 0).all(),
                    "Kebutuhan dan EKSITING BPPS harus berupa bilangan bulat nonnegatif.")
            block[output] = amounts.astype(int)
        demand.append(pd.DataFrame(block))
    formations = {}
    prefix = norm(territory["awalan_catatan_formasi_khusus"]) + " "
    for column, kind in (("jf_pu", PU), ("jf_non_pu", NON_PU)):
        titles = normalize(jf[column])
        require(titles[titles.ne("")].is_unique, "Nomenklatur berulang pada daftar JF kamus.")
        for title, note in zip(titles, normalize(jf["catatan_wilayah"]), strict=True):
            if not title:
                continue
            require(title not in formations, "Nomenklatur tercatat pada lebih dari satu jenis JF kamus.")
            restricted = ""
            if kind == PU and note:
                require(note.startswith(prefix) and note.removeprefix(prefix) in set(areas),
                        "Catatan cakupan formasi kamus belum dapat dipetakan.")
                restricted = note.removeprefix(prefix)
            formations[title] = (kind, restricted)
    return pd.concat(demand, ignore_index=True), set(areas), aliases, formations


def prepare_talent(pegawai, classification, rules, areas, aliases, formations):
    p = pegawai.copy()
    for col in ("unor_asal", "balai_asal", "jabatan_lengkap"):
        p[f"{col}_sumber"] = p[col]
        p[col] = normalize(p[col])
    p["wilayah_asal"] = normalize(p["provinsi_asal"]).replace(aliases)
    p["wilayah_tujuan"] = p["wilayah_asal"]
    p["jenis_jf"] = p["jabatan_lengkap"].map(classification).fillna("")
    e = rules["eligibility"]
    p["predikat_skp"] = normalize(p["skp"]).str.split(e["pemisah_skp"], n=1, regex=False).str[0].str.strip()
    grade = normalize(p["golongan"]).str.replace(r"\s*/\s*", "/", regex=True)
    p["label_bertalenta"] = normalize(p["bertalenta"])
    p["usia_urut"] = pd.to_numeric(p["usia"], errors="coerce")
    p["nama_urut"] = normalize(p["nama"])
    p["indikasi_rangkap"] = normalize(p["jabatan_rangkap"]).str.contains(
        rules["rangkap_perbendaharaan"]["pola_indikasi"], regex=True)
    p["jenjang_sumber"] = p["jenjang"]
    p["jenjang"] = normalize(p["jenjang"]).replace(rules["jenjang"]["alias"])
    p["jenjang_valid"] = p["jenjang"].isin(rules["jenjang"]["valid"])

    p["status_std"] = normalize(p["status"])
    pns = p["status_std"].eq("PNS")
    balai = (p["unor_asal"].isin([norm(value) for value in e["unor"]])
             & p["balai_asal"].str.startswith(norm(e["awalan_unit_kerja"])))
    jf = normalize(p["jenis_jabatan"]).eq(norm(e["jenis_jabatan"]))
    p["dalam_eksisting"] = p["status_std"].isin([norm(value) for value in e["status_eksisting"]]) & balai & jf
    certs = rules["sertifikat"]
    p["jumlah_sertifikat"] = (~p[certs["kolom"]].apply(normalize).isin([norm(value) for value in certs["placeholder"]])).sum(axis=1)
    p["layer"] = 0
    p.loc[pns & p["label_bertalenta"].eq("YA"), "layer"] = 1
    p.loc[pns & p["layer"].eq(0) & p["predikat_skp"].eq(norm(e["predikat_skp"]["layer_2"])), "layer"] = 2
    p.loc[pns & p["layer"].eq(0) & p["predikat_skp"].eq(norm(e["predikat_skp"]["layer_3"]))
          & p["jumlah_sertifikat"].gt(0), "layer"] = 3
    p["konfirmasi_skp"] = p["layer"].eq(1) & p["predikat_skp"].isin([norm(value) for value in e["skp_tidak_tersedia"]])

    refs = p["jabatan_lengkap"].map(formations)
    ref_kind = refs.map(lambda value: value[0] if isinstance(value, tuple) else "")
    p["wilayah_formasi_khusus"] = refs.map(lambda value: value[1] if isinstance(value, tuple) else "")
    correct_kind = ref_kind.eq(p["jenis_jf"]) & ref_kind.ne("")
    geographic_fit = p["wilayah_formasi_khusus"].eq("") | p["wilayah_formasi_khusus"].eq(p["wilayah_tujuan"])
    is_formation = correct_kind & geographic_fit
    p["kategori"] = ""
    p.loc[p["jenis_jf"].eq(PU) & is_formation, "kategori"] = "JF PU Formasi"
    p.loc[p["jenis_jf"].eq(NON_PU) & is_formation, "kategori"] = "JF Non PU Formasi"
    p.loc[p["jenis_jf"].eq(PU) & ~is_formation, "kategori"] = "JF PU Non Formasi"
    wrong_kind = ref_kind.ne("") & ~correct_kind
    p["catatan_mapping"] = ""
    p.loc[jf & ref_kind.eq(""), "catatan_mapping"] = "Nomenklatur tanpa padanan eksak dalam kamus"
    p.loc[jf & wrong_kind & p["jenis_jf"].ne(""), "catatan_mapping"] = "Konflik jenis JF dengan kamus"
    p.loc[jf & correct_kind & ~geographic_fit, "catatan_mapping"] = "Wilayah asal di luar cakupan formasi khusus"

    p.loc[jf & p["jenis_jf"].eq(""), "catatan_mapping"] = "Jenis JF belum ada pada referensi klasifikasi"

    reasons = [
        (~pns, "Status di luar cakupan PNS"),
        (~balai, "Unit kerja atau Unor di luar cakupan Balai"),
        (~jf, "Jabatan utama bukan Jabatan Fungsional"),
        (grade.eq(""), "Golongan kosong, perlu konfirmasi"),
        (~grade.isin([norm(value) for value in e["golongan"]]), "Golongan di luar cakupan"),
        (p["layer"].eq(0), "Tidak memenuhi salah satu layer"),
        (~p["wilayah_tujuan"].isin(areas), "Wilayah asal tidak terpetakan"),
        (~p["jenjang_valid"], "Jenjang jabatan kosong atau tidak terpetakan"),
        (p["jenis_jf"].eq("") | wrong_kind, "Jenis JF tidak valid atau konflik dengan kamus"),
        (p["kategori"].eq(""), "JF Non PU Non Formasi"),
        (p["usia_urut"].isna() | p["usia_urut"].le(0) | p["usia_urut"].mod(1).ne(0)
         | p["nama_urut"].eq(""), "Usia atau nama belum valid untuk pengurutan"),
    ]
    p["alasan_screening"] = ""
    for mask, reason in reasons:
        p.loc[mask & p["alasan_screening"].eq(""), "alasan_screening"] = reason
    return p
