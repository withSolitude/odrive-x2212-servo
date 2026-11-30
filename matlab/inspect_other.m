function inspect_other()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\other_report.txt';
files = dir(fullfile(d,'*.slx'));
fid = fopen(out,'w','n','UTF-8');
for k = 1:numel(files)
    name = files(k).name;
    fprintf(fid,'\n================ %s ================\n', name);
    try
        mdl = load_system(fullfile(d,name));
    catch e
        fprintf(fid,'LOAD FAIL: %s\n', e.message); continue;
    end
    try
        fprintf(fid,'solver=%s %s stop=%s\n', get_param(mdl,'Solver'), get_param(mdl,'SolverType'), get_param(mdl,'StopTime'));
    catch, end
    try
        blks = Simulink.findBlocksOfType(mdl,'Block');
        fprintf(fid,'blocks=%d\n', numel(blks));
    catch e, fprintf(fid,'blocks fail: %s\n', e.message); end
    try
        h = Simulink.findBlocksOfType(mdl,'SubSystem');
        fprintf(fid,'subsystems=%d\n', numel(h));
        for i=1:numel(h)
            fprintf(fid,'    [%d] %s\n', i, get_param(h(i),'Name'));
        end
    catch e, fprintf(fid,'subs fail: %s\n', e.message); end
    try
        h = Simulink.findBlocksOfType(mdl,'Gain');
        fprintf(fid,'-- Gains (%d)\n', numel(h));
        for i=1:numel(h)
            fprintf(fid,'    %-28s = %s\n', get_param(h(i),'Name'), get_param(h(i),'Gain'));
        end
    catch e, fprintf(fid,'gain fail %s\n',e.message); end
    try
        h = Simulink.findBlocksOfType(mdl,'Constant');
        fprintf(fid,'-- Constants (%d)\n', numel(h));
        for i=1:numel(h)
            fprintf(fid,'    %-28s = %s\n', get_param(h(i),'Name'), get_param(h(i),'Value'));
        end
    catch e, end
    close_system(mdl,0);
    fprintf(fid,'[closed]\n');
end
fclose(fid);
