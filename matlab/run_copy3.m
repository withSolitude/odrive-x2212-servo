function run_copy3()
src = 'E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
if ~exist(tmp,'dir'), mkdir(tmp); end
copyfile(src, fullfile(tmp,'m3.slx'));
addpath(tmp);
mdl = 'm3';
load_system(fullfile(tmp,'m3.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\run_copy3.txt','w','n','UTF-8');

sc = Simulink.findBlocksOfType(mdl,'Scope');
fprintf(fid,'scopes=%d\n', numel(sc));
made = 0;
for i=1:numel(sc)
    ph = get_param(sc(i),'PortHandles');
    nm = get_param(sc(i),'Name'); nm = strrep(nm,newline,'');
    pos = get_param(sc(i),'Position');
    srcs = zeros(1,numel(ph.Inport));
    for p=1:numel(ph.Inport)
        l = get_param(ph.Inport(p),'Line');
        if l>0, srcs(p)=get_param(l,'SrcPortHandle'); end
    end
    for p=1:numel(srcs)
        if srcs(p)==0, continue; end
        bn = sprintf('TW_%s_%d', nm, p);
        try
            h = add_block('simulink/Sinks/To Workspace',[mdl '/' bn],'Position',pos, ...
                'VariableName',bn,'SaveFormat','Timeseries');
            add_line(mdl, srcs(p), [bn '/1'],'autorouting','on');
            made = made + 1;
        catch e
            fprintf(fid,'  %s fail: %s\n', bn, e.message);
        end
    end
    try, delete_block(sc(i)); catch, end
end
fprintf(fid,'TW made=%d\n', made);
t0=tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'wall=%.1f s\n', toc(t0));
catch e
    fprintf(fid,'SIM FAIL: %s\n', e.message); fclose(fid); return;
end
vars = so.who;
for i=1:numel(vars)
    v = vars{i};
    if ~strncmp(v,'TW_',3), continue; end
    try
        ts = so.(v); d = squeeze(ts.Data);
        if isvector(d), d=d(:); end
        if size(d,2) > 1, d = d(:,1); end
        fprintf(fid,'[%-24s] n=%6d min=%10.4g max=%10.4g mean=%10.4g last=%10.4g\n', ...
            v(4:end), size(d,1), min(d(:)), max(d(:)), mean(d), d(end));
    catch e
        fprintf(fid,'%s err %s\n', v, e.message);
    end
end
fclose(fid);
close_system(mdl,0);
