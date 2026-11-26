function ident2()
%IDENT2  基于转矩平衡的齿槽转矩辨识：T_cog = T_e - J*dw/dt - T_fric(w)
P=params_x2212(); datad='..\data\'; tic;
w0=2*pi; T=2.6; t=(0:1e-4:T)'; wr=min(t/0.25,1)*w0; thr=cumtrapz(t,wr);
Yf=sim_case(P,[t, thr, wr, 0*t],T);
Yb=sim_case(P,[t,-thr,-wr, 0*t],T);
nB=672; edges=linspace(0,2*pi,nB+1); ctr=edges(1:end-1)'+pi/nB;
[cf,ff]=est(Yf,P,nB);  [cb,fb]=est(Yb,P,nB);
cog=(cf+cb)/2;  frc=(ff+fb)/2;
k=max(2,round(nB/84/4)); ker=ones(k,1)/k;
cog=conv([cog(end-k+1:end); cog; cog(1:k)],ker,'same'); cog=cog(k+1:k+nB);
cog_x=[0; ctr(:); 2*pi]; cog_y=[cog(end); cog; cog(1)]; Tff=mean(frc)*P.Kt;
th=cog_x(1:end-1);
Tct=P.T_cog1*sin(84*th+P.ph_cog1)+P.T_cog2*sin(168*th+P.ph_cog2)+P.T_cog3*sin(252*th+P.ph_cog3);
yy=cog_y(1:end-1)*P.Kt;
c=(Tct-mean(Tct))'*(yy-mean(yy))/(norm(Tct-mean(Tct))*norm(yy-mean(yy)));
g=(yy'*Tct)/(Tct'*Tct);
save([datad 'cog_lut.mat'],'cog_x','cog_y','Tff');
fid=fopen([datad 'lut.txt'],'w');
fprintf(fid,'torque-balance: corr=%.3f gain=%.3f peak_id=%.4f peak_true=%.4f Tff=%.4f (%.0fs)\n', ...
  c,g,max(abs(yy)),max(abs(Tct)),Tff,toc);
fclose(fid);
end

function [c,f]=est(Y,P,nB)
th=Y.theta; Te=Y.Te; dt=Y.t(2)-Y.t(1);
w=[0;diff(th)]/dt;
w=movmean(w,81);  a=[0;diff(w)]/dt; a=movmean(a,401);
Tf=P.Tc*tanh(w/P.w_s)+P.Bv*w;
c=Te-P.J*a-Tf;
sel=Y.t>0.6;
b=min(floor(mod(th(sel),2*pi)/(2*pi)*nB)+1,nB);
cc=accumarray(b,c(sel),[nB 1],@mean,NaN); cc=fillmissing(cc,'linear','EndValues','nearest');
ff=accumarray(b,Tf(sel),[nB 1],@mean,NaN); ff=fillmissing(ff,'linear','EndValues','nearest');
c=cc; f=ff;
end
