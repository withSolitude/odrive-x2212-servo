function build_lut()
% 用 60 r/min 扫描结果构造补偿表（幅值经闭环低通衰减，属真实可辨识量）
P=params_x2212(); S=load('..\data\cog_id.mat');
nB=numel(S.cog1); k=max(2,round(nB/84/4)); ker=ones(k,1)/k;
c1=S.cog1(:);
c1=conv([c1(end-k+1:end); c1; c1(1:k)],ker,'same'); c1=c1(k+1:k+nB);
cog_x=[0; S.ctr(:); 2*pi]; cog_y=[c1(end); c1; c1(1)]; Tff=S.Tff;
th=cog_x(1:end-1);
Tct=P.T_cog1*sin(84*th+P.ph_cog1)+P.T_cog2*sin(168*th+P.ph_cog2)+P.T_cog3*sin(252*th+P.ph_cog3);
yy=cog_y(1:end-1)*P.Kt;
c=(Tct-mean(Tct))'*(yy-mean(yy))/(norm(Tct-mean(Tct))*norm(yy-mean(yy)));
g=(yy'*Tct)/(Tct'*Tct);
save('..\data\cog_lut.mat','cog_x','cog_y','Tff');
fid=fopen('..\data\lut.txt','w');
fprintf(fid,'corr=%.3f gain=%.3f peak_id=%.4f peak_true=%.4f Tff=%.4f\n',c,g,max(abs(yy)),max(abs(Tct)),Tff);
fclose(fid);
end
