
# -*- coding: utf-8 -*-
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn
import copy, os

FIG = r"D:/deepseek_work_place/pmsm_servo/fig/"
OUT = r"D:/deepseek_work_place/pmsm_servo/ppt/ODrive_X2212_汇报.pptx"
NAVY = RGBColor(0x14, 0x3A, 0x66)
ACC  = RGBColor(0xC0, 0x50, 0x2A)
GREY = RGBColor(0x44, 0x44, 0x44)
LIGHT= RGBColor(0xF2, 0xF5, 0xF9)

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
blank = prs.slide_layouts[6]

def ea(run, name='微软雅黑'):
    rPr = run._r.get_or_add_rPr()
    for tag in ('a:latin','a:ea'):
        e = rPr.find(qn(tag))
        if e is None:
            e = rPr.makeelement(qn(tag), {}); rPr.append(e)
        e.set('typeface', name)

def tb(slide, x, y, w, h, text, size=18, bold=False, color=GREY, align=PP_ALIGN.LEFT, name='微软雅黑'):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = Pt(4); tf.margin_top = Pt(2); tf.margin_bottom = Pt(2)
    lines = text.split('\n')
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.space_after = Pt(4)
        r = p.add_run(); r.text = ln
        r.font.size = Pt(size); r.font.bold = bold; r.font.color.rgb = color
        ea(r, name)
    return box

def header(slide, title, sub=None):
    bar = slide.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()
    tb(slide, 0.55, 0.32, 12.2, 0.7, title, size=28, bold=True, color=NAVY)
    if sub:
        tb(slide, 0.55, 1.02, 12.2, 0.4, sub, size=14, color=ACC)
    ln = slide.shapes.add_shape(1, Inches(0.55), Inches(1.45), Inches(12.2), Pt(1.2))
    ln.fill.solid(); ln.fill.fore_color.rgb = RGBColor(0xD0,0xD8,0xE2); ln.line.fill.background()

def bullets(slide, items, x=0.6, y=1.7, w=5.4, size=16, gap=0.0):
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(5.2))
    tf = box.text_frame; tf.word_wrap = True
    for i, it in enumerate(items):
        if isinstance(it, tuple): txt, lvl = it
        else: txt, lvl = it, 0
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.level = lvl
        p.space_after = Pt(8 if lvl == 0 else 3)
        r = p.add_run(); r.text = ('▍' if lvl == 0 else '· ') + txt
        r.font.size = Pt(size if lvl == 0 else size-2)
        r.font.bold = (lvl == 0); r.font.color.rgb = NAVY if lvl == 0 else GREY
        ea(r)
    return box

def pic(slide, fn, x, y, w=None, h=None):
    kw = {}
    if w: kw['width'] = Inches(w)
    if h: kw['height'] = Inches(h)
    slide.shapes.add_picture(FIG+fn, Inches(x), Inches(y), **kw)

def table(slide, rows, x, y, w, h, fs=12, col_w=None):
    t = slide.shapes.add_table(len(rows), len(rows[0]), Inches(x), Inches(y), Inches(w), Inches(h)).table
    if col_w:
        for j, ww in enumerate(col_w): t.columns[j].width = Inches(ww)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            c = t.cell(i, j); c.text = ''
            c.margin_left = Pt(4); c.margin_right = Pt(4); c.margin_top = Pt(1); c.margin_bottom = Pt(1)
            p = c.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
            r = p.add_run(); r.text = str(val)
            r.font.size = Pt(fs); r.font.bold = (i == 0)
            r.font.color.rgb = RGBColor(0xFF,0xFF,0xFF) if i == 0 else GREY
            ea(r)
            c.fill.solid()
            c.fill.fore_color.rgb = NAVY if i == 0 else (LIGHT if i % 2 == 0 else RGBColor(0xFF,0xFF,0xFF))
    return t

# ---------- 1 封面 ----------
s = prs.slides.add_slide(blank)
bg = s.shapes.add_shape(1, 0, 0, prs.slide_width, Inches(3.6))
bg.fill.solid(); bg.fill.fore_color.rgb = NAVY; bg.line.fill.background()
tb(s, 0.8, 1.0, 11.6, 0.6, '机器人用电机与控制 · 课程报告', size=18, color=RGBColor(0xC8,0xD6,0xE8))
tb(s, 0.8, 1.55, 11.6, 1.0, '基于 ODrive + MKS X2212 的高精度位置伺服', size=38, bold=True, color=RGBColor(0xFF,0xFF,0xFF))
tb(s, 0.8, 2.55, 11.6, 0.5, '建模 · Simulink 仿真 · 齿槽前馈补偿 · 实验验证方案', size=18, color=RGBColor(0xE0,0xC8,0xB8))
tb(s, 0.8, 4.4, 6.0, 1.6, '汇报人：________\n学  号：________\n指导教师：________', size=16, color=GREY)
tb(s, 7.6, 4.4, 5.0, 2.0, 'ODrive v3.6 (24 V)\nMKS X2212  12N14P  KV980\nMATLAB/Simulink R2024b', size=14, color=GREY, align=PP_ALIGN.RIGHT)

