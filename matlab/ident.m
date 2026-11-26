function ident()
%IDENT  两步辨识：60 r/min 扫描分离摩擦，4 r/min 慢扫提取齿槽转矩表
P = params_x2212(); datad='..\data\';
tic;
%% 第一步：60 r/min 正反转，分离摩擦
w0=2*pi; T=2.6; t=(0:1e-4:T)'; wr=min(t/0.25,1)*w0; thr=cumtrapz(t,wr);
Yf = sim_case(P,[t, thr, wr, 0*t],T);
Yb = sim_case(P,[t,-thr,-wr, 0*t],T);
nB=672; edges=linspace(0,2*pi,nB+1); ctr=edges(1:end-1)'+pi/nB;
sel=t>0.6;
bf=min(floor(mod(Yf.theta(sel),2*pi)/(2*pi)*nB)+1,nB);
bb=min(floor(mod(Yb.theta(sel),2*pi)/(2*pi)*nB)+1,nB);
ibf=accumarray(bf,Yf.iq(sel),[nB 1],@mean,NaN); ibb=accumarray(bb,Yb.iq(sel),[nB 1],@mean,NaN);
ibf=fillmissing(ibf,'linear','EndValues','nearest'); ibb=fillmissing(ibb,'linear','EndValues','nearest');
cog1=(ibf+ibb)/2; frc=(ibf-ibb)/2;
Tff = mean(frc)*P.Kt;
fprintf('[1] Tff = %.4f Nm (%.2f A), cog peak@60rpm = %.4f Nm\n',Tff,mean(frc),max(abs(cog1))*P.Kt);

%% 第二步：4 r/min 慢扫（启用摩擦前馈），映射齿槽
w1=2*pi*4/60; T2=15.8; t2=(0:1e-4:T2)'; wr2=min(t2/1.0,1)*w1; thr2=cumtrapz(t2,wr2);
Y2 = sim_case(P,[t2,thr2,wr2,0*t2],T2,[],[],Tff);
sel2 = t2>2.0;
b2=min(floor(mod(Y2.theta(sel2),2*pi)/(2*pi)*nB)+1,nB);
ib2=accumarray(b2,Y2.iq(sel2),[nB 1],@mean,NaN);
ib2=fillmissing(ib2,'linear','EndValues','nearest');
k=max(2,round(nB/84/4)); ker=ones(k,1)/k;
cog2=conv([ib2(end-k+1:end); ib2; ib2(1:k)],ker,'same'); cog2=cog2(k+1:k+nB);
cog_x=[edges(1) ctr' edges(end)]; cog_y=[cog2(end); cog2; cog2(1)];
save([datad 'cog_id.mat'],'cog_x','cog_y','Tff','cog1','frc','ctr','-v7.3');
fprintf('[2] cog peak@4rpm = %.4f Nm (true 0.0104 Nm)\n',max(abs(cog2))*P.Kt);

%% 校验：5 r/min 补偿前后
T3=6; t3=(0:1e-4:T3)'; wr3=0.5236*min(t3/0.5,1);
Ya=sim_case(P,[t3,cumtrapz(t3,wr3),wr3,0*t3],T3);
Yb2=sim_case(P,[t3,cumtrapz(t3,wr3),wr3,0*t3],T3,cog_x,cog_y,Tff);
m3=t3>2;
w_a=Ya.w_hat(m3); w_b=Yb2.w_hat(m3);
fprintf('[3] 5rpm ripple: %.0f%% -> %.0f%%, err_pp %.3f -> %.3f deg\n', ...
 100*(max(w_a)-min(w_a))/0.5236,100*(max(w_b)-min(w_b))/0.5236, ...
 180/pi*(max(Ya.theta_ref(m3)-Ya.theta(m3))-min(Ya.theta_ref(m3)-Ya.theta(m3))), ...
 180/pi*(max(Yb2.theta_ref(m3)-Yb2.theta(m3))-min(Yb2.theta_ref(m3)-Yb2.theta(m3))));
fprintf('elapsed %.0f s\n',toc);
end
