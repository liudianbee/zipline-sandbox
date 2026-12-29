#!/usr/bin/env python3
"""图表美化样品包：6 组 before/after 对比图（全部为自制示意数据）。

用法: python3 render_samples.py [输出目录，默认 out/]
字体: 自动探测 Noto Sans/Serif CJK、文泉驿；找不到中文字体时
      标签自动回退英文（图角标注 Illustrative data）。
"""
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

rng = np.random.default_rng(42)

# ---------- 字体探测 ----------
CJK_CANDIDATES = [
    "Noto Sans CJK SC", "Noto Sans CJK JP", "Noto Serif CJK SC",
    "WenQuanYi Micro Hei", "WenQuanYi Zen Hei", "Source Han Sans SC",
]
_available = {f.name for f in font_manager.fontManager.ttflist}
CJK_FONT = next((c for c in CJK_CANDIDATES if c in _available), None)
ZH = CJK_FONT is not None
plt.rcParams["font.family"] = [CJK_FONT] if ZH else ["DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False
print(f"font: {CJK_FONT or 'DejaVu Sans (no CJK, English labels)'}")

def t(zh, en):
    return zh if ZH else en

NOTE = t("示意数据", "Illustrative data")
PALETTE = ["#3B6EA5", "#C1666B", "#5A9367", "#E0A458", "#7D6BA8", "#4FA3A5"]

def new_pair(title_zh, title_en):
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.6))
    fig.suptitle(t(title_zh, title_en), fontsize=15, fontweight="bold", y=0.99)
    axes[0].set_title("Before", fontsize=12, color="#888888")
    axes[1].set_title("After", fontsize=12, color="#222222", fontweight="bold")
    fig.text(0.99, 0.01, NOTE, ha="right", va="bottom", fontsize=9, color="#999999")
    return fig, axes

def ugly(ax):
    ax.grid(True, which="both", linewidth=0.6)
    ax.tick_params(labelsize=8)
    for s in ax.spines.values():
        s.set_visible(True)

