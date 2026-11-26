function make_figs()
%MAKE_FIGS  由 data/cases.mat 生成报告用图与指标统计
P = params_x2212(); figd='..\fig\'; load('..\data\cases.mat'); load('..\data\cog_lut.mat'); S=load('..\data\cog_id.mat');
set(0,'defaultaxesfontname','Microsoft YaHei','defaulttextfontname','Microsoft YaHei', ...
      'defaultaxesfontsize',10,'defaultlinelinewidth',1.2,'defaultaxesgridalpha',0.25);
fid = fopen('..\data\stats.txt','w'); pr=@(varargin) fprintf(fid,varargin{:});
R2D=180/pi;

try
    open_system('x2212_servo');
    print('-sx2212_servo','-dpng','-r85',[figd 'fig1_model.png']);
    close_system('x2212_servo',0);
catch e, fprintf('shot fail %s\n',e.message); end

%% 图2 阶跃
f=figure('Position',[50 50 920 640]);
tt=Y1b.t; e1=R2D*(Y1a.theta_ref-Y1a.theta); e2=R2D*(Y1b.theta_ref-Y1b.theta);
subplot(2,2,[1 2]); plot(tt,R2D*Y1a.theta_ref,'k--',tt,R2D*Y1a.theta,tt,R2D*Y1b.theta); grid on;
ylabel('位置 \theta / (^\circ)'); xlabel('t / s'); xlim([0 0.35]); ylim([0 100]);
legend('指令','仅三环','三环+前馈','Location','southeast'); title('(a) 90^\circ 阶跃响应');
subplot(2,2,3); plot(tt,e1,tt,e2); grid on; xlim([0.05 0.35]); ylabel('误差 / (^\circ)');
xlabel('t / s'); legend('仅三环','三环+前馈'); title('(b) 位置误差');
subplot(2,2,4); plot(tt,Y1a.iq,tt,Y1b.iq); grid on; xlim([0.04 0.14]);
ylabel('i_q / A'); xlabel('t / s'); legend('仅三环','三环+前馈'); title('(c) q 轴电流');
print(f,'-dpng','-r150',[figd 'fig2_step.png']); close(f);
[os1,tr1,ts1,ess1,ipk1]=stepstat(Y1a); [os2,tr2,ts2,ess2,ipk2]=stepstat(Y1b);
pr('STEP  : os=%.2f tr=%.1f ts=%.1f ess=%.4f iqpk=%.2f\n',os1,tr1,ts1,ess1,ipk1);
pr('STEP+c: os=%.2f tr=%.1f ts=%.1f ess=%.4f iqpk=%.2f\n',os2,tr2,ts2,ess2,ipk2);

%% 图3 正弦
f=figure('Position',[50 50 920 540]); m=Y2b.t>0.2;
subplot(2,1,1); plot(Y2a.t,R2D*Y2a.theta_ref,'k--',Y2a.t,R2D*Y2a.theta,Y2a.t,R2D*Y2b.theta); grid on;
ylabel('\theta / (^\circ)'); legend('指令','仅三环','三环+前馈','Location','southeast');
title('(a) 1 Hz、\pm30^\circ 正弦跟踪'); xlim([0 1]);
subplot(2,1,2); plot(Y2a.t,R2D*(Y2a.theta_ref-Y2a.theta),Y2b.t,R2D*(Y2b.theta_ref-Y2b.theta)); grid on;
ylabel('跟踪误差 / (^\circ)'); xlabel('t / s'); legend('仅三环','三环+前馈');
e2a=rms(Y2a.theta_ref(m)-Y2a.theta(m))*R2D; e2b=rms(Y2b.theta_ref(m)-Y2b.theta(m))*R2D;
title(sprintf('(b) 跟踪误差  RMS %.3f^\\circ \\rightarrow %.3f^\\circ',e2a,e2b));
print(f,'-dpng','-r150',[figd 'fig3_sine.png']); close(f);
pr('SINE  : %.3f -> %.3f deg (%.0f%%)\n',e2a,e2b,100*(e2b-e2a)/e2a);

