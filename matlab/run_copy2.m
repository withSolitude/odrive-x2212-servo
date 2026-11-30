function run_copy2()
src = 'E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
if ~exist(tmp,'dir'), mkdir(tmp); end
copyfile(src, fullfile(tmp,'m2.slx'));
addpath(tmp);
mdl = 'm2';
load_system(fullfile(tmp,'m2.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\run_copy2.txt','w','n','UTF-8');
% 参数确认
b=[mdl '/X2212_PMSM'];
fprintf(fid,'Rs=%s Ld=%s J=%s\n', get_param(b,'Rs'), get_param(b,'Ld'), get_param(b,'J'));
sc = Simulink.findBlocksOfType(mdl,'Scope');
fprintf(fid,'scopes=%d\n', numel(sc));
for i=1:numel(sc)
    ph = get_param(sc(i),'PortHandles');
    srcs = [];
    for p=1:numel(ph.Inport)
        l = get_param(ph.Inport(p),'Line');
        if l > 0
            srcs(end+1) = get_param(l,'SrcPortHandle');
        else
            srcs(end+1) = -1;
        end
    end
    nm = get_param(sc(i),'Name'); nm = strrep(nm,newline,'');
    pos = get_param(sc(i),'Position');
    delete_block(sc(i));
    for p=1:numel(srcs)
        if srcs(p) < 0, continue; end
        bn = sprintf('TW_%s_%d', nm, p);
        try
            add_block('simulink/Sinks/To Workspace',[mdl '/' bn],'Position',pos, ...
                'VariableName',bn,'SaveFormat','Timeseries','SampleTime','-1');
            add_line(mdl, srcs(p), [bn '/1'],'autorouting','on');
        catch e
            fprintf(fid,'add %s fail: %s\n', bn, e.message);
        end
    end
end
fprintf(fid,'run...\n');
t0=tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'wall=%.1f s\n', toc(t0));
catch e
    fprintf(fid,'SIM FAIL: %s\n', e.message); fclose(fid); return;
end
vars = so.who;
fprintf(fid,'vars=%d\n', numel(vars));
for i=1:numel(vars)
    v = vars{i};
    if ~strncmp(v,'TW_',3), continue; end
    try
        ts = so.(v);
        d = squeeze(ts.Data);
        if isvector(d), d=d(:); end
        fprintf(fid,'[%-22s] n=%6d min=%10.4g max=%10.4g last=%10.4g\n', v, size(d,1), min(d(:)), max(d(:)), d(end,1));
    catch e
        fprintf(fid,'%s err %s\n', v, e.message);
    end
end
fclose(fid);
close_system(mdl,0);
