function inspect_other3()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\other_report3.txt';
files = {'x2212_6MOSFET_PMSM.slx','x2212_6MOSFET_StaticTest.slx'};
fid = fopen(out,'w','n','UTF-8');
for k = 1:numel(files)
    name = files{k};
    fprintf(fid,'\n=========== %s ===========\n', name);
    mdl = load_system(fullfile(d,name));
    h = Simulink.findBlocks(mdl);
    for i=1:numel(h)
        bt = get_param(h(i),'BlockType');
        nm = get_param(h(i),'Name');
        nm = strrep(nm, newline, ' ');
        try
            if strcmp(bt,'SimscapeBlock')
                mn = get_param(h(i),'MaskNames');
                mv = get_param(h(i),'MaskValues');
                fprintf(fid,'[%s]\n', nm);
                for j=1:numel(mn)
                    fprintf(fid,'    %-18s = %s\n', mn{j}, mv{j});
                end
            elseif strcmp(bt,'TransportDelay')
                fprintf(fid,'[%s] TransportDelay = %s\n', nm, get_param(h(i),'DelayTime'));
            elseif strcmp(bt,'Sin')
                fprintf(fid,'[%s] Sin A=%s w=%s phase=%s\n', nm, get_param(h(i),'Amplitude'), ...
                    get_param(h(i),'Frequency'), get_param(h(i),'Phase'));
            end
        catch e
            fprintf(fid,'  ERR %s: %s\n', nm, e.message);
        end
    end
    close_system(mdl,0);
end
fclose(fid);
