# -*- coding: utf-8 -*-
"""整理 04_底经分析：建子目录、移动文件、修正脚本内路径。"""
import os
_BASE = os.path.dirname(os.path.abspath(__file__))
import os
import re
import shutil

BASE = os.path.join(_BASE, "..")
DIRS = {"01_代码": ".py", "02_数据": ".json", "03_报告": ".md", "04_图表": ".png"}

# 建立子目录
for d in DIRS:
    os.makedirs(os.path.join(BASE, d), exist_ok=True)

# 顶层 README/REPORT 保持在根（入口文件）
KEEP_AT_ROOT = {"REPORT.md", "README.md", "INDEX.md"}

moved = []
for f in os.listdir(BASE):
    full = os.path.join(BASE, f)
    if not os.path.isfile(full):
        continue
    ext = os.path.splitext(f)[1]
    if f in KEEP_AT_ROOT:
        continue
    target = None
    for d, e in DIRS.items():
        if ext == e:
            target = os.path.join(BASE, d, f)
            break
    if target:
        shutil.move(full, target)
        moved.append((f, os.path.basename(os.path.dirname(target))))
print(f"移动 {len(moved)} 个文件")
for f, d in sorted(moved, key=lambda x: x[1]):
    print(f"  {d}  <-  {f}")

# 修正 .py 内的路径
PYDIR = os.path.join(BASE, "01_代码")
fixed = 0
for f in os.listdir(PYDIR):
    if not f.endswith(".py"):
        continue
    p = os.path.join(PYDIR, f)
    src = open(p, encoding="utf-8").read()
    orig = src
    # json 数据/输出 -> 02_数据
    src = re.sub(r'(04_底经分析\\)([A-Za-z_0-9]+\.json)', r'\1' + "02_数据" + r'\\\2', src)
    # sys.path.insert 的本目录 -> 01_代码
    src = src.replace('04_底经分析\01_代码")', '04_底经分析\\01_代码")')
    # 图表输出
    src = src.replace("04_底经分析\\nn_visualization.png", "04_底经分析\\04_图表\\nn_visualization.png")
    if src != orig:
        open(p, "w", encoding="utf-8").write(src)
        fixed += 1
        print(f"  路径修正: {f}")
print(f"\n修正 {fixed} 个脚本的路径")

# 清理工作区根的临时文件
for tmp in [r"c:\机器包_20260916\.pdf2.txt", r"c:\机器包_20260916\.pdf_extract.txt"]:
    if os.path.exists(tmp):
        os.remove(tmp)
        print(f"清理临时文件: {tmp}")

print("\n最终结构:")
for root, dirs, files in os.walk(BASE):
    if root == BASE:
        continue
    lvl = root.replace(BASE, "").count(os.sep)
    print(f"{'  '*lvl}{os.path.basename(root)}/  ({len(files)} files)")
root_files = [f for f in os.listdir(BASE) if os.path.isfile(os.path.join(BASE, f))]
print(f"  (根目录 {len(root_files)} files: {root_files})")
