# EITRay SVO-BVH

<a href="README.md"><kbd>English</kbd></a> · <a href="README.zh-CN.md"><kbd>简体中文</kbd></a>

## 项目简介

这是 EITRay SVO-BVH 的论文审稿包。程序结合射线追踪与高斯波束计算，用于声学仿真。Docker 镜像内含预编译 CPU 程序、Open MPI 和可直接运行的方盒房间算例 CubicRoom。

## 运行要求

- 使用 Docker Engine，或将 Docker Desktop 设为 Linux 容器模式。
- 使用 x86-64（AMD64）主机或支持 `linux/amd64` 容器的环境。示例至少需要两个可用 CPU 核心。
- 镜像运行在 CPU 上，内置 Ubuntu 22.04 和 Open MPI 4。

## 1. 下载并加载 Docker 镜像

下载 [Docker 镜像压缩包（约 70 MB）](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz) 和 [SHA-256 校验文件](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/download/paper-cpu-v1/SHA256SUMS.txt)。测试日志和镜像标识也在 [发布页](https://github.com/Liulisen-9813/EITRay_SVO_BVH/releases/tag/paper-cpu-v1)。

```bash
sha256sum -c SHA256SUMS.txt
docker load -i eitray-svo-bvh-paper-cpu-v1-linux-amd64.tar.gz
docker run --rm eitray-svo-bvh:paper-cpu-v1 version
```

## 2. 运行内置算例

```bash
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

CubicRoom 使用 **tree7**（优化的 SVO-BVH），输入 **12 个三角面**，全局共 **32 条射线**，用 **2 个 MPI 进程**完成射线追踪（RT）和高斯波束累加（GB）。自检会核对 MPI 计数、VTK 文件头和全部 4,901 行频响数据。实际耗时随主机变化。

```text
PASS: CubicRoom, tree7, 12 triangles, 32 rays, 2 MPI ranks, 4901 FRF rows.
```

GitHub Actions 已完成镜像构建、导出和重新加载，并在关闭网络的容器中跑通了该算例。[查看通过的测试记录](https://github.com/Liulisen-9813/EITRay_SVO_BVH/actions/runs/46144788330)。

## 3. 保存与查看输出

在 Linux、macOS 或 WSL 中挂载输出目录，可以在容器退出后保留结果：

```bash
mkdir -p reviewer-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/reviewer-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 test --output /output
```

每次运行会在 `reviewer-output/` 下创建一个新的结果目录。

| 文件 | 内容 |
| --- | --- |
| `run.log` | 求解日志，包含 MPI 计数及 RT、GB 耗时 |
| `Zone_0_SPL_1.vtk` | 可用于可视化的声压级场 |
| `Zone_0_FRF_1.dat` | 接收点的频率响应 |

## 4. 运行独立算例

准备完整的 `Control` 目录，其中包含 `config.json`、配置引用的几何文件，以及所需的接收点和声源文件。下面用两个 MPI 进程示范。正式运行时按实际配置设置 `--ranks`，并分配至少同等数量的 CPU 核心。

```bash
mkdir -p case-output
docker run --rm --network none --user "$(id -u):$(id -g)" \
  --mount "type=bind,src=$PWD/Control,dst=/input,readonly" \
  --mount "type=bind,src=$PWD/case-output,dst=/output" \
  eitray-svo-bvh:paper-cpu-v1 run --ranks 2 --input /input --output /output
```

## 论文规模的性能实验

CubicRoom 用于快速验证程序和求解输出。复核论文中的某项性能对比时，应使用该项对比对应的原始输入、各方法的程序版本和运行条件。以下配置来自 `tree1` 和 `tree2` 的正式实验记录。

| 算例 | 输入三角面数 | 全局射线数 |
| --- | ---: | ---: |
| Case02 · 单极子平板 | 50,000,000 | 100,000,000 |
| Case04 · 偶极子平板 | 50,000,000 | 100,000,000 |
| 上海 Z×16 | 20,000,000 | 40,000,000 |
| 上海 Z×16 | 20,000,000 | 80,000,000 |
| Case09 · 汽车外部 | 50,000,000 | 100,000,000 |
| Case08 · 飞机停机坪 | 50,000,000 | 100,000,000 |

正式实验使用 128、64、32、16 和 8 个 MPI 进程。复核时应匹配原始几何和控制文件、各方法的程序版本、MPI 进程数和绑核方式、CPU 和内存配置，以及计时口径。纯 RT 实验关闭 GB，报告的合计时间为建树时间加上完整 RT 的 rank-max 时间。CubicRoom 自检同时运行 RT 和 GB。

公开发布包提供 CubicRoom 输入。需要提供论文规模的复现包时，可将对应的模型和控制文件独立于镜像发布，并随附校验摘要、完整命令、硬件要求和参考耗时。

## 版本信息

| 项目 | 值 |
| --- | --- |
| 求解器 | EITRay 0.1.0，CPU，Linux AMD64 |
| 内部源码基线 | `8169ab97b46f4c9d47de1fc45719d14a5717940b` |
| 源码补丁 SHA-256 | `7ac4dc533612f8702e9242baed50a2e7134b74f3f3f92c2229043d4d69f04a46` |
| 可执行文件 SHA-256 | `b4f5124aee00d37119f61b33a82c9e5b6830d9d80472971943fea9d05f57139b` |

如果要用预编译程序重新构建镜像，将发布页中的 `eitray-paper-cpu-runtime.tar.gz` 解压到与 `Dockerfile` 同级的仓库根目录，再运行：

```bash
docker build --platform linux/amd64 -t eitray-svo-bvh:paper-cpu-v1 .
docker run --rm --network none eitray-svo-bvh:paper-cpu-v1 test
```

求解器许可和第三方声明位于镜像内的 `/opt/eitray/notices`。
