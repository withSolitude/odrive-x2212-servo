function run_other()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\other_run.txt';
fid = fopen(out,'w','n','UTF-8');
names = {'x2212_6MOSFET_PMSM.slx','x2212_PMSM_Model.slx'};
for k=1:numel(names)
    nm = names{k};
    fprintf(fid,'\n==== %s ====\n', nm);
    try
        mdl = load_system(fullfile(d,nm));
    catch e
        fprintf(fid,'load fail %s\n', e.message); continue;
    end
    st = get_param(mdl,'StopTime');
    fprintf(fid,'StopTime=%s\n', st);
    t0 = tic;
    try
        out2 = sim(mdl,'ReturnWorkspaceOutputs','on');
        el = toc(t0);
        fprintf(fid,'SIM OK  wall=%.1f s\n', el);
        try
            fprintf(fid,'tout: %d pts, %.4g .. %.4g\n', numel(out2.tout), out2.tout(1), out2.tout(end));
        catch, fprintf(fid,'no tout\n'); end
    catch e
        el = toc(t0);
        fprintf(fid,'SIM FAIL after %.1f s: %s\n', el, e.message);
    end
    close_system(mdl,0);
end
fclose(fid);
