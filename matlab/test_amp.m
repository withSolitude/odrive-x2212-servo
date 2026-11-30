function test_amp()
src = 'E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
if ~exist(tmp,'dir'), mkdir(tmp); end
copyfile(src, fullfile(tmp,'m5.slx'));
mdl = 'm5';
load_system(fullfile(tmp,'m5.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\amp_test.txt','w','n','UTF-8');
% 只改副本里的正弦幅值
for nm = {'Sine_A','Sine_B','Sine_C'}
    try, set_param([mdl '/' nm{1}],'Amplitude','0.5'); catch e, fprintf(fid,'amp fail %s\n',e.message); end
end
% 只保留位置/速度/门极三个记录
sc = Simulink.findBlocksOfType(mdl,'Scope');
keep = {'Scope_Position','Scope_Speed','Scope_ABC_Current'};
for i=1:numel(sc)
    nm = get_param(sc(i),'Name'); nm = strrep(nm,newline,'');
    if ~any(strcmp(nm,keep)), continue; end
    ph = get_param(sc(i),'PortHandles');
    l = get_param(ph.Inport(1),'Line');
    srcp = get_param(l,'SrcPortHandle');
    bn = ['TW_' nm];
    try
        add_block('simulink/Sinks/To Workspace',[mdl '/' bn],'Position',get_param(sc(i),'Position'), ...
            'VariableName',bn,'SaveFormat','Timeseries');
        add_line(mdl, srcp, [bn '/1']);
        fprintf(fid,'hooked %s\n', nm);
    catch e
        fprintf(fid,'hook %s fail: %s\n', nm, e.message);
    end
    delete_block(sc(i));
end
t0=tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'wall=%.1f\n', toc(t0));
catch e
    fprintf(fid,'FAIL %s\n', e.message); fclose(fid); return;
end
for v = {'TW_Scope_Position','TW_Scope_Speed','TW_Scope_ABC_Current'}
    try
        d = squeeze(so.(v{1}).Data); if isvector(d), d=d(:); end
        if size(d,2)>1, d=d(:,1); end
        fprintf(fid,'%-22s min=%10.4g max=%10.4g last=%10.4g\n', v{1}, min(d), max(d), d(end));
    catch e, fprintf(fid,'%s err\n', v{1}); end
end
fclose(fid);
close_system(mdl,0);
