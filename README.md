# ComfyUI + SeedVR2 视频超分（8GB 显存可跑）

面向 **RTX 4060 8GB** 这类消费级显卡的一键配置包。核心用途：把即梦 / Seedance 等生成的 AI 视频做**生成式超分（加自然细节，不做锐化）**。

## 这套包解决什么

- 一键装好 **ComfyUI（含原生 SeedVR2 支持）**
- 自动下载 **SeedVR2 3B int8** 模型（8GB 显存可用）
- 内置 **官方原生 SeedVR2 视频超分工作流**（ComfyUI 模板库同款）
- 附带启动脚本 + 桌面快捷方式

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

脚本会自动完成：克隆 ComfyUI → 建 venv → 装 torch(CUDA 12.4) → 装依赖 → 装 ComfyUI-Manager → 下载 SeedVR2 模型。

> 模型约 3.7GB，torch(cu124) 约 2.5GB，请预留磁盘与时间。

## 启动

双击 `start_comfyui.bat`，或点桌面快捷方式。浏览器会自动打开 `http://127.0.0.1:8188`。

## 用法（SeedVR2 视频超分）

1. 打开 ComfyUI → 顶部 **模板 / Template Library** → 搜索 `SeedVR2` → 选 **"Upscale Video (SeedVR2 3B Int8)"**。
2. 把 `LoadVideo` 节点指向你的视频。
3. 关键参数（原生模板）：
   - `scale_multiplier`：放大倍率，默认 `2`（8GB 建议 1.5–2，别一次拉 4x）
   - `denoise = 1`：完全还原
   - `color_correction_method`：可选，匹配原片颜色
   - `trim_video`：长视频**打开**它，分段超分再拼，避免 8GB 爆显存
4. 输出到 `output/`。

> 本仓库也放了同一份工作流 JSON：`workflows/utility_seedvr2_3b_int8_upscale_video.json`，可直接拖进 ComfyUI 画布。

## 8GB 显存避坑

- 长视频务必开 `trim_video` 分段。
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

本仓库（配置包）：`README.md`、`install.ps1`、`start_comfyui.bat`、`workflows/`、`models.md`。
模型与 venv 体积太大，不入库，由脚本按 URL 下载。
