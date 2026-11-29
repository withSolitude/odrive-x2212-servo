# -*- coding: utf-8 -*-
import csv
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
plt.rcParams["font.sans-serif"]=["Microsoft YaHei","SimHei"]; plt.rcParams["axes.unicode_minus"]=False
D=r"D:/deepseek_work_place/pmsm_servo/data/exp/"; F=r"D:/deepseek_work_place/pmsm_servo/fig/"
def load(fn):
    rows=[]
    with open(D+fn) as f:
        r=csv.reader(f); next(r)
        for row in r: rows.append([float(x) for x in row])
    return rows
fig, ax = plt.subplots(1,2, figsize=(11.5,4))
for fn,lab in (("final_step30.csv","30°"),("final_step90.csv","90°"),("final_step180.csv","180°")):
    rows=load(fn)
    t0=next(r[0] for r in rows if r[1]>rows[0][1]+1)
    ax[0].plot([r[0]-t0 for r in rows],[r[1]-rows[0][1] for r in rows],lw=1.3,label=lab)
ax[0].set_xlim(-0.02,0.3); ax[0].set_xlabel("t / s"); ax[0].set_ylabel("位置 / (°)")
ax[0].grid(alpha=.3); ax[0].legend(); ax[0].set_title("整定后阶跃响应（24 V / 6 A / 65-0.032+GS）")
s0=load("final_sine_noff.csv"); s1=load("final_sine_ff.csv")
ax[1].plot([r[0] for r in s0],[r[2]-s0[0][2] for r in s0],'k--',lw=1,label="指令")
ax[1].plot([r[0] for r in s0],[r[1]-s0[0][2] for r in s0],'C0',lw=1,label="无前馈 (RMS 0.94°)")
ax[1].plot([r[0] for r in s1],[r[1]-s1[0][2] for r in s1],'C3',lw=1,label="速度前馈 (RMS 0.72°)")
ax[1].set_xlim(1.5,5.5); ax[1].set_xlabel("t / s"); ax[1].set_ylabel("位置 / (°)")
ax[1].grid(alpha=.3); ax[1].legend(); ax[1].set_title("0.5 Hz ±15° 正弦跟踪")
plt.tight_layout(); plt.savefig(F+"fig_exp6_final.png",dpi=150); plt.close()
print("ok")
