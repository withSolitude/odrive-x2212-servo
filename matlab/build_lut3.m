function build_lut3()
% 理想标定表（等价于锁转子逐点静态标定）：用于评估前馈补偿的性能上限
P=params_x2212(); n=672; x=linspace(0,2*pi,n+1)';
th=x(1:end-1);
c=P.T_cog1*sin(84*th+P.ph_cog1)+P.T_cog2*sin(168*th+P.ph_cog2)+P.T_cog3*sin(252*th+P.ph_cog3);
cog_x=x; cog_y=[c;c(1)]/P.Kt; Tff=P.Tc;
save('..\data\cog_lut.mat','cog_x','cog_y','Tff');
disp('ideal LUT built');
end
