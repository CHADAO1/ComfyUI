# SeedVR2 模型清单

官方仓库：<https://huggingface.co/Comfy-Org/SeedVR2>
国内镜像：<https://modelscope.cn/models/Comfy-Org/SeedVR2>

## 本机默认（8GB 显存）

| 用途 | 文件 | 大小 | 存放位置 |
|---|---|---|---|
| diffusion model | `seedvr2_3b_int8_convrot.safetensors` | 3.22 GB | `models/diffusion_models/` |
| VAE | `seedvr2_ema_vae_fp16.safetensors` | 478 MB | `models/vae/` |

## 可选：更"软、更干净"的老版 3B

字节更换过 3B 权重。老版权重 `seedvr2_3b_old_int8_convrot.safetensors`（3.22 GB，同目录）画面偏软、更干净；把工作流里 `unet_name` 换成它即可，其它设置不变。

## 可选：7B（需 24GB+ 显存）

`seedvr2_7b_int8_convrot.safetensors`（7.95 GB）等，见官方仓库 `diffusion_models/`。

## 下载（镜像加速）

```powershell
$base = "https://huggingface.co/Comfy-Org/SeedVR2/resolve/main"
curl.exe -L -C - -o models\vae\seedvr2_ema_vae_fp16.safetensors            "$base/vae/seedvr2_ema_vae_fp16.safetensors"
curl.exe -L -C - -o models\diffusion_models\seedvr2_3b_int8_convrot.safetensors "$base/diffusion_models/seedvr2_3b_int8_convrot.safetensors"
```

下载慢时把域名换成 `hf-mirror.com`。
