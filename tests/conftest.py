from pathlib import Path

import pandas as pd
import pytest

from src.sources import load_config
from src.talent import make_references


ROOT = Path(__file__).resolve().parents[1]
UNOR = "DIREKTORAT JENDERAL SUMBER DAYA AIR"
AREA = "SULAWESI UTARA - GORONTALO"


@pytest.fixture
def config():
    return load_config(ROOT / "config.yaml")


def employee(number, **overrides):
    return {
        "nip": f"{number:018d}", "nama": "TOKEN SINTETIS", "status": "PNS",
        "golongan": " III / a ", "jabatan_lengkap": "JABATAN SINTETIS AHLI PERTAMA",
        "jenis_jabatan": "JABATAN FUNGSIONAL", "jenjang": "AHLI PERTAMA",
        "unor_asal": UNOR, "balai_asal": "Balai Sintetis", "provinsi_asal": "GORONTALO",
        "skp": "Sangat Baik || Tidak Lengkap || Tidak Terkirim BKN", "usia": 30,
        "bertalenta": "YA", "jabatan_rangkap": None, "pnt": None, "snt": None, "bnt": None, "pbj": None, **overrides,
    }


@pytest.fixture
def refs(config):
    jf = pd.DataFrame([
        ("JABATAN SINTETIS AHLI PERTAMA", None, "SIMULASI NON PU TERAMPIL"),
        ("KHUSUS AHLI MUDA", "HANYA DKI JAKARTA", None),
        ("KHUSUS AHLI PERTAMA", "HANYA DKI JAKARTA", None),
    ], columns=["jf_pu", "catatan_wilayah", "jf_non_pu"])
    balai = pd.DataFrame([
        (AREA, 40, 10, 2, 1), ("DKI JAKARTA", 40, 10, 0, 0),
    ], columns=["wilayah", "kebutuhan_jf_pu", "kebutuhan_jf_non_pu", "eksisting_jf_pu", "eksisting_jf_non_pu"])
    return make_references(jf, balai, config["rules"])
