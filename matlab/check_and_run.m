function check_and_run()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\check_run.txt';
mdl = 'x2212_6MOSFET_PMSM';
load_system(fullfile(d,[mdl '.slx']));
fid = fopen(out,'w','n','UTF-8');

% --- 1) 核对参数 ---
b = [mdl '/X2212_PMSM'];
fprintf(fid,'== 参数核对 ==\n');
keys = {'nPolePairs','pm_flux_linkage','Rs','Ld','Lq','L0','J','lam'};
for i=1:numel(keys)
    try
        v = get_param(b,keys{i});
        fprintf(fid,'  %-16s = %s\n', keys{i}, v);
    catch e
        fprintf(fid,'  %-16s ERR\n', keys{i});
    end
end

% --- 2) 打开示波器记录 ---
sc = Simulink.findBlocksOfType(mdl,'Scope');
fprintf(fid,'== scopes: %d ==\n', numel(sc));
for i=1:numel(sc)
    try
        set_param(sc(i),'DataLogging','on');
        fprintf(fid,'  [%s] logging on, %d inputs\n', get_param(sc(i),'Name'), numel(get_param(sc(i),'InputPorts')));
    catch e
        fprintf(fid,'  scope %d fail: %s\n', i, e.message);
    end
end

% --- 3) 运行 ---
fprintf(fid,'== run ==\n');
t0 = tic;
try
    so = sim(mdl,'ReturnWorkspaceOutputs','on');
    fprintf(fid,'  wall = %.1f s\n', toc(t0));
catch e
    fprintf(fid,'  SIM FAIL: %s\n', e.message);
    fclose(fid); return;
end

% --- 4) 统计 ---
try
    lg = so.logsout;
    fprintf(fid,'  logged signals: %d\n', lg.numElements);
    for i=1:lg.numElements
        el = lg{i};
        try
            ts = el.Values;
            data = ts.Data;
            if isstruct(data), continue; end
            if ndims(data) > 2, data = squeeze(data); end
            fprintf(fid,'  [%s] size=%s  min=%.4g  max=%.4g  last=%.4g\n', ...
                el.Name, mat2str(size(data)), min(data(:)), max(data(:)), data(end,1));
        catch e
            fprintf(fid,'  [%s] stat fail: %s\n', el.Name, e.message);
        end
    end
catch e
    fprintf(fid,'  no logsout: %s\n', e.message);
end
fclose(fid);
