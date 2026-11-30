function run_copy()
src = 'E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
if ~exist(tmp,'dir'), mkdir(tmp); end
copyfile(src, fullfile(tmp,'m_copy.slx'));
addpath(tmp);
mdl = 'm_copy';
load_system(fullfile(tmp,'m_copy.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\run_copy.txt','w','n','UTF-8');
sc = Simulink.findBlocksOfType(mdl,'Scope');
ok = 0;
for i=1:numel(sc)
    try
        set_param(sc(i),'DataLogging','on');
        try
            set_param(sc(i),'DataLoggingName', sprintf('S%d',i));
            ok = ok + 1;
        catch e2
            fprintf(fid,'name set fail %d: %s\n', i, e2.message);
        end
    catch e
        fprintf(fid,'log on fail %d: %s\n', i, e.message);
    end
end
fprintf(fid,'scopes=%d nameset=%d\n', numel(sc), ok);
t0=tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'wall=%.1f s\n', toc(t0));
catch e
    fprintf(fid,'SIM FAIL: %s\n', e.message);
    fclose(fid); return;
end
try
    lg = so.logsout;
    fprintf(fid,'signals=%d\n', lg.numElements);
    for i=1:lg.numElements
        el = lg{i}; data = el.Values.Data;
        if isstruct(data), continue; end
        dm = squeeze(data);
        if isvector(dm), dm=dm(:); end
        fprintf(fid,'[%-10s] n=%5d min=%10.4g max=%10.4g last=%10.4g\n', ...
            el.Name, size(dm,1), min(dm(:)), max(dm(:)), dm(end,1));
    end
catch e
    fprintf(fid,'logs err: %s\n', e.message);
end
fclose(fid);
close_system(mdl,0);
