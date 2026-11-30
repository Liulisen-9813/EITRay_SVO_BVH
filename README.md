# EITRay SVO-BVH

<a href="README.md"><kbd>English</kbd></a> · <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>

This repository provides a precompiled Linux x86-64 CPU executable for the EITRay SVO-BVH method described in the paper. The solver source is proprietary. The [Docker release](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1) includes the executable, its runtime dependencies, and the CubicRoom example.

EITRay uses Gaussian beam tracing to compute acoustic fields. It traces how sound propagates and reflects through a scene and uses a sparse voxel octree with bounding volume hierarchies (SVO-BVH) to accelerate ray–geometry intersection queries. The `Control` directory contains the run configuration, source settings, atmospheric properties, STL geometry, ray sampling settings, and receiver locations. The CubicRoom example produces a VTK sound pressure level field and frequency response data at the receivers. [Input and output instructions](#4-run-a-separate-case).

Use Docker Engine or Docker Desktop in Linux-container mode. The CubicRoom test requires two CPU cores.

## 1. Download and load the Docker image

Download the [Docker archive (about 70 MB)](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz) and [SHA-256 checksum](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/SHA256SUMS.txt). [Release page](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1).

```bash
sha256sum -c SHA256SUMS.txt
docker load -i eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz
docker run --rm eitray-svo-bvh:paper-cpu-v1 version
```

## 2. Run the bundled example

```bash
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

A successful run prints `PASS: CubicRoom` for tree7 with 12 triangles and 32 rays. [GitHub Actions test](https://github.com/Liulisen-9813/EITRay_SVO_BVH/actions/runs/46144788330).

## 3. Save and inspect the output

On Linux, macOS, or WSL:

```bash
mkdir -p reviewer-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/reviewer-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 test --output /output
```

The output folder contains `run.log`, `Zone_0_SPL_1.vtk`, and `Zone_0_FRF_1.dat`.

## 4. Run a separate case

Mount a complete `Control` directory with `config.json` and the files it references. Adjust `--ranks` to match the available CPU cores.

```bash
mkdir -p case-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/Control,dst=/input,readonly" \
  --mount "type=bind,src=$PWD/case-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 run --ranks 2 --input /input --output /output
```

## Paper-scale performance experiments

Selected formal experiment configurations. The image ships with CubicRoom.

| Case | Input triangles | Global rays |
| --- | ---: | ---: |
| Case02 · Monopole plate | 50,000,000 | 100,000,000 |
| Case04 · Dipole plate | 50,000,000 | 100,000,000 |
| Shanghai Z×16 | 20,000,000 | 40,000,000 |
| Shanghai Z×16 | 20,000,000 | 80,000,000 |
| Case09 · Car exterior | 50,000,000 | 100,000,000 |
| Case08 · Aircraft apron | 50,000,000 | 100,000,000 |

The formal experiments used 128, 64, 32, 16, and 8 MPI processes.
