# EITRay SVO-BVH

<a href="README.md"><kbd>English</kbd></a> · <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>

适用于 Linux x86-64 的 EITRay SVO-BVH 预编译程序。CubicRoom 自检使用两个 MPI 进程，需要两个 CPU 核心。请使用 Docker Engine，或将 Docker Desktop 切换到 Linux 容器模式。

## 1. 下载并加载 Docker 镜像

下载 [Docker 镜像（约 70 MB）](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz) 和 [SHA-256 校验文件](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/SHA256SUMS.txt)。[发布页](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1)。

```bash
sha256sum -c SHA256SUMS.txt
docker load -i eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz
docker run --rm eitray-svo-bvh:paper-cpu-v1 version
```

## 2. 运行内置算例

```bash
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

自检使用 tree7、12 个三角面和 32 条射线，成功时输出 `PASS: CubicRoom`。[GitHub Actions 测试记录](https://github.com/Liulisen-9813/EITRay_SVO_BVH/actions/runs/46144788330)。

## 3. 保存与查看输出

在 Linux、macOS 或 WSL 中运行以下命令。

```bash
mkdir -p reviewer-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/reviewer-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 test --output /output
```

输出目录包含 `run.log`、`Zone_0_SPL_1.vtk` 和 `Zone_0_FRF_1.dat`。

## 4. 运行独立算例

挂载完整的 `Control` 目录，其中应包含 `config.json` 及其引用的文件。按可用 CPU 核心数调整 `--ranks`。

```bash
mkdir -p case-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/Control,dst=/input,readonly" \
  --mount "type=bind,src=$PWD/case-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 run --ranks 2 --input /input --output /output
```

## 论文规模的性能实验

下表列出部分正式实验的规模。镜像随附 CubicRoom 算例。

| 算例 | 输入三角面数 | 全局射线数 |
| --- | ---: | ---: |
| Case02 · 单极子平板 | 50,000,000 | 100,000,000 |
| Case04 · 偶极子平板 | 50,000,000 | 100,000,000 |
| 上海 Z×16 | 20,000,000 | 40,000,000 |
| 上海 Z×16 | 20,000,000 | 80,000,000 |
| Case09 · 汽车外部 | 50,000,000 | 100,000,000 |
| Case08 · 飞机停机坪 | 50,000,000 | 100,000,000 |

正式实验使用 128、64、32、16 和 8 个 MPI 进程。
