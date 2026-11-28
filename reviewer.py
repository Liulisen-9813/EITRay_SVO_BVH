"""Run the packaged CPU program and its standalone reviewer test."""
import argparse
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

ARTIFACT_DIR = Path(os.environ.get("EITRAY_ARTIFACT_DIR", "/opt/eitray"))
SOLVER = ARTIFACT_DIR / "bin/EITRay_CPU"
MPI_STAGE = re.compile(r"^\[CPU stages MPI\].*$", re.MULTILINE)


def mpi_command(ranks, control, output):
    return [
        "mpirun", "-n", str(ranks), "--bind-to", "core",
        "--host", f"localhost:{ranks}", "--mca", "oob_tcp_if_include", "lo",
        str(SOLVER), "--input", str(control), "--output", str(output),
    ]


def validate(output, log):
    stage_lines = MPI_STAGE.findall(log)
    if len(stage_lines) != 1:
        raise ValueError(f"expected one MPI timing line, got {len(stage_lines)}")
    fields = dict(re.findall(r"(\w+)=([^ ]+)", stage_lines[0]))
    if any(fields.get(k) != v for k, v in
           {"ranks": "2", "rt_calls_sum": "32", "gb_calls_sum": "32"}.items()):
        raise ValueError(f"incomplete MPI run: {stage_lines[0]}")
    for field in ("rt_propagation_max_seconds", "gb_accumulation_max_seconds"):
        elapsed = float(fields[field])
        if not math.isfinite(elapsed) or elapsed <= 0:
            raise ValueError(f"invalid {field}: {elapsed}")
    if "triangles total=12" not in log:
        raise ValueError("expected the 12-triangle demonstration geometry")
    vtk = output / "Zone_0_SPL_1.vtk"
    with vtk.open("rb") as handle:
        if not handle.readline().startswith(b"# vtk DataFile Version"):
            raise ValueError(f"invalid VTK header: {vtk}")
    with (output / "Zone_0_FRF_1.dat").open(encoding="ascii") as handle:
        if not handle.readline().startswith("# pointIndex freqIndex"):
            raise ValueError("invalid FRF header")
        count = 0
        for count, line in enumerate(handle, 1):
            fields = line.split()
            if len(fields) != 10 or int(fields[0]) != count:
                raise ValueError(f"invalid FRF row: {count}")
            numbers = [float(field) for field in fields]
            if not all(math.isfinite(value) for value in numbers):
                raise ValueError(f"non-finite FRF row: {count}")
        if count != 4901:
            raise ValueError(f"expected 4901 FRF rows, got {count}")
    return stage_lines[0]


def check_example(destination):
    destination.mkdir(exist_ok=True, parents=True)
    output = Path(tempfile.mkdtemp(prefix="eitray-review-", dir=destination))
    # The input copy lets the solver work in a writable directory even with a
    # read-only container root. Each run gets fresh inputs and an output path.
    with tempfile.TemporaryDirectory(prefix="eitray-input-") as workspace:
        workspace = Path(workspace)
        control = workspace / "Control"
        shutil.copytree(ARTIFACT_DIR / "case/Control", control)
        log_path = output / "run.log"
        command = mpi_command(2, control, output)
        with log_path.open("w", encoding="utf-8") as log_file:
            run = subprocess.run(command, cwd=workspace, stdout=log_file,
                                 stderr=subprocess.STDOUT, check=False)
        log = log_path.read_text(encoding="utf-8", errors="replace")
        if run.returncode:
            print(log[-6000:])
            raise RuntimeError(f"solver exited {run.returncode}; log: {log_path}")
        timing = validate(output, log)
    print(timing)
    print(f"PASS: CubicRoom, tree7, 12 triangles, 32 rays, 2 MPI ranks, "
          f"4901 FRF rows. Results: {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    test = commands.add_parser("test", help="run and validate the bundled CubicRoom case")
    test.add_argument("--output", type=Path, default=Path("/tmp"))
    commands.add_parser("version", help="show the solver build version")
    run = commands.add_parser("run", help="run an existing EITRay Control directory")
    run.add_argument("--ranks", type=int, default=2)
    run.add_argument("--input", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "version":
        os.execv(SOLVER, [str(SOLVER), "--version"])
    if args.command == "test":
        check_example(args.output.resolve())
        return
    if args.ranks < 1:
        parser.error("--ranks must be positive")
    control = args.input.resolve(strict=True)
    if not (control / "config.json").is_file():
        parser.error("--input must point to a Control directory containing config.json")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    os.chdir(output)
    os.execvp("mpirun", mpi_command(args.ranks, control, output))


if __name__ == "__main__":
    main()