def pretty(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E6E6E6", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=11)

def save(fig, out, name):
    path = os.path.join(out, name)
    fig.tight_layout(rect=[0, 0.03, 1, 0.94])
    fig.savefig(path, dpi=250, facecolor="white")
    plt.close(fig)
    print("wrote", path)
    return path


def boxplot_compat(ax, data, labels, **kw):
    """matplotlib<3.9 用 labels=，>=3.9 用 tick_labels=。"""
    try:
        return ax.boxplot(data, tick_labels=labels, **kw)
    except TypeError:
        return ax.boxplot(data, labels=labels, **kw)

# ---------- 1. 分组柱状图：误差线 + 显著性 ----------
def chart_bar(out):
    groups = [t("对照", "Control"), t("低剂量", "Low"), t("高剂量", "High")]
    a = np.array([10.2, 13.5, 17.8]); b = np.array([9.6, 11.9, 14.1])
    ea = np.array([1.1, 1.4, 1.6]); eb = np.array([0.9, 1.2, 1.3])
    x = np.arange(3); w = 0.36
    fig, (ax0, ax1) = new_pair("分组柱状图", "Grouped bar chart")
    ax0.bar(x - w/2, a, w, yerr=ea, capsize=3, label=t("处理组", "Treated"))
    ax0.bar(x + w/2, b, w, yerr=eb, capsize=3, label=t("空白组", "Blank"))
    ax0.set_xticks(x, groups); ax0.legend(fontsize=8)
    ax0.set_ylabel(t("采食量 (g)", "Intake (g)"), fontsize=9); ugly(ax0)
    ax1.bar(x - w/2, a, w, yerr=ea, capsize=4, color=PALETTE[0],
            error_kw=dict(ecolor="#444444"), label=t("处理组", "Treated"))
    ax1.bar(x + w/2, b, w, yerr=eb, capsize=4, color="#B9C6D2",
            error_kw=dict(ecolor="#444444"), label=t("空白组", "Blank"))
    for xi, v, e in zip(x - w/2, a, ea):
        ax1.text(xi, v + e + 0.5, f"{v:.1f}", ha="center", fontsize=11, fontweight="bold")
    # 显著性括号（高剂量组）
    y = 21.8
    ax1.plot([x[2]-w/2, x[2]-w/2, x[2]+w/2, x[2]+w/2], [y-0.6, y, y, y-0.6],
             color="#222222", lw=1.2)
    ax1.text(x[2], y + 0.3, "**", ha="center", fontsize=14)
    ax1.set_xticks(x, groups); ax1.set_ylim(0, 24.2)
    ax1.set_ylabel(t("采食量 (g)", "Intake (g)"), fontsize=12)
    ax1.legend(frameon=False, fontsize=11); pretty(ax1)
    return save(fig, out, "01_grouped_bar.png")

# ---------- 2. 折线图：多组 + 置信带 ----------
def chart_line(out):
    days = np.arange(0, 15)
    series = [(t("处理组", "Treated"), 20 + 2.6*days + rng.normal(0, 1.2, 15)),
              (t("对照组", "Control"), 20 + 1.4*days + rng.normal(0, 1.2, 15))]
    fig, (ax0, ax1) = new_pair("折线图（置信带）", "Line chart with CI band")
    for name, y in series:
        ax0.plot(days, y, marker="o", label=name)
    ax0.legend(fontsize=8)
    ax0.set_xlabel(t("天数", "Days"), fontsize=9)
    ax0.set_ylabel(t("群势指数", "Colony index"), fontsize=9); ugly(ax0)
    for (name, y), c in zip(series, PALETTE):
        # 简单平滑 + 置信带（示意）
        k = np.ones(3) / 3
        ys = np.convolve(np.pad(y, 1, mode="edge"), k, mode="valid")
        ax1.fill_between(days, ys - 2.2, ys + 2.2, color=c, alpha=0.16, lw=0)
        ax1.plot(days, ys, color=c, lw=2.6, marker="o", ms=4)
        ax1.text(days[-1] + 0.3, ys[-1], name, color=c, fontsize=12,
                 fontweight="bold", va="center")
    ax1.set_xlim(0, 16.5)
    ax1.set_xlabel(t("天数", "Days"), fontsize=12)
    ax1.set_ylabel(t("群势指数", "Colony index"), fontsize=12); pretty(ax1)
    return save(fig, out, "02_line_ci.png")

# ---------- 3. 散点 + 回归 ----------
def chart_scatter(out):
    x = rng.uniform(0, 10, 60)
    y = 2.1 * x + 5 + rng.normal(0, 3.2, 60)
    fig, (ax0, ax1) = new_pair("散点图 + 回归", "Scatter with regression")
    ax0.scatter(x, y)
    ax0.set_xlabel(t("温度 (°C)", "Temp (°C)"), fontsize=9)
    ax0.set_ylabel(t("出勤次数", "Foraging trips"), fontsize=9); ugly(ax0)
    coef = np.polyfit(x, y, 1)
    xs = np.linspace(0, 10, 50)
    r = np.corrcoef(x, y)[0, 1]
    ax1.scatter(x, y, s=52, color=PALETTE[0], alpha=0.75,
                edgecolors="white", linewidths=0.7, zorder=3)
    ax1.plot(xs, np.polyval(coef, xs), color=PALETTE[1], lw=2.6)
    ax1.text(0.4, 23.2, f"y = {coef[0]:.2f}x + {coef[1]:.1f}\nR² = {r**2:.2f}",
             fontsize=12, bbox=dict(boxstyle="round,pad=0.45", fc="#F4F6F8", ec="none"))
    ax1.set_xlabel(t("温度 (°C)", "Temp (°C)"), fontsize=12)
    ax1.set_ylabel(t("出勤次数", "Foraging trips"), fontsize=12); pretty(ax1)
    return save(fig, out, "03_scatter_regression.png")

# ---------- 4. 箱线图 ----------
def chart_box(out):
    labels = [t("春", "Spring"), t("夏", "Summer"), t("秋", "Autumn"), t("冬", "Winter")]
    data = [rng.normal(m, s, 40) for m, s in [(12, 2), (18, 3), (14, 2.5), (8, 1.6)]]
    fig, (ax0, ax1) = new_pair("箱线图", "Box plot")
    boxplot_compat(ax0, data, labels)
    ax0.set_ylabel(t("储蜜量 (kg)", "Honey stores (kg)"), fontsize=9); ugly(ax0)
    bp = boxplot_compat(ax1, data, labels, patch_artist=True, widths=0.55,
                     medianprops=dict(color="#222222", lw=2),
                     boxprops=dict(edgecolor="#444444"),
                     whiskerprops=dict(color="#888888"),
                     capprops=dict(color="#888888"),
                     flierprops=dict(marker="o", ms=4, mfc="#BBBBBB", mec="none"))
    for patch, c in zip(bp["boxes"], PALETTE):
        patch.set_facecolor(c); patch.set_alpha(0.75)
    for i, d in enumerate(data, 1):
        ax1.text(i, np.median(d) + 3.4, f"{np.median(d):.1f}", ha="center",
                 fontsize=11, fontweight="bold")
    ax1.set_ylabel(t("储蜜量 (kg)", "Honey stores (kg)"), fontsize=12); pretty(ax1)
    return save(fig, out, "04_boxplot.png")

# ---------- 5. 热力图 ----------
def chart_heatmap(out):
    genes = [f"Gene{i}" for i in range(1, 9)]
    conds = [t("对照", "Ctrl"), "6h", "24h", "72h"]
    m = rng.normal(0, 1, (8, 4)); m[:3, 1:] += 1.6; m[5:, 2:] -= 1.5
    fig, (ax0, ax1) = new_pair("热力图", "Heatmap")
    im0 = ax0.imshow(m, cmap="jet", aspect="auto")
    ax0.set_xticks(range(4), conds, fontsize=8)
    ax0.set_yticks(range(8), genes, fontsize=8)
    fig.colorbar(im0, ax=ax0, shrink=0.85)
    im1 = ax1.imshow(m, cmap="RdBu_r", vmin=-2.5, vmax=2.5, aspect="auto")
    ax1.set_xticks(range(4), conds, fontsize=11)
    ax1.set_yticks(range(8), genes, fontsize=11)
    for i in range(8):
        for j in range(4):
            ax1.text(j, i, f"{m[i, j]:.1f}", ha="center", va="center", fontsize=9,
                     color="white" if abs(m[i, j]) > 1.4 else "#222222")
    cb = fig.colorbar(im1, ax=ax1, shrink=0.85)
    cb.set_label(t("log2 倍数变化", "log2 fold change"), fontsize=11)
    ax1.set_title("After", fontsize=12, fontweight="bold")
    return save(fig, out, "05_heatmap.png")

# ---------- 6. 小提琴图 ----------
def chart_violin(out):
    labels = [t("中蜂", "A. cerana"), t("西蜂", "A. mellifera"), t("杂交群", "Hybrid")]
    data = [rng.normal(m, s, 120) for m, s in [(0.92, 0.11), (1.05, 0.14), (0.99, 0.09)]]
    fig, (ax0, ax1) = new_pair("小提琴图", "Violin plot")
    ax0.violinplot(data)
    ax0.set_xticks([1, 2, 3], labels, fontsize=8)
    ax0.set_ylabel(t("单蜂重 (g)", "Bee weight (g)"), fontsize=9); ugly(ax0)
    vp = ax1.violinplot(data, widths=0.6, showmedians=False, showextrema=False)
    for body, c in zip(vp["bodies"], PALETTE):
        body.set_facecolor(c); body.set_alpha(0.65); body.set_edgecolor("#444444")
    for i, d in enumerate(data, 1):
        q1, med, q3 = np.percentile(d, [25, 50, 75])
        ax1.plot([i, i], [q1, q3], color="#222222", lw=5, solid_capstyle="round")
        ax1.scatter([i], [med], s=42, color="white", edgecolors="#222222", zorder=5)
        ax1.text(i, q3 + 0.13, f"{med:.2f}", ha="center", fontsize=11, fontweight="bold")
    ax1.set_xticks([1, 2, 3], labels, fontsize=12)
    ax1.set_ylabel(t("单蜂重 (g)", "Bee weight (g)"), fontsize=12); pretty(ax1)
    return save(fig, out, "06_violin.png")

def overview(paths, out):
    """拼一张总览图，方便手机一屏看完 6 组。"""
    try:
        from PIL import Image
    except ImportError:
        print("PIL missing, skip overview")
        return None
    imgs = [Image.open(p) for p in paths]
    w = min(im.width for im in imgs)
    imgs = [im.resize((w, int(im.height * w / im.width))) for im in imgs]
    sheet = Image.new("RGB", (w, sum(im.height for im in imgs)), "white")
    y = 0
    for im in imgs:
        sheet.paste(im, (0, y)); y += im.height
    path = os.path.join(out, "00_overview.png")
    sheet.save(path)
    print("wrote", path)
    return path

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out"
    os.makedirs(out, exist_ok=True)
    paths = [chart_bar(out), chart_line(out), chart_scatter(out),
             chart_box(out), chart_heatmap(out), chart_violin(out)]
    overview(paths, out)
    print(f"done: {len(paths)} charts -> {out}/")

if __name__ == "__main__":
    main()
