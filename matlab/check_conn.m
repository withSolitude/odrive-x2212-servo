function check_conn()
src = 'E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
if ~exist(tmp,'dir'), mkdir(tmp); end
copyfile(src, fullfile(tmp,'m4.slx'));
mdl = 'm4';
load_system(fullfile(tmp,'m4.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\conn.txt','w','n','UTF-8');
h = Simulink.findBlocks(mdl);
fprintf(fid,'total blocks %d\n', numel(h));
for i=1:numel(h)
    bt = get_param(h(i),'BlockType');
    if strcmp(bt,'SimscapeBlock'), continue; end
    nm = get_param(h(i),'Name'); nm=strrep(nm,newline,' ');
    try
        ph = get_param(h(i),'PortHandles');
        outd = 0; ind = 0;
        for p=1:numel(ph.Outport)
            l = get_param(ph.Outport(p),'Line');
            if l<=0, outd = outd+1; end
        end
        for p=1:numel(ph.Inport)
            l = get_param(ph.Inport(p),'Line');
            if l<=0, ind = ind+1; end
        end
        if outd>0 || ind>0
            fprintf(fid,'  %-24s [%s] unconn in=%d out=%d\n', nm, bt, ind, outd);
        end
    catch, end
end
% 关键块参数
for nm = {'Sine_A','Sine_B','Sine_C'}
    try
        b=[mdl '/' nm{1}];
        fprintf(fid,'%s: A=%s f=%s ph=%s\n', nm{1}, get_param(b,'Amplitude'), get_param(b,'Frequency'), get_param(b,'Phase'));
    catch e, fprintf(fid,'%s missing\n', nm{1}); end
end
fclose(fid);
close_system(mdl,0);
