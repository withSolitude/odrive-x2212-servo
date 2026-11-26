function run_cases()
%RUN_CASES  复现报告全部仿真工况（需先运行 ident.m 生成 cog_id.mat）
P = params_x2212();  datad='..\data\';
load([datad 'cog_lut.mat']);   % cog_x, cog_y, Tff
tic;
%% 1 阶跃
T=0.5; t=(0:1e-4:T)'; th=deg2rad(90)*(t>=0.05);
Y1a = sim_case(P,[t,th,0*t,0*t],T);
Y1b = sim_case(P,[t,th,0*t,0*t],T,cog_x,cog_y,Tff);
disp('1 ok');
%% 2 正弦
T=1.0; t=(0:1e-4:T)'; w=2*pi; A=deg2rad(30);
Y2a = sim_case(P,[t,A*sin(w*t),A*w*cos(w*t),0*t],T);
Y2b = sim_case(P,[t,A*sin(w*t),A*w*cos(w*t),0*t],T,cog_x,cog_y,Tff);
disp('2 ok');
%% 3 低速 10 r/min
T=2.2; t=(0:1e-4:T)'; wr=2*pi*10/60*min(t/0.4,1);
Y3a = sim_case(P,[t,cumtrapz(t,wr),wr,0*t],T);
Y3b = sim_case(P,[t,cumtrapz(t,wr),wr,0*t],T,cog_x,cog_y,Tff);
disp('3 ok');
%% 4 负载扰动
T=0.5; t=(0:1e-4:T)'; th=deg2rad(45)*(t>=0.02); TL=0.05*(t>=0.25);
Y4 = sim_case(P,[t,th,0*t,TL],T,cog_x,cog_y,Tff);
disp('4 ok');
%% 5 额定
T=1.2; t=(0:1e-4:T)'; wr=314.2*min(t/0.3,1); TL=0.06*(t>=0.3);
Y5 = sim_case(P,[t,cumtrapz(t,wr),wr,TL],T,cog_x,cog_y,Tff);
disp('5 ok');
%% 6 极限
T=0.8; t=(0:1e-4:T)'; wr=523.6*min(t/0.3,1);
Y6 = sim_case(P,[t,cumtrapz(t,wr),wr,0*t],T,cog_x,cog_y,Tff);
disp('6 ok');
%% 7 转速-纹波扫描
spd = [5 10 20 40 60]; rip = zeros(numel(spd),2); T=2.2;
for k=1:numel(spd)
    t=(0:1e-4:T)'; wr=2*pi*spd(k)/60*min(t/0.4,1);
    simin=[t,cumtrapz(t,wr),wr,0*t];
    Ya=sim_case(P,simin,T); Yb=sim_case(P,simin,T,cog_x,cog_y,Tff);
    m=t>T*0.55; wm=2*pi*spd(k)/60;
    rip(k,1)=100*(max(Ya.w_hat(m))-min(Ya.w_hat(m)))/wm;
    rip(k,2)=100*(max(Yb.w_hat(m))-min(Yb.w_hat(m)))/wm;
    fprintf('  %2d r/min: %.0f%% -> %.0f%%\n',spd(k),rip(k,1),rip(k,2));
end
save([datad 'cases.mat'],'Y1a','Y1b','Y2a','Y2b','Y3a','Y3b','Y4','Y5','Y6','spd','rip','-v7.3');
fprintf('[OK] %.0f s\n',toc);
end
