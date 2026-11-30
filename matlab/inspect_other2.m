function inspect_other2()
d = 'E:\self_project\odrive-x2212-servo\other\matlab';
out = 'D:\deepseek_work_place\pmsm_servo\data\other_report2.txt';
files = dir(fullfile(d,'*.slx'));
fid = fopen(out,'w','n','UTF-8');
for k = 1:numel(files)
    name = files(k).name;
    fprintf(fid,'\n=========== %s ===========\n', name);
    mdl = load_system(fullfile(d,name));
    h = Simulink.findBlocks(mdl);
    types = get_param(h,'BlockType');
    if ischar(types), types = {types}; end
    [u,~,ic] = unique(types);
    fprintf(fid,'distinct BlockTypes: %d\n', numel(u));
    for i=1:numel(u)
        fprintf(fid,'   %-22s x%d\n', u{i}, sum(ic==i));
    end
    % 列出带 Mask 的块（Simscape 元件）
    fprintf(fid,'-- masked blocks --\n');
    cnt=0;
    for i=1:numel(h)
        try
            if strcmp(get_param(h(i),'Mask'),'on')
                nm = get_param(h(i),'Name');
                fprintf(fid,'   %-26s [%s]\n', nm, get_param(h(i),'MaskType'));
                cnt=cnt+1;
                if cnt>30, fprintf(fid,'   ...\n'); break; end
            end
        catch, end
    end
    close_system(mdl,0);
end
fclose(fid);
