# ComfyUI + SeedVR2 视频超分（8GB 显存可跑）

面向 **RTX 4060 8GB** 这类消费级显卡的一键配置包。核心用途：把即梦 / Seedance 等生成的 AI 视频做**生成式超分（加自然细节，不做锐化）**。

## 这套包解决什么

- 一键装好 **ComfyUI（含原生 SeedVR2 支持）**
- 自动下载 **SeedVR2 3B int8** 模型（8GB 显存可用）
- 内置 **官方原生 SeedVR2 视频超分工作流**（ComfyUI 模板库同款）
- 附带启动脚本 + 桌面快捷方式

> 版本基线：本机实测 **ComfyUI v0.47.0**（自 0.28.0 起已原生支持 SeedVR2）。
> 原生节点：`SeedVR2Preprocess` / `SeedVR2Conditioning` / `SeedVR2PostProcessing` / `SeedVR2TemporalChunk` / `SeedVR2TemporalMerge`。
> 旧的第三方节点 `ComfyUI-SeedVR2_VideoUpscaler` 已停止维护，**本包不使用它**。

## 硬件与模型选择

| 显存 | 推荐模型 | 说明 |
|---|---|---|
| **8GB（本机 RTX 4060）** | `seedvr2_3b_int8_convrot`（3.2GB） | 官方视频超分模板默认款 |
| 12–16GB | 同上，可开更大分辨率 / 更长片段 | |
| 24GB+ | `seedvr2_7b_*`（7.9GB） | 细节更多 |

> 官方说明：字节更换过 3B 权重。当前 3B 更"强"，老版 3B（`seedvr2_3b_old_int8_convrot`）**偏软、更干净**——如果你特别反感锐化感，可以换老版 3B 试试，其它设置不变。

## 安装

```powershell
# 在 PowerShell 里执行（路径可改）
powershell -ExecutionPolicy Bypass -File .\install.ps1 -Target "G:\ComfyUI"
```

脚本会自动完成：克隆 ComfyUI → 建 venv → 装 torch(CUDA 13.0) → 装依赖 → 装 ComfyUI-Manager → 下载 SeedVR2 模型。

> 模型约 3.7GB，torch(cu130) 约 3GB，请预留磁盘与时间。
> **注意**：ComfyUI 0.46+ 要求 **CUDA 13（cu130）** 的 PyTorch，请先升级 NVIDIA 驱动到支持 CUDA 13 的版本（约 580 以上）。

## 启动

双击 `start_comfyui.bat`，或点桌面快捷方式。浏览器会自动打开 `http://127.0.0.1:8188`。

## 首次启动

第一次启动时，ComfyUI-Manager 会自动安装自己的依赖，可能**卡在 `## ComfyUI-Manager: installing dependencies.` 几分钟**，属正常现象，装完会自动开服。之后启动是秒开。

## 用法（SeedVR2 视频超分）

1. 打开 ComfyUI → 顶部 **模板 / Template Library** → 搜索 `SeedVR2` → 选 **"Upscale Video (SeedVR2 3B Int8)"**。
2. 把 `LoadVideo` 节点指向你的视频。
3. 关键参数（原生模板节点）：
   - `ResizeImageMaskNode`（scale by multiplier）：放大倍率，默认 `2`（8GB 建议 1.5–2，别一次拉 4x）
   - `UNETLoader`：`seedvr2_3b_int8_convrot.safetensors`
   - `VAELoader`：`seedvr2_ema_vae_fp16.safetensors`
   - `SeedVR2PostProcessing`：`color_correction_method`，可选，匹配原片颜色
   - `Video Slice`：长视频**打开**它（trim），分段超分再拼，避免 8GB 爆显存
   - `CreateVideo`：输出帧率（默认 30）
4. 输出到 `output/`（`SaveVideo` 前缀 `video/Upscaled_seedVR2`）。

> 本仓库也放了同一份工作流 JSON：`workflows/utility_seedvr2_3b_int8_upscale_video.json`，可直接拖进 ComfyUI 画布。

