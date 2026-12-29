# 图表美化样品包（Zipline 自动渲染）

给科研服务（图表美化）用的 before/after 样品图，6 组：分组柱状图
（误差线+显著性）、折线图（置信带）、散点+回归、箱线图、热力图、
小提琴图。每组一张左右拼图 PNG（250 dpi），另有一张总览图
`00_overview.png`，方便手机一屏看完、直接发闲鱼/小红书报价。

## 怎么跑

- 本地：`python3 render_samples.py out`，图片生成到 `out/`。
- 云端（Zipline）：把本目录的 `render_samples.py` 和
  `chart-samples.yml`（放仓库 `.github/workflows/` 下）提交到
  liudianbee 组织下已接 Zipline 的仓库，然后在 GitHub 仓库
  Actions 页选 **Chart samples → Run workflow** 手动触发。
  跑完在该次 run 页面底部 **Artifacts** 下载 `chart-samples.zip`。

## 额度估算

单次运行约 1–3 分钟（装字体和依赖占大头，画图本身几秒），
2 核 runner 约耗 2–6 vCPU-分钟。每月免费 12,000 vCPU-分钟，
够跑两千次以上，实际按需手动触发即可。

## 字体

脚本自动探测 Noto Sans/Serif CJK、文泉驿；workflow 里用 apt 装
`fonts-noto-cjk` 保证中文正常。若环境无中文字体，标签自动回退
英文，图角标注同步切换，不会出乱码方块。

## 边界

- 全部数据为脚本内自制的**示意数据**，每张图角落有标注；
  只展示美化效果，不代表任何真实实验结果。
- 不往仓库和 workflow 里放客户资料、真实数据或任何密钥；
  workflow 无 secrets。客户图只在本地处理，不上云端 runner。
