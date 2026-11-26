function build_model()
%BUILD_MODEL  搭建 "MKS X2212 + ODrive v3.6" 位置伺服系统 Simulink 模型
%   运行后生成 x2212_servo.slx。参数在构建时由 params_x2212.m 固化，
%   仿真仅依赖工作区变量 simin = [t, theta_ref, omega_ref, T_load]。
mdl = 'x2212_servo';
if bdIsLoaded(mdl), close_system(mdl,0); end
if exist([mdl '.slx'],'file'), delete([mdl '.slx']); end
new_system(mdl); load_system('simulink');
P = params_x2212(); f = @(x) sprintf('%.10g',x);
Ts = P.Ts; Vmax = P.Vmax;

%% ===================== 顶层 =====================
add_block('simulink/Sources/From Workspace',[mdl '/ref'], ...
    'Position',[30 95 130 125],'VariableName','simin','SampleTime','0', ...
    'Interpolate','on','OutputAfterFinalValue','Holding final value');
add_block('simulink/Signal Routing/Demux',[mdl '/demux'],'Position',[160 95 165 145],'Outputs','3');
sub = @(nm,pos) add_block('simulink/Ports & Subsystems/Subsystem',[mdl '/' nm],'Position',pos);
sub('Ctrl',[230 60 350 200]); sub('Inv',[395 70 465 170]);
sub('PMSM',[505 55 640 215]);  sub('Enc',[395 320 465 370]);
add_block('simulink/Signal Routing/Mux',[mdl '/Mux'],'Position',[700 80 705 300],'Inputs','13');
add_block('simulink/Sinks/To Workspace',[mdl '/Log'],'Position',[740 180 800 210], ...
    'VariableName','y','SaveFormat','Structure With Time','MaxDataPoints','inf');
add_block('simulink/Signal Routing/Mux',[mdl '/MuxS'],'Position',[700 360 705 440],'Inputs','6');
add_block('simulink/Sinks/Scope',[mdl '/Scope'],'Position',[740 380 780 420]);

%% ===================== Ctrl =====================
S=[mdl '/Ctrl'];
delete_line(S,'In1/1','Out1/1'); delete_block([S '/In1']); delete_block([S '/Out1']);
for k=1:6
    add_block('built-in/Inport',sprintf('%s/In%d',S,k),'Position',[20 40+70*(k-1) 50 60+70*(k-1)],'Port',num2str(k));
end
for k=1:3
    add_block('built-in/Outport',sprintf('%s/Out%d',S,k),'Position',[600 90+70*(k-1) 630 110+70*(k-1)],'Port',num2str(k));
end
add_block('simulink/Math Operations/Sum',[S '/e_th'],'Position',[90 30 110 70],'Inputs','+-');
add_block('simulink/Math Operations/Gain',[S '/Kp_p'],'Position',[140 30 180 70],'Gain',f(P.Kp_p));
add_block('simulink/Math Operations/Sum',[S '/w_sum'],'Position',[210 70 230 110],'Inputs','++');
add_block('simulink/Discontinuities/Saturation',[S '/sat_w'],'Position',[255 75 285 105], ...
    'UpperLimit',f(P.w_max),'LowerLimit',f(-P.w_max));
