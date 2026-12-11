# KPL 官播团战可视化与本地模型评测

当两队同时站在主宰坑里，哪条画面证据能说明谁拿到了主宰？本项目从《王者荣耀》职业联赛（KPL）官播回放中选取 13 段团战，为每段提出一个具体的攻守问题，用 Qwen3-VL 4B、Qwen3-VL 8B 和 GPT-6.2 Astra Ultra 分别制作分析视频。同一编号对应同一段交手，便于对照三种版本的取证、选法和结论。

**[按片段对照下载 39 部成片](可视化分析结果/README.md)** · [按 4B、8B、Astra 分组下载](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/tag/films-v1) · [下载原始回放与构建包](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/tag/source-build-v1)

## 第 08 段里，谁拿到了暗影主宰？

第 08 段里，北京 JDG 和北京 WB 都在主宰坑边交手。局内 11:23，JDG 的中立资源计数从 2 升到 3，WB 保持在 3。到 11:25，JDG 一侧出现击杀暗影主宰的横幅。将两队的计数变化与横幅合起来，就能判定这次资源归属 JDG。

![第 08 段 Astra 成片，局内 11:25。主画面显示暗影主宰击杀横幅，底栏显示 JDG 资源增加 1 个、WB 增加 0 个。](docs/images/teamfight-08-astra.jpg)

每部成片都把双方经济折线、活动区域小地图和一项局势分析对齐到同一局内时钟。上图中，横幅遮住了 JDG 当时的经济读数，经济面板也标出了“遮挡”。可以暂停同一时刻，比较三个版本分别保留了哪些证据。[4B 成片](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/download/films-v1/4B-08.mp4) · [8B 成片](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/download/films-v1/8B-08.mp4) · [Astra 成片](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/download/films-v1/Astra-08.mp4)

## 纯净 harness 的两轮模型评测

预填方法轮在输入中给出分析方法，分别评价模型的原始回答（M）和经过编审、制图、渲染的交付成片（V）。自主选法轮让两款本地模型读取相同的三帧拼图、原始观测和 27 项指标，自行选择最适合回答该段问题的方法。Astra 版本与官播原帧用于复核。

| 评测项目 | Qwen3-VL 4B | Qwen3-VL 8B |
| --- | ---: | ---: |
| 预填方法轮 · 原答均分 M（满分 100） | 83.5 | 90.5 |
| 预填方法轮 · 成片均分 V（满分 100） | 97.0 | 97.7 |
| 预填方法轮 · 方法获评“优选” | 11 / 13 段 | 11 / 13 段 |
| 自主选法轮 · 方法获评“优选” | 7 / 13 段 | 9 / 13 段 |

13 段等权。预填方法轮中，8B 的原答均分高 7.0 分，两组在 11 段的成片评分相同。自主选法轮中，两款模型在第 08 段都选择了比较交锋地标；地点能说明谁在现场，却不足以确定主宰归属，因此该段两者的选法都被评为“不适合”。[逐片成绩与方法](results/逐片对照.tsv) · [评分细则](docs/评分细则.txt) · [实验记录](docs/实验记录文档.txt)

## 纯净 harness 与进化 agent 的构建结果

| 比较项 | 纯净 harness | 进化 agent |
| --- | --- | --- |
| 实验范围 | 13 段官播回放，比较 4B、8B 的原答、成片和选法 | 含操作者编排的预实验，取其中 6 段比较 12 种 skill、插件与工作流条件 |
| 成片与评分 | 4B、8B 各有 13 部参评成片，平均 V 分为 97.0、97.7 | 288 次制作中 286 部可解码（99.3%）。复读与看片的 23 对成片、小地图两种取图方式的 24 对成片，双方完整 V 分的覆盖均为 0 对 |
| 按模型看 | 自主选法获评优选的片段分别为 7/13 和 9/13 | 4B 可解码 144/144，8B 可解码 142/144。两次缺片都发生在第 02 段 8B 自主组选法后的返修 |

进化 agent 记录中可量化的一项改善来自第 03 段历史受控预实验。用同一局内时点的原帧补正经济读数后，四组的经济分项 V1 均从 17.86/25 提高到 25/25。该结果只覆盖这一段的经济分项。两套流程的整片质量差值仍缺少同条件配对评分。截至归档，计划中的 52 部正式片仍待交付。

**[查看纯净 harness 逐片评分与原答](纯净harness构建成绩/README.md)** · **[查看进化 agent 的 12 项条件与配对结果](进化agent构建成绩/README.md)** · [下载原始结果和证据视频](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/tag/experiment-results-v1)

## 重建第 01 段 Astra 成片

在 Windows 上，准备 Python 3.11 或更高版本。下载下表中的两个附件，解压到同一个仓库根目录，保留包内目录结构。工作目录路径请避开 `#` 字符，以便 FFmpeg 读取面板序列。

| 所需附件 | 内容 |
| --- | --- |
| [replays-clips-01-03.zip](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/download/source-build-v1/replays-clips-01-03.zip) | 前三段官播素材，第 01 段使用其中的中路攻守片段 |
| [render-workspace.zip](https://github.com/2274253750-hue/kpl-teamfight-analysis/releases/download/source-build-v1/render-workspace.zip) | 渲染脚本、分析数据、面板、参考声轨和 Windows 版 FFmpeg |

在仓库根目录打开 PowerShell，安装 Pillow 并渲染第 01 段。

```powershell
python -m pip install Pillow
python -X utf8 _work/astra/render.py 1
```

成片写入 `可视化分析结果/Astra-6.2-Ultra/`。归档时已重建第 01 段，时长 33.40 秒，音视频解码通过，SHA-256 与原成片一致。要运行本地模型，另需本地 Ollama 服务、相应的 Qwen3-VL 权重和构建输入。[完整构建步骤](build/README.md) · [Local Harness 使用说明](local-harness/README.md)

## 素材与制作文档

| 查找内容 | 入口 |
| --- | --- |
| 8 个原始 MP4 的文件名、所属下载包及校验值 | [原始素材清单](build/原始素材.tsv) · [构建与素材 ZIP 校验值](build/SHA256SUMS.txt) |
| 39 部成片的原始文件名、下载文件名和 SHA-256 | [成片清单](可视化分析结果/成片清单.tsv) |
| 如何从官播画面取证、选择指标和验收成片 | [制作提示词（Word）](docs/KPL官播关键团战可视化制作提示词.docx) · [27 项指标简表（PDF）](docs/KPL官播局势分析指标简表.pdf) |
| 如何调用模型、核对经济读数，以及怎样设计后续调参实验 | [Agent 构建指南](docs/agent构建指南.txt) · [调参实验方案](docs/调参实验方案.txt) |
