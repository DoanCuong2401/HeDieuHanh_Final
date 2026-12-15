"""Validate and plot recorded cumulative counts, without inventing coverage.

Accepts iter or workload_index, total_cov_edges, and optional paired origin /
coverage_kind metadata. Legacy unlabelled input is explicitly unverified.
"""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import math
from pathlib import Path
import re
import shutil

import matplotlib

matplotlib.use("Agg")  # Before pyplot: no display server or interactive backend.
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator


@dataclass(frozen=True)
class CoverageData:
    indices: tuple[int, ...]
    counts: tuple[int, ...]
    index_column: str
    origin: str
    coverage_kind: str
    title: str
    ylabel: str
    seed: int | None = None


def _integer(value: str, column: str, line: int) -> int:
    if not isinstance(value, str) or re.fullmatch(r"[0-9]+", value.strip()) is None:
        raise ValueError(f"line {line}: {column} must be a nonnegative integer")
    if len(value.strip()) > 20 or int(value) > (1 << 64) - 1:
        raise ValueError(f"line {line}: {column} exceeds uint64 range")
    return int(value)


def load_coverage(input_path: Path, *, index_column: str | None = None) -> CoverageData:
    indices, counts = [], []
    origin, kind = "unverified", "unverified"
    previous_elapsed, previous_cases = -1.0, -1
    seed = None
    with Path(input_path).open(newline="", encoding="utf-8-sig") as stream:
        reader = csv.DictReader(stream)
        fields = reader.fieldnames or []
        if not fields or any(not name or not name.strip() for name in fields) or len(set(fields)) != len(fields):
            raise ValueError("CSV must have unique, non-empty column names")
        if "total_cov_edges" not in fields:
            raise ValueError("CSV must contain 'total_cov_edges'")
        available = [name for name in ("iter", "workload_index") if name in fields]
        if index_column is None:
            if len(available) != 1:
                raise ValueError("CSV must have exactly one of iter/workload_index, or specify --index-column")
            index_column = available[0]
        elif index_column not in ("iter", "workload_index") or index_column not in fields:
            raise ValueError("selected index column is missing or unsupported")
        has_origin, has_kind = "origin" in fields, "coverage_kind" in fields
        if has_origin != has_kind:
            raise ValueError("origin and coverage_kind columns must be supplied together")
        for row in reader:
            line = reader.line_num
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"line {line}: CSV row has a different column count")
            index = _integer(row[index_column], index_column, line)
            count = _integer(row["total_cov_edges"], "total_cov_edges", line)
            if "seed" in fields:
                if re.fullmatch(r"-?[0-9]+", row["seed"].strip()) is None:
                    raise ValueError(f"line {line}: seed must be an integer")
                current_seed = int(row["seed"])
                if indices and current_seed != seed:
                    raise ValueError("mixed seeds cannot share one curve")
                seed = current_seed
            if indices and index <= indices[-1]:
                raise ValueError(f"line {line}: indices must be strictly increasing")
            if counts and count < counts[-1]:
                raise ValueError(f"line {line}: cumulative coverage must not decrease")
            if has_origin:
                row_origin, row_kind = row["origin"].strip(), row["coverage_kind"].strip()
                supported = {"simulation": "synthetic_labels", "qemu": "selected_hook_transitions"}
                if row_origin not in supported or supported[row_origin] != row_kind:
                    raise ValueError(f"line {line}: unsupported or mismatched coverage provenance")
                if indices and (row_origin, row_kind) != (origin, kind):
                    raise ValueError(f"line {line}: mixed coverage sources/units cannot share a curve")
                origin, kind = row_origin, row_kind
            if "elapsed_sec" in fields:
                try:
                    elapsed = float(row["elapsed_sec"])
                except ValueError as error:
                    raise ValueError(f"line {line}: elapsed_sec must be numeric") from error
                if not math.isfinite(elapsed) or elapsed < 0 or elapsed < previous_elapsed:
                    raise ValueError(f"line {line}: elapsed_sec must be finite, nonnegative and nondecreasing")
                previous_elapsed = elapsed
            if "unique_cases_found" in fields:
                cases = _integer(row["unique_cases_found"], "unique_cases_found", line)
                if cases < previous_cases:
                    raise ValueError(f"line {line}: cumulative case count must not decrease")
                previous_cases = cases
            indices.append(index)
            counts.append(count)
    if not indices:
        raise ValueError("CSV must contain at least one observation")
    labels = {
        "simulation": ("Simulated Coverage — Not Kernel Measurements", "Cumulative synthetic coverage labels"),
        "qemu": ("Measured xv6 Selected-Hook Coverage", "Cumulative observed PC transitions (selected hooks)"),
        "unverified": ("Reported Coverage Counts — Unverified Provenance", "Cumulative reported count (unverified)"),
    }
    title, ylabel = labels[origin]
    return CoverageData(tuple(indices), tuple(counts), index_column, origin, kind, title, ylabel, seed)


def plot_coverage(input_path: Path, output_path: Path, *, index_column: str | None = None) -> CoverageData:
    input_path, output_path = Path(input_path), Path(output_path)
    if input_path.resolve() == output_path.resolve():
        raise ValueError("PNG output must not overwrite the CSV input")
    data = load_coverage(input_path, index_column=index_column)
    fig, ax = plt.subplots(figsize=(8, 4.5))
    try:
        # Only input observations are plotted. Carry-forward steps are a display
        # convention, not interpolation, smoothing or invented measurements.
        ax.step(data.indices, data.counts, where="post", linewidth=1.8, marker="o", markersize=3)
        ax.set_title(data.title)
        ax.text(0.02, 0.96, f"mode={data.origin}; final unique entries={data.counts[-1]}"
                + (f"; seed={data.seed}" if data.seed is not None else "; seed=N/A (not recorded)"),
                transform=ax.transAxes, va="top", fontsize=8)
        ax.set_xlabel("Iteration" if data.index_column == "iter" else "Workload index")
        ax.set_ylabel(data.ylabel)
        ax.xaxis.set_major_locator(MaxNLocator(integer=True))
        ax.set_ylim(bottom=0)
        ax.ticklabel_format(axis="both", style="plain", useOffset=False)
        ax.grid(True, alpha=0.25)
        fig.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        # Explicit format keeps the output PNG even with a custom filename.
        fig.savefig(output_path, format="png", dpi=150, metadata={
            "Title": data.title,
            "Description": f"origin={data.origin}; coverage_kind={data.coverage_kind}; recorded rows only",
        })
    finally:
        plt.close(fig)
    return data


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path,
                        default=Path("artifacts/coverage/simulation/cov_log.csv"))
    parser.add_argument("--output", type=Path,
                        default=Path("artifacts/coverage/simulation/coverage_growth.png"))
    parser.add_argument("--index-column", choices=("iter", "workload_index"))
    parser.add_argument("--csv-output", type=Path, help="export the validated source CSV unchanged")
    options = parser.parse_args()
    try:
        if options.csv_output is not None and options.csv_output.resolve() in (options.input.resolve(), options.output.resolve()):
            raise ValueError("CSV export must differ from input and PNG output")
        data = plot_coverage(options.input, options.output, index_column=options.index_column)
        if options.csv_output is not None:
            options.csv_output.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(options.input, options.csv_output)
        print(f"mode={data.origin} final_unique_entries={data.counts[-1]} seed={data.seed}")
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