add_block('simulink/Math Operations/Sum',[S '/e_w'],'Position',[315 80 335 120],'Inputs','+-');
add_block('simulink/Continuous/PID Controller',[S '/PID_w'],'Position',[360 80 400 120]);
add_block('simulink/Math Operations/Sum',[S '/e_q'],'Position',[430 170 450 210],'Inputs','+-');
add_block('simulink/Continuous/PID Controller',[S '/PID_q'],'Position',[480 170 520 210]);
add_block('simulink/Sources/Constant',[S '/zero_d'],'Position',[55 300 85 320],'Value','0');
add_block('simulink/Math Operations/Sum',[S '/e_d'],'Position',[120 290 140 330],'Inputs','+-');
add_block('simulink/Continuous/PID Controller',[S '/PID_d'],'Position',[175 290 215 330]);
add_block('simulink/Math Operations/Gain',[S '/we'],'Position',[60 400 100 430],'Gain',f(P.p));
add_block('simulink/Math Operations/Product',[S '/dec_d1'],'Position',[140 380 170 410]);
add_block('simulink/Math Operations/Gain',[S '/dec_d2'],'Position',[195 380 235 410],'Gain',f(P.Lq));
add_block('simulink/Math Operations/Sum',[S '/dec_d3'],'Position',[280 320 300 360],'Inputs','+-');
add_block('simulink/Math Operations/Gain',[S '/Ld_g'],'Position',[110 470 150 500],'Gain',f(P.Ld));
add_block('simulink/Sources/Constant',[S '/lam'],'Position',[95 525 130 545],'Value',f(P.lambda_m));
add_block('simulink/Math Operations/Sum',[S '/lam_sum'],'Position',[190 470 210 510],'Inputs','++');
add_block('simulink/Math Operations/Product',[S '/dec_q1'],'Position',[245 455 275 485]);
add_block('simulink/Math Operations/Sum',[S '/dec_q2'],'Position',[340 210 360 250],'Inputs','++');
set_pid([S '/PID_w'],f(P.Kp_w),f(P.Ki_w),f(P.I_lim),f(Ts));
set_pid([S '/PID_q'],f(P.Kp_i),f(P.Ki_i),f(P.Vmax*0.95),f(Ts));
set_pid([S '/PID_d'],f(P.Kp_i),f(P.Ki_i),f(P.Vmax*0.95),f(Ts));
add_line(S,'In1/1','e_th/1','autorouting','on');
add_line(S,'In3/1','e_th/2','autorouting','on');
add_line(S,'e_th/1','Kp_p/1','autorouting','on');
add_line(S,'Kp_p/1','w_sum/1','autorouting','on');
add_line(S,'In2/1','w_sum/2','autorouting','on');
add_line(S,'w_sum/1','sat_w/1','autorouting','on');
add_line(S,'sat_w/1','e_w/1','autorouting','on');
add_line(S,'In4/1','e_w/2','autorouting','on');
add_line(S,'e_w/1','PID_w/1','autorouting','on');
add_line(S,'PID_w/1','e_q/1','autorouting','on');
add_line(S,'In6/1','e_q/2','autorouting','on');
add_line(S,'e_q/1','PID_q/1','autorouting','on');
add_line(S,'zero_d/1','e_d/1','autorouting','on');
add_line(S,'In5/1','e_d/2','autorouting','on');
add_line(S,'e_d/1','PID_d/1','autorouting','on');
add_line(S,'In4/1','we/1','autorouting','on');
add_line(S,'we/1','dec_d1/1','autorouting','on');
add_line(S,'In6/1','dec_d1/2','autorouting','on');
add_line(S,'dec_d1/1','dec_d2/1','autorouting','on');
add_line(S,'PID_d/1','dec_d3/1','autorouting','on');
add_line(S,'dec_d2/1','dec_d3/2','autorouting','on');
add_line(S,'dec_d3/1','Out1/1','autorouting','on');
add_line(S,'In5/1','Ld_g/1','autorouting','on');
add_line(S,'Ld_g/1','lam_sum/1','autorouting','on');
add_line(S,'lam/1','lam_sum/2','autorouting','on');
add_line(S,'lam_sum/1','dec_q1/1','autorouting','on');
add_line(S,'we/1','dec_q1/2','autorouting','on');
add_line(S,'PID_q/1','dec_q2/1','autorouting','on');
add_line(S,'dec_q1/1','dec_q2/2','autorouting','on');
add_line(S,'dec_q2/1','Out2/1','autorouting','on');
add_line(S,'PID_w/1','Out3/1','autorouting','on');


%% ---- 齿槽/摩擦前馈补偿通道（cog_x,cog_y 由辨识脚本写入）----
S=[mdl '/Ctrl'];
add_block('simulink/User-Defined Functions/Fcn',[S '/th_wrap'],'Position',[90 600 130 630],'Expr','u-2*pi*floor(u/(2*pi))');
add_block('simulink/Lookup Tables/1-D Lookup Table',[S '/cogLUT'],'Position',[160 590 235 640], ...
    'NumberOfTableDimensions','1','BreakpointsForDimension1','cog_x','Table','cog_y', ...
    'InterpMethod','Linear','ExtrapMethod','Clip');