# ---------- 2 一句话讲清 ----------
s = prs.slides.add_slide(blank); header(s, '这套硬件在做什么？', '把"无人机动力套件"改造成"机器人关节伺服"')
bullets(s, ['ODrive：开源 FOC 驱动器，8 kHz 电流环 + 位置/速度/电流三环 + 编码器闭环',
            'X2212：2212 外转子，12 槽 14 极，KV980，R=0.133 Ω，58.5 g，连续 15 A',
            ('本质：把"电压 → 转速"的电机，变成"指令 → 角度"的执行器', 1),
            ('难点不在算法，而在"匹配"：转矩小、齿槽大、驱动器限速', 1)], 0.6, 1.7, 6.3, 16)
box = s.shapes.add_shape(1, Inches(7.2), Inches(1.75), Inches(5.5), Inches(4.6))
box.fill.solid(); box.fill.fore_color.rgb = LIGHT; box.line.color.rgb = RGBColor(0xD0,0xD8,0xE2)
tb(s, 7.5, 1.95, 5.0, 0.4, '三个必须回答的问题', size=15, bold=True, color=ACC)
tb(s, 7.5, 2.45, 4.9, 3.6,
   '① 电压够不够？\n     → 23 520 r/min 才到电压极限\n\n② 电流够不够？\n     → 15 A 只有 0.127 N·m\n\n③ 精度够不够？\n     → 编码器 1 当量 = 0.044°', size=14, color=GREY)

# ---------- 3 四方向对比 ----------
s = prs.slides.add_slide(blank); header(s, '四个方向怎么选：先算，再选', '不是"哪个更高级"，而是"这套硬件允不允许"')
rows = [['方向','前提条件','本平台实际','结论'],
        ['弱磁（高速）','反电势接近电压极限','23 520 r/min 才到极限；驱动器只到 5 000','无收益'],
        ['无位置传感器','驱动器支持或外挂观测器','ODrive 无此模式，且给不出位置曲线','不可行'],
        ['极低速高精度','齿槽/摩擦可被抑制','齿槽刚度是伺服刚度 40 倍','作为考核项'],
        ['高精度位置伺服','编码器 + 三环 + 前馈','原生支持，与分拣臂吻合','选定']]
table(s, rows, 0.6, 1.75, 12.1, 3.2, fs=13, col_w=[2.4,3.3,5.0,1.4])
tb(s, 0.6, 5.25, 12.1, 1.2,
   '关键数字：24 V 母线 → 电压极限 23 520 r/min；ODrive 35 000 eRPM / 7 对极 → 5 000 r/min。\n'
   '5 000 r/min 时电压利用率仅 28 %：弱磁注入 i_d<0 只会增加铜耗，属于负收益。', size=14, color=ACC)

# ---------- 4 结论 ----------
s = prs.slides.add_slide(blank); header(s, '结论先行：选"高精度位置伺服"', '三条理由，一条边界')
bullets(s, ['与项目需求一致：视觉分拣臂关节要的是"指哪打哪"，不是"跑得更快"',
            '与硬件能力一致：ODrive 的原生位置模式 + 编码器，链路最短、风险最低',
            '与课程要求一致：能同时给出电压、电流、转矩、转速、位置五条曲线',
            '边界要讲清楚：转矩与热是约束，转速被驱动器卡死，电压大量富余'], 0.6, 1.7, 7.0, 17)
