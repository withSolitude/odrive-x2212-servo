function check_and_run2()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\check_run2.txt';
mdl = 'x2212_6MOSFET_PMSM';
load_system(fullfile(d,[mdl '.slx']));
fid = fopen(out,'w','n','UTF-8');
b = [mdl '/X2212_PMSM'];
fprintf(fid,'== 参数 ==\n');
keys = {'nPolePairs','pm_flux_linkage','Rs','Ld','Lq','L0','J','lam'};
for i=1:numel(keys)
    fprintf(fid,'  %-16s = %s\n', keys{i}, get_param(b,keys{i}));
end
sc = Simulink.findBlocksOfType(mdl,'Scope');
for i=1:numel(sc)
    try
        nm = get_param(sc(i),'Name'); nm = strrep(nm,newline,'');
        set_param(sc(i),'DataLogging','on');
        set_param(sc(i),'DataLoggingNameMode','Custom');
        set_param(sc(i),'DataLoggingName',['S_' nm]);
    catch e
        fprintf(fid,'  scope %d cfg fail: %s\n', i, e.message);
    end
end
fprintf(fid,'== run ==\n');
t0=tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'  wall=%.1f s\n', toc(t0));
catch e
    fprintf(fid,'  FAIL: %s\n', e.message); fclose(fid); return;
end
try
    lg = so.logsout;
    fprintf(fid,'  signals=%d\n', lg.numElements);
    for i=1:lg.numElements
        el = lg{i}; data = el.Values.Data;
        if isstruct(data), continue; end
        dm = squeeze(data);
        if isvector(dm), dm = dm(:); end
        fprintf(fid,'  [%-18s] n=%d  min=%9.4g  max=%9.4g  last=%9.4g\n', ...
            el.Name, size(dm,1), min(dm(:)), max(dm(:)), dm(end,1));
    end
catch e
    fprintf(fid,'  logsout err: %s\n', e.message);
end
fclose(fid);