add_block('simulink/Math Operations/Gain',[S '/Kff'],'Position',[270 595 310 625],'Gain','1');
add_block('simulink/Math Operations/Sum',[S '/iq_sum'],'Position',[455 235 475 275],'Inputs','+++');
add_block('simulink/User-Defined Functions/Fcn',[S '/fricf'],'Position',[150 690 190 720],'Expr','tanh(u/0.6)');
add_block('simulink/Sources/Constant',[S '/Tff'],'Position',[150 740 195 760],'Value','Tff');
add_block('simulink/Math Operations/Product',[S '/fricp'],'Position',[260 700 290 730]);
delete_line(S,'PID_w/1','e_q/1');
delete_line(S,'PID_w/1','Out3/1');
add_line(S,'In3/1','th_wrap/1','autorouting','on');
add_line(S,'th_wrap/1','cogLUT/1','autorouting','on');
add_line(S,'cogLUT/1','Kff/1','autorouting','on');
add_line(S,'PID_w/1','iq_sum/1','autorouting','on');
add_line(S,'Kff/1','iq_sum/2','autorouting','on');
add_line(S,'In2/1','fricf/1','autorouting','on');
add_line(S,'fricf/1','fricp/1','autorouting','on');
add_line(S,'Tff/1','fricp/2','autorouting','on');
add_line(S,'fricp/1','iq_sum/3','autorouting','on');
add_line(S,'iq_sum/1','e_q/1','autorouting','on');
add_line(S,'iq_sum/1','Out3/1','autorouting','on');

%% ===================== Inv（SVPWM 线性区限幅 + 反 Park） =====================
S=[mdl '/Inv'];
delete_line(S,'In1/1','Out1/1'); delete_block([S '/In1']); delete_block([S '/Out1']);
for k=1:3
    add_block('built-in/Inport',sprintf('%s/In%d',S,k),'Position',[20 40+60*(k-1) 50 60+60*(k-1)],'Port',num2str(k));
end
for k=1:3
    add_block('built-in/Outport',sprintf('%s/Out%d',S,k),'Position',[640 40+60*(k-1) 670 60+60*(k-1)],'Port',num2str(k));
end
add_block('simulink/Math Operations/Product',[S '/vd2'],'Position',[120 20 150 50]);
add_block('simulink/Math Operations/Product',[S '/vq2'],'Position',[120 70 150 100]);
add_block('simulink/Math Operations/Sum',[S '/vsq'],'Position',[180 30 200 90],'Inputs','++');
add_block('simulink/Math Operations/Math Function',[S '/sqrt'],'Position',[230 45 260 75],'Operator','sqrt');
add_block('simulink/Math Operations/Gain',[S '/Vn'],'Position',[285 45 320 75],'Gain',f(1/Vmax));
add_block('simulink/Discontinuities/Saturation',[S '/sat_lo'],'Position',[340 45 370 75], ...
    'UpperLimit','inf','LowerLimit','1e-6');
add_block('simulink/Math Operations/Divide',[S '/div'],'Position',[395 30 425 90],'Inputs','*/');
add_block('simulink/Sources/Constant',[S '/one'],'Position',[350 5 380 25],'Value','1');
add_block('simulink/Discontinuities/Saturation',[S '/sat_hi'],'Position',[450 50 480 80], ...
    'UpperLimit','1','LowerLimit','0');