for i, (k, v) in enumerate([('5 000','r/min 转速上限'), ('0.127','N·m 连续转矩'), ('0.044','° 编码器当量'), ('28','% 电压利用率')]):
    x = 7.9 + (i % 2) * 2.55; y = 1.9 + (i // 2) * 2.2
    b = s.shapes.add_shape(1, Inches(x), Inches(y), Inches(2.3), Inches(1.7))
    b.fill.solid(); b.fill.fore_color.rgb = LIGHT; b.line.color.rgb = RGBColor(0xD0,0xD8,0xE2)
    tb(s, x, y+0.25, 2.3, 0.8, k, size=30, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    tb(s, x, y+1.05, 2.3, 0.5, v, size=11, color=GREY, align=PP_ALIGN.CENTER)

# ---------- 5 建模 ----------
s = prs.slides.add_slide(blank); header(s, '数学建模：电气 + 机械 + 逆变器', '全部参数可追溯到铭牌或实验')
tb(s, 0.6, 1.65, 6.4, 3.2,
   'u_d = R_s·i_d + L_d·di_d/dt − ω_e·L_q·i_q\n'
   'u_q = R_s·i_q + L_q·di_q/dt + ω_e(λ_m + L_d·i_d)\n'
   'T_e = 1.5·p·λ_m·i_q = K_t·i_q\n'
   'J·dω/dt = T_e − T_L − T_cog(θ) − T_f(ω)\n'
   'T_cog = Σ A_k·sin(k·84·θ + φ_k)\n'
   'T_f = T_c·tanh(ω/ω_s) + B·ω', size=15, color=NAVY)
tb(s, 0.6, 4.9, 6.4, 1.6,
   'λ_m = 8.037×10⁻⁴ Wb   K_t = 8.44×10⁻³ N·m/A\n'
   'J = 2.0×10⁻⁵ kg·m²   V_max = V_dc/√3 = 13.86 V', size=13, color=GREY)
rows = [['环节','带宽','判据'],
        ['电流环','400 Hz','L·ω_c, R·ω_c'],
        ['速度环','25 Hz','J·ω_v/K_t'],
        ['位置环','6 Hz','ω_p（纯 P）']]
table(s, rows, 7.5, 1.75, 5.2, 2.2, fs=13, col_w=[1.6,1.6,2.0])
tb(s, 7.5, 4.25, 5.2, 1.8,
   '带宽比 67 : 4 : 1，满足"内环快 3~5 倍"\n\n'
   '齿槽：84 次/转（LCM(12,14)），周期 4.29°\n'
   '刚度 k_cog = 84×0.014 ≈ 1.18 N·m/rad', size=13, color=GREY)

# ---------- 6 Simulink ----------
s = prs.slides.add_slide(blank); header(s, 'Simulink 模型：8 kHz 控制 / 12.5 μs 步长', 'build_model.m 一键重建，参数全部固化')
pic(s, 'fig1_model.png', 0.55, 1.6, w=8.4)
tb(s, 9.2, 1.75, 3.6, 4.8,
   '顶层 4 个子系统：\n'
   '· Ctrl：三环 + 解耦 + 前馈\n'
   '· Inv：限幅 + 反 Park\n'
   '· PMSM：dq 方程 + 机械\n'
   '· Enc：8192 CPR + 类型-2 观测器\n\n'
   '· ode4 定步长，T_s/10\n'
   '· 13 路信号统一记录', size=12, color=GREY)

# ---------- 7 阶跃 ----------
s = prs.slides.add_slide(blank); header(s, '位置阶跃：52.5 ms 上升，0.52 % 超调', '稳态误差 0.058° ≈ 1.3 个编码器当量')
pic(s, 'fig2_step.png', 0.5, 1.6, w=8.6)
table(s, [['指标','三环','+前馈'],
          ['上升时间','52.5 ms','53.2 ms'],
          ['超调','0.52 %','0.18 %'],
          ['调节时间','192 ms','172 ms'],
          ['稳态误差','0.058°','0.044°'],
          ['峰值电流','22.95 A','23.81 A']],
      9.3, 1.75, 3.5, 3.0, fs=12, col_w=[1.5,1.0,1.0])

# ---------- 8 正弦 + 低速 ----------
s = prs.slides.add_slide(blank); header(s, '跟踪与低速：纹波降一个数量级', '正弦 RMS 1.37°→0.51°；10 r/min 纹波 586 %→82 %')
pic(s, 'fig3_sine.png', 0.45, 1.55, w=6.2)
pic(s, 'fig4_lowspeed.png', 6.75, 1.55, w=6.2)

# ---------- 9 纹波-转速 ----------
s = prs.slides.add_slide(blank); header(s, '低速是这套组合的"物理边界"', '齿槽刚度 1.18 N·m/rad ≫ 伺服刚度 0.028 N·m/rad')
pic(s, 'fig10b_ripple.png', 0.55, 1.6, w=7.5)
tb(s, 8.4, 1.75, 4.4, 4.8,
   '为什么低速"一跳一跳"？\n\n'
   '齿槽势阱刚度 1.18 N·m/rad，\n'
   '伺服闭环刚度仅 0.028 N·m/rad，\n'
   '相差 40 倍 → 电磁转矩"掰不动"转子\n\n'
   '前馈把势阱"填平"，等效刚度下降\n一个数量级，纹波随之下降\n\n'
   '→ 5 r/min：1159 % → 54 %', size=13, color=GREY)

# ---------- 10 额定/极限 ----------
s = prs.slides.add_slide(blank); header(s, '额定点与极限点', '3 000 r/min / 0.06 N·m；5 000 r/min 上限')
pic(s, 'fig6_rated.png', 0.45, 1.55, w=6.3)
pic(s, 'fig7_limit.png', 6.85, 1.75, w=6.1)
tb(s, 0.45, 6.35, 12.4, 0.9,
   '额定：i_q=7.83 A，|u|=2.91 V（21 %），P_in=33 W，P_m=20.8 W，η=62.9 %　|　'
   '极限：5 054 r/min（触顶），i_q 峰值 7.4 A，电压利用率 0.278', size=12, color=ACC)

# ---------- 11 余量表 ----------
s = prs.slides.add_slide(blank); header(s, '设计余量核算：谁才是真正的瓶颈', '结论：转矩与热是约束，电压大量富余')
rows = [['约束','器件能力','本工况需求','利用率','判断'],
        ['连续电流','15 A','7.83 A','52 %','满足'],
        ['峰值电流','30 A','23.81 A','79 %','满足，需核算热'],
        ['母线电压','13.86 V','3.85 V','28 %','余量大'],
        ['转速','5 000 r/min','5 054 r/min','101 %','触顶'],
        ['连续转矩','0.127 N·m','0.06 N·m','47 %','满足'],
        ['连续功率','300 W','33 W','11 %','受转速上限制约']]
table(s, rows, 0.9, 1.8, 11.5, 3.6, fs=14, col_w=[2.4,2.6,2.8,2.2,2.2])
tb(s, 0.9, 5.75, 11.5, 1.0,
   '大阶跃峰值 23.8 A 已达连续值 1.6 倍 → 工程上须按占空比核算热，或把加速度限制在 2 000 rad/s² 以内', size=14, color=ACC)

# ---------- 12 优化 ----------
s = prs.slides.add_slide(blank); header(s, '优化：齿槽/摩擦前馈，先解决"表从哪来"', '方法比参数更重要')
pic(s, 'fig8_cogid.png', 0.45, 1.55, w=7.0)
tb(s, 7.75, 1.65, 5.1, 5.2,
   '方法一 闭环电流映射（60 r/min）\n'
   '　相关系数 0.29，增益 0.05 → 失效\n'
   '　原因：84 Hz 齿槽 ≫ 6 Hz 位置环带宽\n\n'
   '方法二 转矩平衡 T_e − J·dω/dt − T_f\n'
   '　相关系数 0.87，增益仅 0.004\n'
   '　原因：大数相减，加速度误差吞掉信号\n\n'
   '→ 工程正解：锁转子逐点静态标定\n'
   '　（ODrive anticogging 亦采用此法）', size=13, color=GREY)

# ---------- 13 实验 ----------
s = prs.slides.add_slide(blank); header(s, 'ODrive 实验验证：流程与判据', '7 项实验，脚本已就绪')
rows = [['#','实验','指令','采集','判据'],
        ['1','位置阶跃','90°','USB 200 Hz','tr / 超调'],
        ['2','正弦跟踪','1 Hz ±30°','USB 200 Hz','RMS'],
        ['3','低速匀速','5~60 r/min','USB 200 Hz','纹波'],
        ['4','负载突加','0.05 N·m','USB 200 Hz','跌落'],
        ['5','额定点','3 000 r/min','USB 100 Hz','效率'],
        ['6','极限点','5 000 r/min','CAN 1 kHz','峰值电流'],
        ['7','齿槽标定','锁转子 672 点','USB','临界电流表']]
table(s, rows, 0.7, 1.75, 7.6, 4.0, fs=12, col_w=[0.6,1.8,2.0,1.8,1.6])
tb(s, 8.6, 1.75, 4.2, 4.6,
   '标定顺序\n'
   '1. 极对数 7 / K_t 0.00844\n'
   '2. 编码器 CPR 8192\n'
   '3. 三环增益 37.7 / 0.372 / 11.7\n'
   '4. 全标定 → 读 R、L 回填模型\n'
   '5. 齿槽表（锁转子）\n\n'
   '判据：与仿真偏差 ≤ 15 %', size=12, color=GREY)

# ---------- 实测 1 ----------
s = prs.slides.add_slide(blank); header(s, '实测：90° 阶跃 26 ms，超调 0.2 %', '24 V / 6 A，增益 pos 65 / vel 0.032 / 增益调度 0.01')
pic(s, 'fig_exp1_step.png', 0.45, 1.6, w=8.2)
table(s, [['指标','实测','仿真'],
          ['上升时间','26 ms','52 ms'],
          ['超调','0.2 %','0.52 %'],
          ['峰值电流','5.1 A','23.8 A'],
          ['稳态误差','0.1°','0.058°']],
      8.9, 1.8, 3.9, 2.9, fs=12, col_w=[1.5,1.2,1.2])
tb(s, 8.9, 4.9, 3.9, 1.9,
   '整定路径：\n12 V 117 ms → 24 V 63 ms\n→ 增益调度 26 ms（提速 78 %）', size=12, color=ACC)

# ---------- 优化对比 ----------
s = prs.slides.add_slide(blank); header(s, '优化：从 117 ms 到 26 ms', '阶跃提速 78 %，正弦跟踪误差降 71 %')
pic(s, 'fig_exp6_final.png', 0.4, 1.6, w=8.3)
table(s, [['阶段','90° 上升','超调','正弦 RMS'],
          ['12 V / 20-0.010','117 ms','0.1 %','2.49°'],
          ['24 V / 35-0.018','63 ms','0.1 %','—'],
          ['24 V / 65-0.032+GS','26 ms','0.2 %','0.94°']],
      8.8, 1.8, 4.1, 2.4, fs=11, col_w=[1.9,1.0,0.8,0.9])
tb(s, 8.8, 4.4, 4.1, 2.2,
   '再加大增益到 75：\n超调升到 3.8 %、调节时间不稳\n\n→ 已到边界：峰值 5.3 A / 限流 6 A', size=11, color=GREY)

# ---------- 实测 2 ----------
s = prs.slides.add_slide(blank); header(s, '实测：纹波随转速下降，前馈无效', '10 / 30 / 60 r/min：412 % / 151 % / 89 %')
pic(s, 'fig_exp4_ripple_sum.png', 0.45, 1.7, w=6.4)
table(s, [['指标','目标','实测','判定'],
          ['位置分辨率','≤0.05°','0.022°','✅'],
          ['阶跃超调','≤5 %','0.1 %','✅'],
          ['阶跃上升','≤80 ms','117 ms','⚠️'],
          ['正弦 RMS','≤1.5°','2.49°','⚠️'],
          ['纹波@60','≤10 %','89 %','❌']],
      7.2, 1.8, 5.6, 3.0, fs=11, col_w=[1.6,1.3,1.4,1.0])
tb(s, 7.2, 5.0, 5.6, 1.8,
   '前馈补偿实测无改善：辨识表仅 0.574 A\n（真实约 2 A），印证了仿真"闭环电流\n映射法失效"的结论。', size=11, color=ACC)

# ---------- 14 结论 ----------
s = prs.slides.add_slide(blank); header(s, '结论与下一步')
bullets(s, ['方向：弱磁与无感被定量排除，锁定高精度位置伺服',
            '模型：五条曲线齐全，阶跃 52.5 ms / 0.52 %，跟踪 1.37°',
            '边界：转矩与热是短板，转速触顶，电压富余 72 %',
            '优化：前馈使低速纹波降 10~20 倍（理想标定表下）',
            '下一步：换 14 位绝对编码器 → 加 5:1 减速 → 上扰动观测器'], 0.6, 1.7, 7.4, 17)
box = s.shapes.add_shape(1, Inches(8.3), Inches(1.8), Inches(4.4), Inches(4.2))
box.fill.solid(); box.fill.fore_color.rgb = NAVY; box.line.fill.background()
tb(s, 8.5, 2.0, 4.0, 3.8, '一句话总结\n\n这套百元级硬件\n可以做出\n0.05° 定位精度、\n50 ms 级响应的关节伺服，\n但必须先解决\n齿槽标定与热设计。', size=15, color=RGBColor(0xFF,0xFF,0xFF))

prs.save(OUT)
print("saved", os.path.getsize(OUT), len(prs.slides.__iter__.__self__._sldIdLst))
