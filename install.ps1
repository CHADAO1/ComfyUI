<#
  ComfyUI + SeedVR2 (3B int8) one-click installer for Windows.
  Target: 8GB VRAM NVIDIA GPUs (e.g. RTX 4060).

  Usage:
    powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target "G:\ComfyUI"
    powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target "G:\ComfyUI" -SkipModels
#>
param(
    [string]$Target = "G:\ComfyUI",
    [switch]$SkipModels
)

$ErrorActionPreference = "Stop"

function Info($m) { Write-Host "[ComfyUI-Setup] $m" -ForegroundColor Cyan }
function Die($m)  { Write-Host "[ERROR] $m" -ForegroundColor Red; exit 1 }

Info "Target directory: $Target"

# --- 1. prerequisites ---
foreach ($c in 'git', 'python') {
    if (-not (Get-Command $c -ErrorAction SilentlyContinue)) { Die "$c not found in PATH" }
}
Info ("git: " + (git --version))
Info ("python: " + (python --version))

# --- 2. clone ComfyUI ---
if (-not (Test-Path "$Target\main.py")) {
    Info "Cloning ComfyUI ..."
    git clone https://github.com/comfyanonymous/ComfyUI.git $Target
    if ($LASTEXITCODE -ne 0) { Die "git clone failed" }
}
else {
    Info "ComfyUI already present at $Target (skip clone)"
}

# --- 3. venv ---
$py = "$Target\venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Info "Creating virtual environment ..."
    python -m venv "$Target\venv"
}
& $py -m pip install --upgrade pip

# --- 4. PyTorch with CUDA 13.0 ---
# ComfyUI >= 0.46 requires a CUDA 13 (cu130) build; torch < 2.7 is not supported.
# Driver must support CUDA 13 (NVIDIA driver >= 580 or so).
Info "Installing PyTorch (CUDA 13.0). This is ~3 GB ..."
& $py -m pip install torch==2.11.0 torchvision==0.26.0 torchaudio==2.11.0 --index-url https://download.pytorch.org/whl/cu130
if ($LASTEXITCODE -ne 0) { Die "PyTorch install failed" }

# --- 5. ComfyUI requirements ---
Info "Installing ComfyUI requirements ..."
& $py -m pip install -r "$Target\requirements.txt"

# --- 6. ComfyUI-Manager ---
$manager = "$Target\custom_nodes\ComfyUI-Manager"
if (-not (Test-Path $manager)) {
    Info "Installing ComfyUI-Manager ..."
    git clone https://github.com/ltdrdata/ComfyUI-Manager.git $manager
}

# --- 6b. Fast attention kernels (Triton + SageAttention) ---
# SageAttention makes SeedVR2 roughly 1.3x faster (attention is the bottleneck).
# Windows + Python 3.12 + CUDA 13 has no compiler here, so use prebuilt wheels.
# start_comfyui.bat turns it on with --use-sage-attention.
Info "Installing Triton + SageAttention (fast attention kernels) ..."
& $py -m pip install -U "triton-windows==3.7.1.post27" --no-warn-script-location
$saWheel = Join-Path $env:TEMP "sageattention-2.2.0+cu130.post4-cp312-cp312-win_amd64.whl"
if (-not (Test-Path $saWheel)) {
    curl.exe -L --retry 3 -o $saWheel "https://huggingface.co/marduk191/cp312_cu130_windows_wheels/resolve/main/sageattention-2.2.0%2Bcu130torch2.9.0andhigher.post4-cp312-cp312-win_amd64.whl"
}
& $py -m pip install --no-deps $saWheel --no-warn-script-location

# --- 7. SeedVR2 models (native) ---
# SeedVR2 is built into ComfyUI >= 0.28.0; only the model files are needed.
if (-not $SkipModels) {
    Info "Downloading SeedVR2 models (~3.7 GB) ..."
    New-Item -ItemType Directory -Force -Path "$Target\models\vae", "$Target\models\diffusion_models" | Out-Null

    $vae = "$Target\models\vae\seedvr2_ema_vae_fp16.safetensors"
    $dit = "$Target\models\diffusion_models\seedvr2_3b_int8_convrot.safetensors"

    if (-not (Test-Path $vae)) {
        curl.exe -L --retry 3 -C - -o $vae "https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/vae/seedvr2_ema_vae_fp16.safetensors"
    }
    if (-not (Test-Path $dit)) {
        curl.exe -L --retry 3 -C - -o $dit "https://huggingface.co/Comfy-Org/SeedVR2/resolve/main/diffusion_models/seedvr2_3b_int8_convrot.safetensors"
    }
}

Info "Done. Launch ComfyUI with start_comfyui.bat"
