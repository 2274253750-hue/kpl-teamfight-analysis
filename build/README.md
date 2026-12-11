# 从官播素材重建分析视频

每个 ZIP 都以工作区根目录为起点。下载后将所需附件解压到同一个仓库目录，保留中文文件名。在 Windows 上使用不含 `#` 的目录，FFmpeg 需要按相对路径打开面板序列。[项目 Releases](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases) · [各 ZIP 的 SHA-256](SHA256SUMS.txt) · [原始 MP4 与素材包对照](原始素材.tsv)

| 附件 | 用途 |
| --- | --- |
| `replays-clips-01-03.zip` | 01、02、03 三个有独立文件名的选材片段 |
| `replay-g4.zip` 至 `replay-g7.zip` | JDG 对 WB 第 4 至第 7 局的四份回放，每局一包 |
| `replay-nov11.zip` | 11 月 11 日的原始录屏 |
| `render-workspace.zip` | 还原 `_work/`，包括 13 段的观测、模型答卷、面板、时间戳、历史 4B 参考声画和 Windows FFmpeg |
| `local-harness-inputs.zip` | 还原 `local-harness/` 和纯净构建成绩目录，包含模型适配器、工具、技能、制作提示、共同输入、初始答卷及运行命令 |

## 试做第 01 段

先准备 Windows、Python 3.11 或更高版本及 Pillow。第 01 段的 Astra 版本只需解压三段选材包和渲染工作区包。打开 PowerShell，在仓库根目录运行以下命令。

```powershell
python -m pip install Pillow
python -X utf8 _work/astra/render.py 1
```

成片写入 `可视化分析结果/Astra-6.2-Ultra/`。这条命令使用归档中的分析与声轨。本次归档验证中，第 01 段成片时长 33.40 秒，音视频解码通过，文件 SHA-256 与原实验成片相同。其他片段所需的回放文件可在对应案例的 `source` 字段中查到。[13 份案例定义](../_work/cases/)

## 运行本地模型

解压本地模型构建包，启动已部署 Qwen3-VL 的 Ollama 服务。历史脚本从工作区根目录读取制作提示词和指标简表，首次运行前从 `docs/` 复制原件。以下命令列出可用模型。

```powershell
Copy-Item -LiteralPath 'docs/KPL官播关键团战可视化制作提示词.docx','docs/KPL官播局势分析指标简表.pdf' -Destination .
Set-Location local-harness
python -X utf8 -m local_harness models
```

历史配置采用 Qwen3-VL 4B 与 8B Instruct 的 Q4_K_M 量化。模型权重由本机 Ollama 提供。模型调用、定点取帧与交叉核验的参数见原指南。[Agent 构建指南](../docs/agent构建指南.txt) · [Local Harness 使用说明](../local-harness/README.md)
