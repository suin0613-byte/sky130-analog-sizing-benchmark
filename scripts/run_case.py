#!/usr/bin/env python3
"""Replay a representative TSA or FDA design using the installed SKY130 PDK."""
from __future__ import annotations

import argparse
from pathlib import Path
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
STAGES = ("unloaded", "loaded", "swing")
TOKEN = "@SKY130_MODEL_LIBRARY@"


def materialize(circuit, library, destination):
    lib_path = library.resolve(strict=True)
    if not lib_path.is_file():
        raise ValueError("The model library must be a regular file")
    locator = lib_path.as_posix()
    if any(c in locator for c in ('"', "\r", "\n")):
        raise ValueError("The model library path contains an unsupported character")
    templates = ROOT / "benchmarks" / circuit
    destination.mkdir(parents=True, exist_ok=False)
    for stage in STAGES:
        folder = destination / stage
        folder.mkdir()
        template = (templates / f"{stage}.cir").read_text(encoding="utf-8")
        if template.count(TOKEN) != 1:
            raise ValueError(f"{stage}: expected exactly one library placeholder")
        (folder / "circuit.cir").write_text(template.replace(TOKEN, locator), encoding="utf-8")
    return [destination / stage for stage in STAGES]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--circuit", choices=("tsa", "fda"), required=True)
    parser.add_argument("--model-library", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True, help="A new output directory")
    parser.add_argument("--ngspice", default="ngspice")
    parser.add_argument("--timeout", type=int, default=180, help="Timeout per stage, in seconds")
    parser.add_argument("--prepare-only", action="store_true")
    args = parser.parse_args()
    executable = shutil.which(args.ngspice) if not args.prepare_only else None
    if not args.prepare_only and executable is None:
        parser.error("ngspice is absent from PATH; install it or set --ngspice")
    stages = materialize(args.circuit, args.model_library, args.output.resolve())
    if args.prepare_only:
        for folder in stages:
            print(f"Prepared {folder / 'circuit.cir'}")
        return
    for folder in stages:
        stdout = folder / "process.log"
        with stdout.open("wb") as log:
            result = subprocess.run(
                [str(Path(executable).resolve()), "-n", "-b", "-o", "ngspice.log", "circuit.cir"],
                cwd=folder,
                stdout=log,
                stderr=subprocess.STDOUT,
                check=False,
                timeout=args.timeout,
            )
        if result.returncode:
            raise SystemExit(f"{folder.name}: ngspice exited {result.returncode}; see {stdout.parent}")
        print(f"{folder.name}: {folder / 'ngspice.log'}")


if __name__ == "__main__":
    main()
