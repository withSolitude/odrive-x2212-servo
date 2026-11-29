# -*- coding: utf-8 -*-
import csv, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei"]
plt.rcParams["axes.unicode_minus"] = False
D = r"D:/deepseek_work_place/pmsm_servo/data/exp/"
F = r"D:/deepseek_work_place/pmsm_servo/fig/"

def load(fn):
    rows = []
    with open(D+fn) as f:
        r = csv.reader(f); hdr = next(r)
        for row in r: rows.append([float(x) for x in row])
    return hdr, rows

# ---------- 图1 阶跃 ----------
h1, a1 = load("A1_step30.csv")   # t,pos,vel,iq,ref
h2, b1 = load("B1_step90.csv")   # t,pos,vel,iq
fig, ax = plt.subplots(2,2, figsize=(11,6.6))
ax[0,0].plot([r[0] for r in a1],[r[4] for r in a1],'k--',lw=1,label='指令')
ax[0,0].plot([r[0] for r in a1],[r[1] for r in a1],'C0',label='实测')
ax[0,0].set_xlim(0,1.2); ax[0,0].set_title('(a) 30° 阶跃（限流 8 A）')
ax[0,0].set_xlabel('t / s'); ax[0,0].set_ylabel('位置 / (°)'); ax[0,0].grid(alpha=.3); ax[0,0].legend()
ax[0,1].plot([r[0] for r in a1],[r[3] for r in a1],'C3')
ax[0,1].set_title('(b) 30° 阶跃 q 轴电流'); ax[0,1].set_xlabel('t / s'); ax[0,1].set_ylabel('i_q / A')
ax[0,1].grid(alpha=.3); ax[0,1].set_xlim(0,1.2)
ax[1,0].plot([r[0] for r in b1],[r[1] for r in b1],'C0',label='实测')
ax[1,0].axvline(0.05,color='k',ls='--',lw=1)
ax[1,0].set_xlim(0,1.2); ax[1,0].set_title('(c) 90° 阶跃（限流 8 A）')
ax[1,0].set_xlabel('t / s'); ax[1,0].set_ylabel('位置 / (°)'); ax[1,0].grid(alpha=.3)
ax[1,1].plot([r[0] for r in b1],[r[2] for r in b1],'C2')
ax[1,1].set_title('(d) 90° 阶跃速度'); ax[1,1].set_xlabel('t / s'); ax[1,1].set_ylabel('转速 / (turn/s)')
ax[1,1].grid(alpha=.3); ax[1,1].set_xlim(0,1.2)
plt.tight_layout(); plt.savefig(F+"fig_exp1_step.png",dpi=150); plt.close()

# ---------- 图2 正弦 ----------
h3, a2 = load("A2_sine.csv")
t=[r[0] for r in a2]; ref=[r[4] for r in a2]; pos=[r[1] for r in a2]; iq=[r[3] for r in a2]
fig, ax = plt.subplots(2,1, figsize=(10,6))
ax[0].plot(t,ref,'k--',lw=1.2,label='指令'); ax[0].plot(t,pos,'C0',lw=1.2,label='实测')
ax[0].set_ylabel('位置 / (°)'); ax[0].grid(alpha=.3); ax[0].legend(); ax[0].set_title('0.5 Hz、±15° 正弦跟踪实测')
ax[1].plot(t,[r-d for r,d in zip(pos,ref)],'C3'); ax[1].grid(alpha=.3)
ax[1].set_ylabel('跟踪误差 / (°)'); ax[1].set_xlabel('t / s')
plt.tight_layout(); plt.savefig(F+"fig_exp2_sine.png",dpi=150); plt.close()

# ---------- 图3 低速纹波 ----------
h4, v0 = load("B2_vel10.csv")     # t,vel,iq,pos
h5, v1 = load("B3_vel10_ff.csv")
fig, ax = plt.subplots(2,1, figsize=(10,6.4))
ax[0].plot([r[0] for r in v0],[r[1]*60 for r in v0],'C0',lw=.8,label='无前馈')
ax[0].plot([r[0] for r in v1],[r[1]*60 for r in v1],'C1',lw=.8,alpha=.8,label='有前馈')
ax[0].axhline(10,color='k',ls='--',lw=1)
ax[0].set_ylabel('转速 / (r/min)'); ax[0].set_xlim(2,7); ax[0].grid(alpha=.3); ax[0].legend(loc='upper right')
ax[0].set_title('10 r/min 匀速段实测（速度模式）')
ax[1].plot([r[0] for r in v0],[r[2] for r in v0],'C0',lw=.8,label='无前馈')
ax[1].plot([r[0] for r in v1],[r[2] for r in v1],'C1',lw=.8,alpha=.8,label='有前馈')
ax[1].set_ylabel('i_q / A'); ax[1].set_xlabel('t / s'); ax[1].set_xlim(2,7); ax[1].grid(alpha=.3); ax[1].legend()
plt.tight_layout(); plt.savefig(F+"fig_exp3_ripple.png",dpi=150); plt.close()

# ---------- 图4 纹波-转速汇总 ----------
spd=[10,30,60]; noff=[412,151,89]; ff=[412,165,None]
fig, ax = plt.subplots(figsize=(7,4.2))
x=range(len(spd)); w=0.35
ax.bar([i-w/2 for i in x], noff, w, label='无前馈', color='C0')
ax.bar([i+w/2 for i in x], [v if v else 0 for v in ff], w, label='有前馈', color='C1')
ax.set_xticks(list(x)); ax.set_xticklabels([str(s) for s in spd])
ax.set_xlabel('转速 / (r/min)'); ax.set_ylabel('速度纹波 (max-min)/ω*  / %')
ax.set_title('实测速度纹波 vs 转速（速度模式）'); ax.grid(alpha=.3, axis='y'); ax.legend()
plt.tight_layout(); plt.savefig(F+"fig_exp4_ripple_sum.png",dpi=150); plt.close()
print("figs written")
