function trace_mech()
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
copyfile('E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx', fullfile(tmp,'m7.slx'));
mdl = 'm7';
load_system(fullfile(tmp,'m7.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\mech.txt','w','n','UTF-8');
b = [mdl '/X2212_PMSM'];
ph = get_param(b,'PortHandles');
fn = fieldnames(ph);
for i=1:numel(fn)
    v = ph.(fn{i});
    fprintf(fid,'%s: %d ports\n', fn{i}, numel(v));
    for k=1:numel(v)
        try
            l = get_param(v(k),'Line');
            if l > 0
                dp = get_param(l,'DstPortHandle');
                sp = get_param(l,'SrcPortHandle');
                other = dp; if v(k)==dp(1), other = sp; end
                nm = '?';
                if other(1) > 0
                    nm = get_param(get_param(other(1),'Parent'),'Name');
                end
                fprintf(fid,'   [%d] -> %s\n', k, strrep(nm,newline,' '));
            else
                fprintf(fid,'   [%d] unconnected\n', k);
            end
        catch e
            fprintf(fid,'   [%d] err %s\n', k, e.message);
        end
    end
end
% 列出机械相关块
h = Simulink.findBlocks(mdl);
fprintf(fid,'-- mechanical blocks --\n');
for i=1:numel(h)
    try
        nm = get_param(h(i),'Name');
        cp = '';
        try, cp = get_param(h(i),'ComponentPath'); catch, end
        if ~isempty(strfind(lower(cp),'rotational')) || ~isempty(strfind(lower(nm),'inertia')) ...
           || ~isempty(strfind(lower(nm),'torque')) || ~isempty(strfind(lower(cp),'mechanical'))
            fprintf(fid,'   %-28s %s\n', strrep(nm,newline,' '), cp);
        end
    catch, end
end
fclose(fid);
close_system(mdl,0);