add_block('simulink/Math Operations/Product',[S '/s_d'],'Position',[120 140 150 170]);
add_block('simulink/Math Operations/Product',[S '/s_q'],'Position',[120 190 150 220]);
add_block('simulink/User-Defined Functions/Fcn',[S '/sin'],'Position',[200 150 240 180],'Expr','sin(u)');
add_block('simulink/User-Defined Functions/Fcn',[S '/cos'],'Position',[200 200 240 230],'Expr','cos(u)');
add_block('simulink/Math Operations/Product',[S '/a1'],'Position',[330 130 360 160]);
add_block('simulink/Math Operations/Product',[S '/a2'],'Position',[330 175 360 205]);
add_block('simulink/Math Operations/Sum',[S '/va'],'Position',[410 140 430 180],'Inputs','+-');
add_block('simulink/Math Operations/Product',[S '/b1'],'Position',[330 230 360 260]);
add_block('simulink/Math Operations/Product',[S '/b2'],'Position',[330 280 360 310]);
add_block('simulink/Math Operations/Sum',[S '/vb'],'Position',[410 240 430 280],'Inputs','++');
add_block('simulink/Math Operations/Gain',[S '/m'],'Position',[520 55 560 85],'Gain','1');
add_line(S,'In1/1','vd2/1','autorouting','on'); add_line(S,'In1/1','vd2/2','autorouting','on');
add_line(S,'In2/1','vq2/1','autorouting','on'); add_line(S,'In2/1','vq2/2','autorouting','on');
add_line(S,'vd2/1','vsq/1','autorouting','on'); add_line(S,'vq2/1','vsq/2','autorouting','on');
add_line(S,'vsq/1','sqrt/1','autorouting','on');
add_line(S,'sqrt/1','Vn/1','autorouting','on');
add_line(S,'Vn/1','sat_lo/1','autorouting','on');
add_line(S,'one/1','div/1','autorouting','on');
add_line(S,'sat_lo/1','div/2','autorouting','on');
add_line(S,'div/1','sat_hi/1','autorouting','on');
add_line(S,'sat_hi/1','s_d/2','autorouting','on');
add_line(S,'In1/1','s_d/1','autorouting','on');
add_line(S,'sat_hi/1','s_q/2','autorouting','on');
add_line(S,'In2/1','s_q/1','autorouting','on');
add_line(S,'In3/1','sin/1','autorouting','on');
add_line(S,'In3/1','cos/1','autorouting','on');
add_line(S,'s_d/1','a1/1','autorouting','on'); add_line(S,'cos/1','a1/2','autorouting','on');
add_line(S,'s_q/1','a2/1','autorouting','on'); add_line(S,'sin/1','a2/2','autorouting','on');
add_line(S,'a1/1','va/1','autorouting','on');  add_line(S,'a2/1','va/2','autorouting','on');
add_line(S,'s_d/1','b1/1','autorouting','on'); add_line(S,'sin/1','b1/2','autorouting','on');
add_line(S,'s_q/1','b2/1','autorouting','on'); add_line(S,'cos/1','b2/2','autorouting','on');
add_line(S,'b1/1','vb/1','autorouting','on');  add_line(S,'b2/1','vb/2','autorouting','on');
add_line(S,'va/1','Out1/1','autorouting','on');
add_line(S,'vb/1','Out2/1','autorouting','on');
add_line(S,'sat_lo/1','m/1','autorouting','on');
add_line(S,'m/1','Out3/1','autorouting','on');

%% ===================== PMSM（dq 电压方程 + 机械方程） =====================
S=[mdl '/PMSM'];
delete_line(S,'In1/1','Out1/1'); delete_block([S '/In1']); delete_block([S '/Out1']);
for k=1:3
    add_block('built-in/Inport',sprintf('%s/In%d',S,k),'Position',[20 40+90*(k-1) 50 60+90*(k-1)],'Port',num2str(k));
end
for k=1:5
    add_block('built-in/Outport',sprintf('%s/Out%d',S,k),'Position',[860 30+70*(k-1) 890 50+70*(k-1)],'Port',num2str(k));
