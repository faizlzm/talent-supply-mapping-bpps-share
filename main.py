"""Jalankan dua skenario BPPS dari snapshot yang ditentukan di konfigurasi."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from uuid import uuid4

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
    specs = {key: config["sources"][key] for key in ("pegawai", "kamus", "klasifikasi_jf")}
    frames, paths, hashes = read_sources(specs, root)
    rules = config["rules"]
    demand, regions, aliases, formations = make_references(frames["jf"], frames["balai"], rules)
    pegawai = prepare_talent(frames["pegawai"], frames["klasifikasi_jf"], rules, regions, aliases, formations)
    source = source_capacity(pegawai, rules["threshold"])
    gap = gap_table(demand)
    in_scope = pegawai.loc[pegawai["dalam_eksisting"]]
    require(source["eksisting"].sum() == len(in_scope), "Eksisting asal tidak terekonsiliasi.")
    out = config["outputs"]
    folder = root / out["root"] / config["period"]
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)
    run_folder = folder / f'{now:%Y%m%dT%H%M%S%fZ}-{uuid4().hex[:8]}'
    common = {
        "pegawai_sumber": len(pegawai),
        "pegawai_pns": int(pegawai["status_std"].eq("PNS").sum()),
        "pegawai_pppk": int(pegawai["status_std"].eq("PPPK").sum()),
        "pns_balai": int(source["eksisting_pns"].sum()),
        "pppk_balai": int(source["eksisting_pppk"].sum()),
        "eksisting_balai": int(source["eksisting"].sum()),
        "eksisting_jenis_jf_belum_terpetakan": int(in_scope["jenis_jf"].eq("").sum()),
        "threshold": int(source["threshold"].sum()), "kebutuhan": int(gap["kebutuhan"].sum()),
        "bezetting": int(gap["bezetting"].sum()), "gap_awal": int(gap["gap_awal"].sum()),
    }
    manifest = {
        "periode": config["period"], "waktu_utc": now.isoformat(),
        "konfigurasi_sha256": config_hash,
        "input": {key: {"path": specs[key]["path"], "sha256": value} for key, value in hashes.items()},
        "bersama": common, "skenario": {},
    }

    with TemporaryDirectory(prefix=".bpps-", dir=folder) as temporary:
        staging = Path(temporary) / "run"
        staging.mkdir(mode=0o700)
        internal = staging / out["internal"]
        internal.mkdir(mode=0o700)
        for key, scenario in config["scenarios"].items():
            result = run_scenario(pegawai, source, gap, scenario, rules)
            selected, audit, origin, target = result
            checks = validate_scenario(*result, scenario, rules, aliases)
            require(origin["threshold"].equals(source["threshold"])
                    and target["gap_awal"].equals(gap["gap_awal"]),
                    "Threshold atau GAP awal berubah antar skenario.")
            checks["GAP Awal dan Batas Pengambilan sama pada kedua skenario"] = True
            metrics = {
                "talenta": int(origin["talenta"].sum()),
                "maksimal_potensi": int(origin["maksimal_potensi"].sum()),
                "diambil": len(selected), "sisa_gap": int(target["sisa_gap"].sum()),
            }
            path = internal / scenario["workbook"]
            write_workbook(path, config, *result, checks, {**common, **metrics})
            path.chmod(0o600)
            validate_workbook(path, config, selected, target, audit, scenario, aliases)
            pool = audit.loc[audit["urutan_ranking"].notna()]
            candidate_labels = pool["label_bertalenta"]
            known_labels = rules["ranking"]["bertalenta"]
            manifest["skenario"][key] = {
                **metrics,
                "kandidat_per_layer": {str(layer): int(pool["layer"].eq(layer).sum()) for layer in (1, 2, 3)},
                "diambil_per_layer": {str(layer): int(selected["layer"].eq(layer).sum()) for layer in (1, 2, 3)},
                "kandidat_layer_1_skp_tidak_tersedia": int(pool["konfirmasi_skp"].sum()),
                "diambil_layer_1_skp_tidak_tersedia": int(selected["konfirmasi_skp"].sum()),
                "audit_bertalenta_kandidat": {
                    "kosong": int(candidate_labels.eq("").sum()),
                    "tak_dikenal": int((candidate_labels.ne("") & ~candidate_labels.isin(known_labels)).sum()),
                },
                "diambil_per_jenis_jf": selected["jenis_jf"].value_counts().to_dict(),
                "alasan_audit": audit["keputusan"].value_counts().to_dict(),
                "workbook": str(path.relative_to(staging)),
                "validasi": [*checks, "Rekonsiliasi antarsheet, Rekap Layer, dan Panduan Kolom"],
            }
        require(all(checksum(paths[key]) == value for key, value in hashes.items())
                and checksum(config_path) == config_hash,
                "Input atau konfigurasi berubah saat pipeline berjalan.")
        manifest["checksum_input_terverifikasi"] = True
        (staging / "ringkasan_proses.json").write_text(
            json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        staging.rename(run_folder)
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
