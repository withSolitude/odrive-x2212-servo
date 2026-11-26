function P = params_x2212()
%PARAMS_X2212  对象参数与控制器设计参数（MKS X2212 12N14P + ODrive v3.6 24V）
%   所有量均为 SI 单位；角度为机械弧度。
%   数据来源：厂家手册(R=133 mOhm, KV=980, 12N14P, 58.5 g)、ODrive v3.6 规格书、
%   以及待实验辨识的量(Ld=Lq 取典型值，ODrive 标定可测)。

%% ---------- 1. 电机本体 ----------
P.name   = 'MKS X2212 KV980 (12N14P)';
P.p      = 7;              % 极对数
P.Kv     = 980;            % rpm/V
P.Rs     = 0.133;          % 相电阻 (Ohm)  手册
P.Ld     = 45e-6;          % d 轴电感 (H)  典型值，待 ODrive 标定
P.Lq     = 45e-6;          % q 轴电感 (H)  表贴式，Ld=Lq
P.J      = 2.0e-5;         % 转子转动惯量 (kg m^2)
P.J_load = 0;              % 附加负载惯量，由算例设定
P.mass   = 0.0585;         % 质量 (kg)

% 磁链与转矩常数：Kv 按线电压峰值/母线电压定义
%   Kv[rpm/V] = 60/(2*pi) * 1/(sqrt(3)*p*lambda_m)
P.lambda_m = 60/(2*pi)/(sqrt(3)*P.p*P.Kv);   % Wb (幅值不变变换)
P.Kt       = 1.5*P.p*P.lambda_m;             % N m / A (iq 为幅值)
P.Ke_ll    = sqrt(3)*P.p*P.lambda_m;         % V s/rad (线电压峰值)

%% ---------- 2. 机械负载 ----------
P.T_cog1 = 0.012;   P.ph_cog1 = 0.35;   % 齿槽转矩基波(84 次/转)幅值与相位
P.T_cog2 = 0.0040;  P.ph_cog2 = 1.10;   % 2 倍齿槽频率
P.T_cog3 = 0.0015;  P.ph_cog3 = 2.40;   % 3 倍
P.N_cog  = 84;                          % 每转齿槽周期数 = LCM(12,14)
P.Tc     = 0.0045;                      % 库仑摩擦 (N m)
P.Bv     = 5.0e-6;                      % 粘滞摩擦 (N m s/rad)
P.w_s    = 0.6;                         % Stribeck 特征角速度 (rad/s)

%% ---------- 3. 逆变器 / 驱动器 ----------
P.Vdc    = 24;            % 母线电压 (V)
P.fpwm   = 24000;         % PWM 频率 (Hz)  ODrive v3.6
P.Ts     = 125e-6;        % 控制周期 8 kHz (与 ODrive 一致)
P.Ts_sim = 1.25e-5;       % 仿真步长 = Ts/10
P.Vmax   = P.Vdc/sqrt(3); % SVPWM 线性区相电压峰值
P.I_cont = 15;            % 连续电流 (A)  手册 15A/30s
P.I_pk   = 30;            % 短时峰值 (A)
P.I_lim  = P.I_pk;

%% ---------- 4. 控制器设计（按带宽整定） ----------
P.wc_i   = 2*pi*400;                    % 电流环带宽 400 Hz
P.Kp_i   = P.Ld*P.wc_i;                 % 0.113 V/A
P.Ki_i   = P.Rs*P.wc_i;                 % 334 V/(A s)

P.wc_w   = 2*pi*25;                     % 速度环带宽 25 Hz
P.Kp_w   = (P.J+P.J_load)*P.wc_w/P.Kt;
P.Ki_w   = P.Kp_w*P.wc_w/5;

P.wc_p   = 2*pi*6;                      % 位置环带宽 6 Hz
P.Kp_p   = P.wc_p;                      % 1/s

P.w_max  = 600;                         % 速度指令限幅 (rad/s)
end