end
add_block('simulink/User-Defined Functions/Fcn',[S '/sin_th'],'Position',[120 180 160 210],'Expr','sin(u)');
add_block('simulink/User-Defined Functions/Fcn',[S '/cos_th'],'Position',[120 230 160 260],'Expr','cos(u)');
add_block('simulink/Math Operations/Product',[S '/p1'],'Position',[200 40 230 70]);
add_block('simulink/Math Operations/Product',[S '/p2'],'Position',[200 90 230 120]);
add_block('simulink/Math Operations/Sum',[S '/vd_s'],'Position',[265 50 285 90],'Inputs','+-');
add_block('simulink/Math Operations/Product',[S '/p3'],'Position',[200 150 230 180]);
add_block('simulink/Math Operations/Product',[S '/p4'],'Position',[200 200 230 230]);
add_block('simulink/Math Operations/Sum',[S '/vq_s'],'Position',[265 160 285 200],'Inputs','++');
add_block('simulink/Math Operations/Gain',[S '/we_g'],'Position',[120 300 160 330],'Gain',f(P.p));
add_block('simulink/Math Operations/Product',[S '/ed_p'],'Position',[200 300 230 330]);
add_block('simulink/Math Operations/Gain',[S '/ed_g'],'Position',[255 300 295 330],'Gain',f(P.Lq));
add_block('simulink/Math Operations/Gain',[S '/Rid'],'Position',[255 370 295 400],'Gain',f(P.Rs));
add_block('simulink/Math Operations/Sum',[S '/sum_d'],'Position',[345 50 365 110],'Inputs','++-');
add_block('simulink/Math Operations/Gain',[S '/invLd'],'Position',[400 60 440 90],'Gain',f(1/P.Ld));
add_block('simulink/Continuous/Integrator',[S '/int_id'],'Position',[475 60 505 90]);
add_block('simulink/Math Operations/Gain',[S '/Ld_g'],'Position',[200 420 240 450],'Gain',f(P.Ld));
add_block('simulink/Sources/Constant',[S '/lam'],'Position',[235 470 275 490],'Value',f(P.lambda_m));
add_block('simulink/Math Operations/Sum',[S '/lam_sum'],'Position',[300 430 320 470],'Inputs','++');
add_block('simulink/Math Operations/Product',[S '/eq_p'],'Position',[355 420 385 450]);
add_block('simulink/Math Operations/Gain',[S '/Riq'],'Position',[255 320 295 350],'Gain',f(P.Rs));
add_block('simulink/Math Operations/Sum',[S '/sum_q'],'Position',[420 140 440 200],'Inputs','+--');
add_block('simulink/Math Operations/Gain',[S '/invLq'],'Position',[475 150 515 180],'Gain',f(1/P.Lq));
add_block('simulink/Continuous/Integrator',[S '/int_iq'],'Position',[550 150 580 180]);
add_block('simulink/Math Operations/Gain',[S '/Kt'],'Position',[600 250 640 280],'Gain',f(P.Kt));
add_block('simulink/User-Defined Functions/Fcn',[S '/Tcog'],'Position',[600 320 640 350], ...
    'Expr',sprintf('%s*sin(84*u+%s)+%s*sin(168*u+%s)+%s*sin(252*u+%s)', ...
    f(P.T_cog1),f(P.ph_cog1),f(P.T_cog2),f(P.ph_cog2),f(P.T_cog3),f(P.ph_cog3)));
add_block('simulink/User-Defined Functions/Fcn',[S '/Tfric'],'Position',[600 380 640 410], ...
    'Expr',sprintf('%s*tanh(u/%s)+%s*u',f(P.Tc),f(P.w_s),f(P.Bv)));
add_block('simulink/Math Operations/Sum',[S '/sum_T'],'Position',[700 230 720 290],'Inputs','+---');
add_block('simulink/Math Operations/Gain',[S '/invJ'],'Position',[745 250 775 270],'Gain',f(1/(P.J+P.J_load)));
add_block('simulink/Continuous/Integrator',[S '/int_wm'],'Position',[600 520 630 550]);
add_block('simulink/Continuous/Integrator',[S '/int_thm'],'Position',[700 520 730 550]);
add_line(S,'In1/1','p1/1','autorouting','on');  add_line(S,'cos_th/1','p1/2','autorouting','on');
add_line(S,'In2/1','p2/1','autorouting','on');  add_line(S,'sin_th/1','p2/2','autorouting','on');
add_line(S,'p1/1','vd_s/1','autorouting','on'); add_line(S,'p2/1','vd_s/2','autorouting','on');
add_line(S,'In2/1','p3/1','autorouting','on');  add_line(S,'cos_th/1','p3/2','autorouting','on');
add_line(S,'In1/1','p4/1','autorouting','on');  add_line(S,'sin_th/1','p4/2','autorouting','on');
add_line(S,'p3/1','vq_s/1','autorouting','on'); add_line(S,'p4/1','vq_s/2','autorouting','on');
add_line(S,'int_wm/1','we_g/1','autorouting','on');
add_line(S,'we_g/1','ed_p/1','autorouting','on');
add_line(S,'int_iq/1','ed_p/2','autorouting','on');
add_line(S,'ed_p/1','ed_g/1','autorouting','on');
add_line(S,'int_id/1','Rid/1','autorouting','on');
add_line(S,'vd_s/1','sum_d/1','autorouting','on');
add_line(S,'ed_g/1','sum_d/2','autorouting','on');
add_line(S,'Rid/1','sum_d/3','autorouting','on');
add_line(S,'sum_d/1','invLd/1','autorouting','on');
add_line(S,'invLd/1','int_id/1','autorouting','on');
add_line(S,'int_id/1','Ld_g/1','autorouting','on');
add_line(S,'Ld_g/1','lam_sum/1','autorouting','on');
add_line(S,'lam/1','lam_sum/2','autorouting','on');
add_line(S,'lam_sum/1','eq_p/1','autorouting','on');
add_line(S,'we_g/1','eq_p/2','autorouting','on');
add_line(S,'int_iq/1','Riq/1','autorouting','on');
add_line(S,'vq_s/1','sum_q/1','autorouting','on');
add_line(S,'eq_p/1','sum_q/2','autorouting','on');
add_line(S,'Riq/1','sum_q/3','autorouting','on');
add_line(S,'sum_q/1','invLq/1','autorouting','on');
add_line(S,'invLq/1','int_iq/1','autorouting','on');
add_line(S,'int_iq/1','Kt/1','autorouting','on');
add_line(S,'int_thm/1','Tcog/1','autorouting','on');
add_line(S,'int_wm/1','Tfric/1','autorouting','on');
add_line(S,'Kt/1','sum_T/1','autorouting','on');
add_line(S,'In3/1','sum_T/2','autorouting','on');
add_line(S,'Tcog/1','sum_T/3','autorouting','on');
add_line(S,'Tfric/1','sum_T/4','autorouting','on');
add_line(S,'sum_T/1','invJ/1','autorouting','on');
add_line(S,'invJ/1','int_wm/1','autorouting','on');
add_line(S,'int_wm/1','int_thm/1','autorouting','on');
add_line(S,'int_id/1','Out1/1','autorouting','on');
add_line(S,'int_iq/1','Out2/1','autorouting','on');
add_line(S,'Kt/1','Out3/1','autorouting','on');
add_line(S,'int_wm/1','Out4/1','autorouting','on');
add_line(S,'int_thm/1','Out5/1','autorouting','on');

