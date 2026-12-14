#!/usr/bin/env bash
set -euo pipefail

# Render serves CPU requests. Install an explicit CPU wheel before the common
# requirements so a Linux CUDA distribution is not selected by default.
python -m pip install --force-reinstall 'torch==2.6.0+cpu' --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
python -c 'import torch; print("ML_RUNTIME torch=", torch.__version__, "cuda=", torch.version.cuda, flush=True); assert torch.version.cuda is None, "Expected CPU-only PyTorch"'