%% 图4 低速 10 r/min
f=figure('Position',[50 50 920 540]); m=Y3b.t>1.2; wref=2*pi*10/60;
subplot(2,1,1); plot(Y3a.t,Y3a.w_hat,Y3b.t,Y3b.w_hat); hold on; yline(wref,'k--'); grid on; xlim([1.2 3]);
ylabel('\omega / (rad/s)'); legend('仅三环','三环+前馈','指令'); title('(a) 10 r/min 匀速段速度');
subplot(2,1,2); plot(Y3a.t,R2D*(Y3a.theta_ref-Y3a.theta),Y3b.t,R2D*(Y3b.theta_ref-Y3b.theta));
grid on; xlim([1.2 3]); ylabel('位置误差 / (^\circ)'); xlabel('t / s'); legend('仅三环','三环+前馈');
print(f,'-dpng','-r150',[figd 'fig4_lowspeed.png']); close(f);
w1=Y3a.w_hat(m); w2=Y3b.w_hat(m);
pr('LOW10 : %.0f%% -> %.0f%%, pp %.3f/%.3f, errpp %.3f/%.3f deg\n', ...
 100*(max(w1)-min(w1))/wref,100*(max(w2)-min(w2))/wref,max(w1)-min(w1),max(w2)-min(w2), ...
 R2D*(max(Y3a.theta_ref(m)-Y3a.theta(m))-min(Y3a.theta_ref(m)-Y3a.theta(m))), ...
 R2D*(max(Y3b.theta_ref(m)-Y3b.theta(m))-min(Y3b.theta_ref(m)-Y3b.theta(m))));

%% 图5 扰动
f=figure('Position',[50 50 920 340]);
tt=Y4.t; base=mean(Y4.theta(tt>0.2 & tt<0.25));
plot(tt,R2D*(Y4.theta-base)); grid on; xlim([0.2 0.5]); hold on;
yline(R2D*(deg2rad(45)-base),'k--'); ylabel('\Delta\theta / (^\circ)'); xlabel('t / s');
title('0.05 N\cdotm 负载突加（t=0.25 s）的位置跌落与恢复');
print(f,'-dpng','-r150',[figd 'fig5_dist.png']); close(f);
i0=find(tt>=0.25,1); th0=Y4.theta(i0); dev=R2D*(th0-min(Y4.theta(tt>=0.25)));
pr('DIST  : dev=%.2f deg, iq step=%.2f A\n',dev, Y4.iq(find(tt>=0.27,1))-Y4.iq(find(tt>=0.24,1)));

%% 图6 额定
f=figure('Position',[50 50 1000 640]); m5=Y5.t>0.8;
subplot(2,2,1); plot(Y5.t,Y5.w_hat*60/2/pi); grid on; ylabel('n / (r/min)'); title('(a) 转速'); xlabel('t/s');
subplot(2,2,2); plot(Y5.t,Y5.id,Y5.t,Y5.iq); grid on; ylabel('i_{dq} / A'); legend('i_d','i_q'); title('(b) dq 电流'); xlabel('t/s');
subplot(2,2,3); plot(Y5.t,Y5.vd,Y5.t,Y5.vq); grid on; ylabel('v_{dq} / V'); legend('v_d','v_q'); title('(c) dq 电压'); xlabel('t/s');
subplot(2,2,4); plot(Y5.t,1.5*(Y5.vd.*Y5.id+Y5.vq.*Y5.iq),Y5.t,Y5.Te.*Y5.w_hat); grid on;
ylabel('功率 / W'); legend('电功率','机械功率'); title('(d) 功率'); xlabel('t/s');
print(f,'-dpng','-r150',[figd 'fig6_rated.png']); close(f);
vd=mean(Y5.vd(m5)); vq=mean(Y5.vq(m5)); id=mean(Y5.id(m5)); iq=mean(Y5.iq(m5));
Pin=1.5*(vd*id+vq*iq); Pm=mean(Y5.Te(m5).*Y5.w_hat(m5)); Pcu=1.5*P.Rs*(id^2+iq^2);
pr('RATED : iq=%.2f vd=%.2f vq=%.2f |v|=%.2f m=%.3f Pin=%.1f Pm=%.1f Pcu=%.1f eff=%.1f\n', ...
 iq,vd,vq,hypot(vd,vq),hypot(vd,vq)/P.Vmax,Pin,Pm,Pcu,100*Pm/Pin);