%% ===================== Enc（8192 CPR 量化 + 类型-2 跟踪观测器） =====================
S=[mdl '/Enc'];
delete_line(S,'In1/1','Out1/1'); delete_block([S '/In1']); delete_block([S '/Out1']);
add_block('built-in/Inport',[S '/In1'],'Position',[20 70 50 90],'Port','1');
add_block('built-in/Outport',[S '/Out1'],'Position',[640 60 670 80],'Port','1');
add_block('built-in/Outport',[S '/Out2'],'Position',[640 140 670 160],'Port','2');
add_block('simulink/Discontinuities/Quantizer',[S '/Q'],'Position',[95 65 135 95], ...
    'QuantizationInterval',f(2*pi/8192),'SampleTime',f(Ts));
add_block('simulink/Math Operations/Sum',[S '/e'],'Position',[180 65 200 105],'Inputs','+-');
add_block('simulink/Math Operations/Gain',[S '/k1'],'Position',[235 45 265 75],'Gain',f(2*1.0*2*pi*120));
add_block('simulink/Math Operations/Gain',[S '/k2'],'Position',[235 105 265 135],'Gain',f((2*pi*120)^2));
add_block('simulink/Math Operations/Sum',[S '/s1'],'Position',[300 50 320 90],'Inputs','++');
add_block('simulink/Discrete/Unit Delay',[S '/D1'],'Position',[400 60 440 100], ...
    'SampleTime',f(Ts),'InitialCondition','0');
add_block('simulink/Discrete/Unit Delay',[S '/D2'],'Position',[400 150 440 190], ...
    'SampleTime',f(Ts),'InitialCondition','0');
add_block('simulink/Math Operations/Gain',[S '/Ts1'],'Position',[345 55 375 85],'Gain',f(Ts));
add_block('simulink/Math Operations/Sum',[S '/sx1'],'Position',[345 110 365 150],'Inputs','++');
add_block('simulink/Math Operations/Gain',[S '/Ts2'],'Position',[345 200 375 230],'Gain',f(Ts));
add_block('simulink/Math Operations/Sum',[S '/sx2'],'Position',[470 160 490 200],'Inputs','++');
add_line(S,'In1/1','Q/1','autorouting','on');
add_line(S,'Q/1','e/1','autorouting','on');
add_line(S,'D1/1','e/2','autorouting','on');
add_line(S,'e/1','k1/1','autorouting','on');
add_line(S,'e/1','k2/1','autorouting','on');
add_line(S,'D2/1','s1/1','autorouting','on');
add_line(S,'k1/1','s1/2','autorouting','on');
add_line(S,'s1/1','Ts1/1','autorouting','on');
add_line(S,'Ts1/1','sx1/1','autorouting','on');
add_line(S,'D1/1','sx1/2','autorouting','on');
add_line(S,'sx1/1','D1/1','autorouting','on');
add_line(S,'k2/1','Ts2/1','autorouting','on');
add_line(S,'Ts2/1','sx2/1','autorouting','on');
add_line(S,'D2/1','sx2/2','autorouting','on');
add_line(S,'sx2/1','D2/1','autorouting','on');
add_line(S,'D1/1','Out1/1','autorouting','on');
add_line(S,'D2/1','Out2/1','autorouting','on');

