function find_machine()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\machine.txt','w','n','UTF-8');
files = dir(fullfile(d,'*.slx'));
for k=1:numel(files)
    nm = files(k).name;
    fprintf(fid,'\n==== %s ====\n', nm);
    mdl = load_system(fullfile(d,nm));
    h = Simulink.findBlocks(mdl);
    for i=1:numel(h)
        try
            n = get_param(h(i),'Name'); n = strrep(n,newline,' ');
            mt = '';
            try, mt = get_param(h(i),'MaskType'); catch, end
            mt = strrep(mt,newline,' ');
            hit = ~isempty(strfind(lower(n),'pmsm')) || ~isempty(strfind(lower(n),'machine')) || ...
                  ~isempty(strfind(lower(n),'synchronous')) || ~isempty(strfind(lower(mt),'machine')) || ...
                  ~isempty(strfind(lower(mt),'pmsm')) || ~isempty(strfind(lower(mt),'synchronous'));
            if hit
                fprintf(fid,'  [%s]  masktype=[%s]\n', n, mt);
                try
                    mn = get_param(h(i),'MaskNames'); mv = get_param(h(i),'MaskValues');
                    for j=1:numel(mn)
                        fprintf(fid,'       %-24s = %s\n', mn{j}, mv{j});
                    end
                catch e, fprintf(fid,'       (no mask params: %s)\n', e.message); end
            end
        catch, end
    end
    close_system(mdl,0);
end
fclose(fid);
