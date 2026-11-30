# ODrive v3.6 + MKS X2212 高精度位置伺服（课程报告配套工程）

> 一个可复现的“无人机电机 → 机器人关节伺服”实验包：数学建模 → Simulink 仿真 → 齿槽前馈优化 → ODrive 上机脚本 → 报告/PPT。

> **接手前先读 [`交接文档.md`](交接文档.md)**：里面有完整时间线、硬件现状、10 条踩坑记录。

## 1. 目录

| 路径 | 内容 |
|---|---|
| matlab/params_x2212.m | 全部电机/负载/控制器参数（唯一参数源） |
| matlab/build_model.m | 脚本化搭建 x2212_servo.slx（一键重建） |
| matlab/x2212_servo.slx | Simulink 模型（参数已固化，不依赖工作区） |
| matlab/sim_case.m | 单工况仿真封装（SimulationInput） |
| matlab/ident.m | 电流映射法辨识（对照用，会被证明失效） |
| matlab/ident2.m | 转矩平衡法辨识 |
| matlab/build_lut3.m | 理想标定表（评估前馈性能上限） |
| matlab/run_cases.m | 批量跑 6 类工况 + 转速-纹波扫描 |
| matlab/make_figs.m | 指标统计（data/stats.txt）与全部出图 |
| data/ | cases.mat、cog_id.mat、cog_lut.mat、stats.txt |
| fig/ | 报告用图 fig1~fig10 |
| report/ | 课程报告（docx，25 页）与生成脚本 |
| ppt/ | 汇报 PPT（14 页）与生成脚本 |
| experiments/ | ODrive 上机实验脚本（Python） |

## 2. 复现（约 3 分钟）

```matlab
cd matlab
build_model      % 生成 x2212_servo.slx
ident            % 两步辨识，写 data/cog_id.mat
build_lut3       % 理想标定表 → data/cog_lut.mat
run_cases        % 全部工况，约 60 s → data/cases.mat
make_figs        % 出图 + data/stats.txt
```

依赖：MATLAB R2024b + Simulink（无额外工具箱）。

## 3. 关键结论（详见报告）

* 电压极限转速 23 520 r/min ≫ ODrive 的 5 000 r/min 上限 → 弱磁无收益（5 000 r/min 时电压利用率仅 28 %）。
* 连续 15 A ↔ 0.127 N·m；大阶跃峰值 23.8 A 已达连续值 1.6 倍 → 转矩与热是真瓶颈，电压大量富余。
* 90° 阶跃：52.5 ms / 0.52 % / 稳态 0.058°（≈1.3 个编码器当量）。
* 齿槽刚度 1.18 N·m/rad 是伺服刚度 0.028 N·m/rad 的 40 倍 → 低速必然爬行；前馈后 5 r/min 纹波 1159 %→54 %。
* 闭环电流映射法在 84 Hz 齿槽频率下失效（相关系数 0.29）→ 必须锁转子逐点标定。

## 4. 上机实验（需要真实硬件）

接线：24 V 电源 → ODrive DC+/DC−；电机三相 → A/B/C；编码器 → ENC0；USB → PC。

```powershell
pip install odrive
python experiments/01_setup.py        # 写参数 + 全标定，读回 R/L 填回 params_x2212.m
python experiments/03_step.py         # 阶跃，输出 CSV → data/exp/
python experiments/07_cogging.py      # 锁转子逐点标定，生成 cog_lut_exp.npy
python experiments/08_ff_apply.py     # 用 input_torque 前馈复测（对照 03）
```

**注意**：本工程交付时未连接真实硬件，报告第 7 章给出的是实验方案、判据与预期值；
experiments/ 中的脚本需在台架上运行后，把实测 CSV 交给 analyze_exp.py 换算为与第 5 章同口径的指标。

## 5. 安全

首次上电：current_lim = 5、vel_limit = 100；确认转向与编码器极性一致后再放开到 15 A / 500 rad/s。
齿槽标定会堵转电机，务必限制 current_lim ≤ 5 A 并监控 fet_temp。
