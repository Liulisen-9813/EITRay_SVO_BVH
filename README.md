# EITRay SVO-BVH

<a href="README.md"><kbd>English</kbd></a> · <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>

## Overview

This reviewer artifact provides a precompiled CPU solver for EITRay SVO-BVH, which combines ray tracing with Gaussian-beam calculations for acoustic simulation. The image includes Open MPI and a self-contained CubicRoom example.

## System requirements

- Docker Engine or Docker Desktop in Linux-container mode.
- An x86-64 (AMD64) host or an environment that supports `linux/amd64` containers. Allocate at least two CPU cores for the example.
- The artifact runs on CPUs. The image runtime is Ubuntu 22.04 with Open MPI 4.

## 1. Download and load the Docker image

Download the [Docker archive (about 70 MB)](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz) and its [SHA-256 checksum](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/SHA256SUMS.txt). The [release page](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1) also provides the test log and build identifiers.

```bash
sha256sum -c SHA256SUMS.txt
docker load -i eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz
docker run --rm eitray-svo-bvh:paper-cpu-v1 version
```

## 2. Run the bundled example

```bash
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

CubicRoom runs **tree7** (optimized SVO-BVH) with **12 input triangles**, **32 rays in total**, and **2 MPI ranks**. The solver completes both ray tracing (RT) and Gaussian-beam accumulation (GB). The test checks the MPI counters, the VTK header, and all 4,901 frequency-response rows. Timings vary by host.

```text
PASS: CubicRoom, tree7, 12 triangles, 32 rays, 2 MPI ranks, 4901 FRF rows.
```

GitHub Actions built the image, exported it, reloaded the archive, and passed the example in a container with networking disabled. [View the passing test run](https://github.com/Liulisen-9813/EITRay_SVO_BVH/actions/runs/46144788330).

## 3. Save and inspect the output

On Linux, macOS, or WSL, mount an output directory to keep the files after the container exits:

```bash
mkdir -p reviewer-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/reviewer-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 test --output /output
```

Each invocation creates a new run folder under `reviewer-output/`.

| File | Contents |
| --- | --- |
| `run.log` | Solver log with MPI counters and RT/GB timing |
| `Zone_0_SPL_1.vtk` | Sound pressure level field for visualization |
| `Zone_0_FRF_1.dat` | Frequency response at the receiver points |

## 4. Run a separate case

Supply a complete `Control` directory with `config.json`, the referenced geometry, and any receiver or source files required by the configuration. This command uses two MPI ranks. Set `--ranks` to the intended local process count and allocate at least that many CPU cores.

```bash
mkdir -p case-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/Control,dst=/input,readonly" \
  --mount "type=bind,src=$PWD/case-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 run --ranks 2 --input /input --output /output
```

## Paper-scale performance experiments

Use CubicRoom to verify the installation and solver output. To reproduce a reported performance comparison, use the exact input bundle, solver versions, and run conditions for that comparison. The following configurations come from the formal `tree1`/`tree2` experiment records.

| Case | Input triangles | Global rays |
| --- | ---: | ---: |
| Case02 · Monopole plate | 50,000,000 | 100,000,000 |
| Case04 · Dipole plate | 50,000,000 | 100,000,000 |
| Shanghai Z×16 | 20,000,000 | 40,000,000 |
| Shanghai Z×16 | 20,000,000 | 80,000,000 |
| Case09 · Car exterior | 50,000,000 | 100,000,000 |
| Case08 · Aircraft apron | 50,000,000 | 100,000,000 |

The formal runs used MPI process counts of 128, 64, 32, 16, and 8. Match the recorded geometry and control files, solver version for each method, MPI process count and core binding, CPU and memory configuration, and the timing definition. For the pure RT measurements, the reported total is tree build time plus complete rank-max RT, with GB disabled. The CubicRoom test runs RT and GB.

The public release contains the CubicRoom inputs. For a paper-scale reproduction package, provide the corresponding model and control files separately from the image, along with checksums, the exact command, hardware requirements, and reference timings.

## Build identification

| Item | Value |
| --- | --- |
| Solver | EITRay 0.1.0, CPU, Linux AMD64 |
| Internal source baseline | `8169ab97b46f4c9d47de1fc45719d14a5717940b` |
| Source patch SHA-256 | `7ac4dc533612f8702e9242baed50a2e7134b74f3f3f92c2229043d4d69f04a46` |
| Executable SHA-256 | `b4f5124aee00d37119f61b33a82c9e5b6830d9d80472971943fea9d05f57139b` |

To rebuild the image from the packaged executable, extract `eitray-paper-cpu-runtime.tar.gz` from the release into the repository root beside `Dockerfile` and run:

```bash
docker build --platform linux/amd64 -t eitray-svo-bvh:paper-cpu-v1 .
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

The solver license and third-party notices are included under `/opt/eitray/notices`.
