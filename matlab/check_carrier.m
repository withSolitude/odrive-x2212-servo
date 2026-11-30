function check_carrier()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
mdl = 'x2212_6MOSFET_PMSM';
load_system(fullfile(d,[mdl '.slx']));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\carrier.txt','w','n','UTF-8');
blks = {'PWM_Carrier','Solver Configuration'};
for i=1:numel(blks)
    b = [mdl '/' blks{i}];
    try
        fprintf(fid,'[%s] mask=%s type=%s\n', blks{i}, get_param(b,'Mask'), get_param(b,'MaskType'));
        mn = get_param(b,'MaskNames'); mv = get_param(b,'MaskValues');
        for j=1:numel(mn), fprintf(fid,'   %-16s = %s\n', mn{j}, mv{j}); end
    catch e
        fprintf(fid,'%s err: %s\n', blks{i}, e.message);
        try
            p = get_param(b,'DialogParameters');
            fn = fieldnames(p);
            for j=1:numel(fn), fprintf(fid,'   %-16s = %s\n', fn{j}, get_param(b,fn{j})); end
        catch e2, fprintf(fid,'   dialog fail %s\n', e2.message); end
    end
end
fclose(fid);
