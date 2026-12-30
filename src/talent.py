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
    for key, kind in (("kebutuhan_jf_pu", PU), ("kebutuhan_jf_non_pu", NON_PU)):
        amounts = balai[key]
        require(amounts.map(lambda x: type(x) in (int, float) and x >= 0 and x % 1 == 0).all(),
                "Kebutuhan BPPS harus berupa bilangan bulat nonnegatif.")
        demand.append(pd.DataFrame({"wilayah_tujuan": areas, "jenis_jf": kind,
                                    "kebutuhan": amounts.astype(int)}))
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


def prepare_talent(pegawai, rev1_ids, rules, areas, aliases, formations):
    p = pegawai.copy()
    for col in ("unor_asal", "balai_asal", "jabatan_lengkap"):
        p[f"{col}_sumber"] = p[col]
        p[col] = normalize(p[col])
    p["provinsi_asal"] = p["provinsi_asal"].fillna("")
    p["wilayah_tujuan"] = normalize(p["provinsi_asal"]).replace(aliases)
    p["jenis_jf"] = normalize(p["kategori_jf"]).map(rules["jenis_jf"]["pegawai"]).fillna("")
    p["dalam_rev1"] = p["nip"].isin(rev1_ids)
    e = rules["eligibility"]
    p["predikat_skp"] = normalize(p["skp"]).str.split(e["pemisah_skp"], n=1, regex=False).str[0].str.strip()
    grade = normalize(p["golongan"]).str.replace(r"\s*/\s*", "/", regex=True)
    p["label_bertalenta"] = normalize(p["bertalenta"])
    p["usia_urut"] = pd.to_numeric(p["usia"], errors="coerce")
    p["nama_urut"] = normalize(p["nama"])
    p["indikasi_rangkap"] = normalize(p["jabatan_rangkap"]).str.contains(
        rules["rangkap_perbendaharaan"]["pola_indikasi"], regex=True)
    levels = {norm(level): norm(level) for level in rules["jenjang"]["suffix"]}
    levels.update({norm(a): norm(b) for a, b in rules["jenjang"]["alias_suffix"].items()})
    p["jenjang"] = ""
    for suffix in sorted(levels, key=len, reverse=True):
        mask = p["jenjang"].eq("") & p["jabatan_lengkap"].str.endswith(" " + suffix)
        p.loc[mask, "jenjang"] = levels[suffix]

    pns = normalize(p["status"]).eq(norm(e["status"]))
    balai = (p["unor_asal"].isin([norm(value) for value in e["unor"]])
             & p["balai_asal"].str.startswith(norm(e["awalan_unit_kerja"])))
    jf = normalize(p["jenis_jabatan"]).eq(norm(e["jenis_jabatan"]))
    p["dalam_eksisting"] = pns & balai & jf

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
    p.loc[jf & wrong_kind, "catatan_mapping"] = "Konflik jenis JF dengan kamus"
    p.loc[jf & correct_kind & ~geographic_fit, "catatan_mapping"] = "Wilayah asal di luar cakupan formasi khusus"

    reasons = [
        (p["dalam_rev1"], "Sudah termasuk bezetting Rev1"),
        (~pns, "Status di luar cakupan PNS"),
        (~balai, "Unit kerja atau Unor di luar cakupan Balai"),
        (~jf, "Jabatan utama bukan Jabatan Fungsional"),
        (grade.eq(""), "Golongan kosong, perlu konfirmasi"),
        (~grade.isin([norm(value) for value in e["golongan"]]), "Golongan di luar cakupan"),
        (~p["predikat_skp"].eq(norm(e["predikat_skp"])), "Predikat SKP di luar cakupan"),
        (~p["wilayah_tujuan"].isin(areas), "Wilayah asal tidak terpetakan"),
        (p["jenjang"].eq(""), "Jenjang jabatan kosong atau tidak terpetakan"),
        (p["jenis_jf"].eq("") | wrong_kind, "Jenis JF tidak valid atau konflik dengan kamus"),
        (p["kategori"].eq(""), "JF Non PU Non Formasi"),
        (~p["label_bertalenta"].isin(rules["ranking"]["bertalenta"]), "BERTALENTA belum valid"),
        (p["usia_urut"].isna() | p["usia_urut"].le(0) | p["usia_urut"].mod(1).ne(0)
         | p["nama_urut"].eq(""), "Usia atau nama belum valid untuk pengurutan"),
    ]
    p["alasan_screening"] = ""
    for mask, reason in reasons:
        p.loc[mask & p["alasan_screening"].eq(""), "alasan_screening"] = reason
    return p
