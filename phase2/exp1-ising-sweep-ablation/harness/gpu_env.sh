#!/usr/bin/env bash
# Put the venv's bundled CUDA-12 libs on LD_LIBRARY_PATH so JAX's cuda12 plugin initialises on the
# RTX 4060 Laptop GPU. WITHOUT this, JAX's cuSPARSE version-check fails against the system CUDA 13.2
# and silently falls back to CPU (BACKEND: cpu). WITH it: BACKEND: gpu, CudaDevice(id=0).
# Source this before any upstream invocation that should run on the GPU.
#   source harness/gpu_env.sh   (run from the experiment dir or anywhere; UP is resolved absolutely)
_UP="$(cd "$(dirname "${BASH_SOURCE[0]}")/../../.." && pwd)/upstream"
_NV="$_UP/.venv/lib/python3.13/site-packages/nvidia"
export LD_LIBRARY_PATH="$_NV/cusparse/lib:$_NV/cublas/lib:$_NV/cuda_runtime/lib:$_NV/cudnn/lib:$_NV/cufft/lib:$_NV/cusolver/lib:$_NV/nccl/lib:$_NV/nvjitlink/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export UP="$_UP"