%% ===================== 顶层连线 =====================
add_line(mdl,'ref/1','demux/1','autorouting','on');
add_line(mdl,'demux/1','Ctrl/1','autorouting','on');
add_line(mdl,'demux/2','Ctrl/2','autorouting','on');
add_line(mdl,'demux/3','PMSM/3','autorouting','on');
add_line(mdl,'Ctrl/1','Inv/1','autorouting','on');
add_line(mdl,'Ctrl/2','Inv/2','autorouting','on');
add_line(mdl,'Ctrl/3','Mux/12','autorouting','on');
add_line(mdl,'Inv/1','PMSM/1','autorouting','on');
add_line(mdl,'Inv/2','PMSM/2','autorouting','on');
add_line(mdl,'Inv/3','Mux/13','autorouting','on');
add_line(mdl,'PMSM/5','Enc/1','autorouting','on');
add_line(mdl,'PMSM/5','Mux/2','autorouting','on');
add_line(mdl,'Enc/1','Ctrl/3','autorouting','on');
add_line(mdl,'Enc/1','Mux/3','autorouting','on');
add_line(mdl,'Enc/2','Ctrl/4','autorouting','on');
add_line(mdl,'Enc/2','Mux/5','autorouting','on');
add_line(mdl,'PMSM/1','Ctrl/5','autorouting','on');
add_line(mdl,'PMSM/1','Mux/6','autorouting','on');
add_line(mdl,'PMSM/2','Ctrl/6','autorouting','on');
add_line(mdl,'PMSM/2','Mux/7','autorouting','on');
add_line(mdl,'Ctrl/1','Mux/8','autorouting','on');
add_line(mdl,'Ctrl/2','Mux/9','autorouting','on');
add_line(mdl,'PMSM/3','Mux/10','autorouting','on');
add_line(mdl,'demux/3','Mux/11','autorouting','on');
add_line(mdl,'demux/1','Mux/1','autorouting','on');
add_line(mdl,'demux/2','Mux/4','autorouting','on');
add_line(mdl,'Mux/1','Log/1','autorouting','on');
% Scope: 位置指令/实际/反馈、速度指令、iq
add_line(mdl,'demux/1','MuxS/1','autorouting','on');
add_line(mdl,'PMSM/5','MuxS/2','autorouting','on');
add_line(mdl,'Enc/1','MuxS/3','autorouting','on');
add_line(mdl,'demux/2','MuxS/4','autorouting','on');
add_line(mdl,'Enc/2','MuxS/5','autorouting','on');
add_line(mdl,'PMSM/2','MuxS/6','autorouting','on');
add_line(mdl,'MuxS/1','Scope/1','autorouting','on');


%% ===================== 求解器与保存 =====================
set_param(mdl,'PreLoadFcn',sprintf('cog_x=linspace(0,2*pi,674)''; cog_y=zeros(674,1); Tff=0;'));
set_param(mdl,'SolverType','Fixed-step','Solver','ode4','FixedStep',f(P.Ts_sim), ...
    'StopTime','1','SaveTime','on','SaveOutput','off','SaveState','off', ...
    'SignalLogging','off','ReturnWorkspaceOutputs','on','ZoomFactor','90');
try
    Simulink.BlockDiagram.arrangeSystem(mdl);
catch
    warning('arrangeSystem 失败，保留手工布局');
end
save_system(mdl,[mdl '.slx']);
fprintf('model saved: %s.slx\n',mdl);
end

%% ===================== 局部函数 =====================
function set_pid(blk,Kp,Ki,Klim,Ts)
set_param(blk,'Controller','PI','TimeDomain','Discrete','SampleTime',Ts, ...
    'IntegratorMethod','Forward Euler','UseKiTs','off','P',Kp,'I',Ki,'D','0', ...
    'LimitOutput','on','UpperSaturationLimit',Klim,'LowerSaturationLimit',sprintf('-%.10g',str2double(Klim)), ...
    'AntiWindupMode','clamping','InitialConditionForIntegrator','0');
end
