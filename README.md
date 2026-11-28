# EITRay SVO-BVH

CPU artifact for the EITRay SVO-BVH paper. The Linux x86-64 Docker image contains the precompiled solver, Open MPI and a CubicRoom test case.

## Download and test

Download `eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz` and `SHA256SUMS.txt` from the [reviewer release](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1). Docker Engine or Docker Desktop in Linux-container mode and two CPU cores are required.


```bash
sha256sum -c SHA256SUMS.txt
docker load -i eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

The test runs tree7 with two MPI ranks, 12 triangles, 32 rays, and Gaussian-beam accumulation. It checks the solver exit status, MPI ray counts, the VTK result, and 4,901 finite frequency-response rows. The terminal prints RT and GB timing and a PASS line. The [GitHub Actions test log](https://github.com/Liulisen-9813/EITRay_SVO_BVH/actions/workflows/reviewer-image.yml) records the image build and execution checks. The bundled case is a functional check. Paper-scale timing experiments require their original datasets and compute resources.

To keep the test outputs on a Linux or macOS host:

```bash
mkdir -p reviewer-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/reviewer-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 test --output /output
```

The run directory contains `run.log`, `Zone_0_SPL_1.vtk` and `Zone_0_FRF_1.dat`. For your own case, mount the directory containing the geometry and configuration as `/input` and a writable results directory as `/output`, then run `run --ranks 2 --input /input --output /output` with the same image. A custom run expects a full EITRay Control directory.

## Build identification

- EITRay version 0.1.0, CPU, Linux x86-64.
- Internal source baseline: `8169ab97b46f4c9d47de1fc45719d14a5717940b`.
- Source patch SHA-256: `7ac4dc533612f8702e9242baed50a2e7134b74f3f3f92c2229043d4d69f04a46`.
- Executable SHA-256: `b4f5124aee00d37119f61b33a82c9e5b6830d9d80472971943fea9d05f57139b`.
- Ubuntu 22.04 runtime with Open MPI 4. The solver license and third-party notices ship in `/opt/eitray/notices`.

The release also contains the packaged runtime inputs, which can be used with the Docker recipe in this repository. Verify the bundled file checksums before building.

To rebuild the runtime container:

```bash
tar -xzf eitray-paper-cpu-runtime.tar.gz
docker build --platform linux/amd64 -t eitray-svo-bvh:paper-cpu-v1 .
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```
