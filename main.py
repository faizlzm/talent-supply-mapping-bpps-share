"""Jalankan dua skenario BPPS dari snapshot yang ditentukan di konfigurasi."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

from openpyxl import load_workbook
import yaml

from src.capacity import gap_table, source_capacity
from src.fulfillment import run_scenario, validate_scenario
from src.reporting import validate_workbook, write_workbook
from src.sources import PipelineError, checksum, load_config, read_sources, require
from src.talent import make_references, prepare_talent


def run(config_path):
    root = config_path.parent
    config_hash = checksum(config_path)
    config = load_config(config_path)
    frames, paths, hashes = read_sources(config["sources"], root)
    rules = config["rules"]
    demand, regions, aliases, formations = make_references(frames["jf"], frames["balai"], rules)
    rev = frames["bezetting_bpps"]
    pegawai = prepare_talent(frames["pegawai"], set(rev["nip"]), rules, regions, aliases, formations)
    source = source_capacity(pegawai, rules["threshold"])
    gap, labels, missing_balai = gap_table(demand, rev, rules, regions, aliases)
    require(source["eksisting_aktif"].sum() == (pegawai["dalam_eksisting"] & ~pegawai["dalam_rev1"]).sum(),
            "Eksisting aktif tidak terekonsiliasi.")
    require(set(config["outputs"]["reference_sheets"].values()) == {"Jumlah Perjabatan", "Nama-nama"},
            "Nama sheet referensi hijau tidak sesuai format workbook.")
    out = config["outputs"]
    folder = root / out["root"] / config["period"]
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    run_folder = folder / f'{now:%Y%m%dT%H%M%S%fZ}-{uuid4().hex[:8]}'
    common = {
        "pegawai_sumber": len(pegawai), "bezetting_rev1": len(rev),
        "nip_cocok_rev1_dan_pegawai": int(pegawai["dalam_rev1"].sum()),
        "rev1_tanpa_balai_penugasan": missing_balai,
        "eksisting_awal_balai": int(source["eksisting_awal"].sum()),
        "nip_rev1_dikeluarkan_dari_eksisting": int(source["nip_rev1"].sum()),
        "eksisting_aktif_balai": int(source["eksisting_aktif"].sum()),
        "threshold": int(source["threshold"].sum()), "kebutuhan": int(gap["kebutuhan"].sum()),
        "gap_awal": int(gap["gap_awal"].sum()),
    }
    manifest = {
        "periode": config["period"], "waktu_utc": now.isoformat(),
        "konfigurasi_sha256": config_hash,
        "input": {key: {"path": config["sources"][key]["path"], "sha256": value}
                  for key, value in hashes.items()},
        "bersama": common, "skenario": {},
    }

    template = load_workbook(paths["bezetting_bpps"], data_only=True)
    try:
        require(set(out["reference_sheets"].values()).issubset(template.sheetnames),
                "Workbook referensi Rev1 tidak memiliki kedua sheet hijau.")
        with TemporaryDirectory(prefix=".bpps-", dir=folder) as temporary:
            staging = Path(temporary) / "run"
            staging.mkdir(mode=0o700)
            internal = staging / out["internal"]
            internal.mkdir(mode=0o700)
            for key, scenario in config["scenarios"].items():
                result = run_scenario(pegawai, source, gap, scenario, rules)
                selected, audit, origin, target = result
                checks = validate_scenario(*result, rev, scenario, rules, aliases)
                require(origin["threshold"].equals(source["threshold"])
                        and target["gap_awal"].equals(gap["gap_awal"]),
                        "Threshold atau GAP awal berubah antar skenario.")
                checks["GAP awal dan threshold sama pada kedua skenario"] = True
                metrics = {
                    "talenta": int(origin["talenta"].sum()),
                    "maksimal_potensi": int(origin["maksimal_potensi"].sum()),
                    "diambil": len(selected), "sisa_gap": int(target["sisa_gap"].sum()),
                }
                path = internal / scenario["workbook"]
                write_workbook(path, template, config, *result, checks, {**common, **metrics}, labels)
                path.chmod(0o600)
                validate_workbook(path, config, selected)
                manifest["skenario"][key] = {
                    **metrics,
                    "diambil_per_jenis_jf": selected["jenis_jf"].value_counts().to_dict(),
                    "alasan_audit": audit["keputusan"].value_counts().to_dict(),
                    "workbook": str(path.relative_to(staging)),
                    "validasi": [*checks, "Baca ulang workbook dan rekonsiliasi sheet"],
                }
            require(all(checksum(paths[key]) == value for key, value in hashes.items())
                    and checksum(config_path) == config_hash,
                    "Input atau konfigurasi berubah saat pipeline berjalan.")
            manifest["checksum_input_terverifikasi"] = True
            (staging / "ringkasan_proses.json").write_text(
                json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
            )
            staging.rename(run_folder)
    finally:
        template.close()
    return run_folder.relative_to(root), manifest


def main():
    parser = argparse.ArgumentParser(description="Pipeline Talent Supply dan GAP BPPS")
    parser.add_argument("--config", required=True, type=Path)
    args = parser.parse_args()
    try:
        folder, manifest = run(args.config.resolve())
    except PipelineError as error:
        print(f"Pipeline gagal. {error}", file=sys.stderr)
        return 1
    except (OSError, ValueError, TypeError, KeyError, AttributeError, yaml.YAMLError) as error:
        print(f"Pipeline gagal pada konfigurasi, pembacaan, atau penulisan ({type(error).__name__}).",
              file=sys.stderr)
        return 1
    print(f"Hasil run: {folder}")
    for key, counts in manifest["skenario"].items():
        print(f"{key}: talenta {counts['talenta']}, potensi {counts['maksimal_potensi']}, "
              f"diambil {counts['diambil']}, sisa GAP {counts['sisa_gap']}.")
    print("Validasi workbook dan checksum input lulus.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
