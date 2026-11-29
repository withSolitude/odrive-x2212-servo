# -*- coding: utf-8 -*-
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei","SimHei"]
plt.rcParams["axes.unicode_minus"] = False
D = r"D:/deepseek_work_place/pmsm_servo/data/exp/"
F = r"D:/deepseek_work_place/pmsm_servo/fig/"
def load(fn):
    rows=[]
    with open(D+fn) as f:
        r=csv.reader(f); next(r)
        for row in r: rows.append([float(x) for x in row])
    return rows
a = load("B1_step90.csv")     # 12V
b = load("D2_step90_24v.csv") # 24V tuned
fig, ax = plt.subplots(1,2, figsize=(11,3.9))
for rows, lab, c in ((a,"12 V / 4 A / 20-0.010","C0"), (b,"24 V / 6 A / 35-0.018","C3")):
    t0 = next(r[0] for r in rows if r[1] > rows[0][1] + 1)
    ax[0].plot([r[0]-t0 for r in rows], [r[1]-rows[0][1] for r in rows], c, lw=1.4, label=lab)
    ax[1].plot([r[0]-t0 for r in rows], [r[3] for r in rows], c, lw=1.2, label=lab)
ax[0].axhline(90, color='k', ls='--', lw=1)
ax[0].set_xlim(-0.02,0.4); ax[0].set_ylim(0,100)
ax[0].set_xlabel('t / s'); ax[0].set_ylabel('位置 / (°)'); ax[0].grid(alpha=.3); ax[0].legend()
ax[0].set_title('90° 阶跃：升压与增益整定前后')
ax[1].set_xlim(-0.02,0.4); ax[1].set_xlabel('t / s'); ax[1].set_ylabel('i_q / A')
ax[1].grid(alpha=.3); ax[1].legend(); ax[1].set_title('q 轴电流对比')
plt.tight_layout(); plt.savefig(F+"fig_exp5_24v.png", dpi=150); plt.close()
print("ok")