## 自检（可选）

装完想确认真的能跑，用仓库里的冒烟测试（服务器开着时执行）：

```powershell
G:\ComfyUI\venv\Scripts\python.exe .\tools\smoke_test_seedvr2.py --width 720 --height 1280 --scale 1.5
```

它会造一段 720×1280 测试片，跑完整 SeedVR2 链路，并打印输出分辨率（应为 1080×1920）。

## 实测基准（本机 RTX 4060 8GB / ComfyUI v0.47.0）

| 输入 | 倍数 | 输出 | 帧数 | 耗时 | 每帧 | 备注 |
|---|---|---|---|---|---|---|
| 128×128 | 2.0 | 256×256 | 9 | 5.8 s | 0.6 s | 首次加载模型 |
| 720×1280 | 1.5 | 1080×1920 | 9 | 60 s | 6.7 s | 冷启动 + tiled VAE |
| 480×854 | 1.5 | 720×1281 | 49 | 156 s | 3.19 s | 关 SageAttention（对照） |
| 480×854 | 1.5 | 720×1281 | 49 | **120 s** | **2.45 s** | **开 SageAttention（默认）** |

- 日志出现 `Ran out of memory when regular VAE decoding, retrying with tiled VAE decoding` 属**正常预期**，不是失败。
- 日志 `SeedVR2TemporalChunk auto: ... frames_per_chunk=1` 表示已按显存自动分段。

## 提速：已内置 SageAttention

`install.ps1` 会安装 **Triton + SageAttention** 两个 GPU 内核，`start_comfyui.bat` 已带 `--use-sage-attention`，开箱即用。

上表 480×854→720×1281 的对照：**156 s → 120 s，约 1.3×**，显存占用不变。
若不想要，把启动脚本里的 `--use-sage-attention` 去掉即可。

> 反例：`--highvram`（让模型常驻显存）在 8GB 上会**爆显存疯狂换页**，比默认还慢，**不要开**（已实测：卡死无进度）。
> 进一步提速要换 **GGUF 量化 + BlockSwap + torch.compile**（旧节点 `ComfyUI-SeedVR2_VideoUpscaler`），需另下一份模型，属进阶玩法。

## 速度预期（重要）

SeedVR2 是扩散模型，**耗时由显卡决定**，不是配置没调好。RTX 4060 8GB 上约 **2.5 s/帧**：

| 片段 | 帧数（24fps） | 预计 |
|---|---|---|
| 3 秒 | 72 | ~3 分钟 |
| 30 秒 | 720 | ~30 分钟 |

长片建议分段跑、攒着批量跑，别盯着进度条；倍率每提高一档，时间近线性增加。


## 8GB 显存避坑

- 长视频务必开 `Video Slice`（trim）分段。
- 倍率别超 2x；源尽量用即梦**直出或高码率**文件。
- 导出码率给足：4K H.264 ≥ 40 Mbps / H.265 ≥ 25 Mbps，否则刚补的细节会被压掉。

## 与"锐化"划清界限

- SeedVR2 是**扩散式生成**，加的是自然纹理，不是边缘锐化。
- 不要再叠加 Real-ESRGAN / Sharpen / USM 等锐化处理，否则前功尽弃。
- 画面内有文字的特写：超分倍率压到 ≤1.5x；文字清晰仍建议**后期贴图**，别指望超分修字。

## 目录

```
ComfyUI/                     本地安装目录（由 install.ps1 生成）
├─ venv/                     虚拟环境（不入库）
├─ custom_nodes/ComfyUI-Manager
├─ models/diffusion_models/seedvr2_3b_int8_convrot.safetensors
├─ models/vae/seedvr2_ema_vae_fp16.safetensors
└─ start_comfyui.bat         启动脚本
```

本仓库（配置包）：`README.md`、`install.ps1`、`start_comfyui.bat`、`models.md`、`workflows/`、`tools/`。
模型与 venv 体积太大，不入库，由脚本按 URL 下载。
