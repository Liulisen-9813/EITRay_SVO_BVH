FROM ubuntu:22.04
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends openmpi-bin libopenmpi3 libstdc++6 python3 \
    && rm -rf /var/lib/apt/lists/*
LABEL org.opencontainers.image.title="EITRay SVO-BVH CPU reviewer artifact" \
      org.opencontainers.image.source="https://github.com/Liulisen-9813/EITRay_SVO_BVH" \
      org.opencontainers.image.version="paper-cpu-v1"
ENV OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 EITRAY_BVH_CACHE=0 \
    EITRAY_ARTIFACT_DIR=/opt/eitray HOME=/tmp PYTHONUNBUFFERED=1
COPY runtime/ /opt/eitray/
COPY reviewer.py /opt/eitray/reviewer.py
RUN cd /opt/eitray && sha256sum --strict --check SHA256SUMS \
    && chmod 755 bin/EITRay_CPU && bin/EITRay_CPU --version
RUN groupadd --gid 65532 reviewer && useradd --no-create-home --uid 65532 --gid reviewer reviewer
USER reviewer:reviewer
WORKDIR /tmp
ENTRYPOINT ["python3", "/opt/eitray/reviewer.py"]
CMD ["test"]