%% 图7 极限
f=figure('Position',[50 50 1000 480]);
subplot(1,3,1); plot(Y6.t,Y6.w_hat*60/2/pi); grid on; ylabel('n / (r/min)'); xlabel('t/s'); title('(a) 加速至 5000 r/min');
subplot(1,3,2); plot(Y6.t,Y6.iq,Y6.t,Y6.iq_ref); grid on; ylabel('i_q / A'); xlabel('t/s'); legend('i_q','i_q^*'); title('(b) 电流与限幅');
subplot(1,3,3); plot(Y6.t,Y6.m); grid on; ylabel('电压利用率'); xlabel('t/s'); title('(c) m=|v|/V_{max}');
print(f,'-dpng','-r150',[figd 'fig7_limit.png']); close(f);
pr('LIMIT : nmax=%.0f iqpk=%.1f umax=%.3f\n',max(Y6.w_hat)*60/2/pi,max(abs(Y6.iq)),max(Y6.m));

%% 图8 齿槽辨识
f=figure('Position',[50 50 920 400]);
th=linspace(0,2*pi,6000);
Tct=P.T_cog1*sin(84*th+P.ph_cog1)+P.T_cog2*sin(168*th+P.ph_cog2)+P.T_cog3*sin(252*th+P.ph_cog3);
s1=S.cog1(:); s1=interp1(S.ctr(:),s1,[S.ctr(:);2*pi],'linear','extrap');
plot(th*R2D,Tct,'k',cog_x*R2D,cog_y*P.Kt,'r--',[S.ctr(:);2*pi]*R2D,[s1;S.cog1(1)]*P.Kt,'b:.'); grid on; xlim([0 12]);
xlabel('\theta / (^\circ)'); ylabel('T_{cog} / (N\cdotm)');
legend('模型真值','理想标定表','60 r/min 电流映射','Location','best'); title('齿槽转矩与两种辨识结果（前 12^\circ）');
print(f,'-dpng','-r150',[figd 'fig8_cogid.png']); close(f);

%% 图9 相电流
f=figure('Position',[50 50 920 360]);
ia=Y5.id.*cos(Y5.theta)-Y5.iq.*sin(Y5.theta);
ib=Y5.id.*cos(Y5.theta-2*pi/3)-Y5.iq.*sin(Y5.theta-2*pi/3);
ic=Y5.id.*cos(Y5.theta+2*pi/3)-Y5.iq.*sin(Y5.theta+2*pi/3);
plot(Y5.t,ia,Y5.t,ib,Y5.t,ic); grid on; xlim([0.85 0.90]);
xlabel('t / s'); ylabel('相电流 / A'); legend('i_a','i_b','i_c'); title('额定工况三相电流');
print(f,'-dpng','-r150',[figd 'fig9_phase.png']); close(f);

%% 图10 纹波-转速
f=figure('Position',[50 50 720 420]);
bar(spd,[rip(:,1) rip(:,2)]); grid on; ylim([0 1250]);
xlabel('转速 / (r/min)'); ylabel('速度纹波 (max-min)/\omega^* / %');
legend('仅三环','三环+前馈','Location','northeast'); title('速度纹波随转速变化');
print(f,'-dpng','-r150',[figd 'fig10_ripple.png']); close(f);

fclose(fid); disp('figs ok');
end

function [os,tr,ts,ess,ipk]=stepstat(Y)
R2D=180/pi; t=Y.t; th=Y.theta; fin=deg2rad(90);
os=R2D*(max(th)-fin)/90*100;
t10=find(th>=0.1*fin,1); t90=find(th>=0.9*fin,1); tr=1000*(t(t90)-t(t10));
e=abs(Y.theta_ref-th); idx=find(e>0.02*fin,1,'last');
if isempty(idx), ts=0; else, ts=1000*t(idx); end
ess=R2D*abs(Y.theta_ref(end)-th(end)); ipk=max(abs(Y.iq));
end
