function trace_gate()
mdl = 'm6';
tmp = 'D:\deepseek_work_place\pmsm_servo\_tmpmodel';
copyfile('E:\self_project\odrive-x2212-servo\other\matlab\x2212_6MOSFET_PMSM.slx', fullfile(tmp,'m6.slx'));
load_system(fullfile(tmp,'m6.slx'));
fid = fopen('D:\deepseek_work_place\pmsm_servo\data\gate.txt','w','n','UTF-8');
h = Simulink.findBlocks(mdl);
for i=1:numel(h)
    bt = get_param(h(i),'BlockType');
    if ~any(strcmp(bt,{'Simulink-PS Converter','Gain','Logic','RelationalOperator'}))
        continue;
    end
    nm = get_param(h(i),'Name'); nm = strrep(nm,newline,' ');
    ph = get_param(h(i),'PortHandles');
    s = '-'; d = '-';
    if ~isempty(ph.Inport)
        l = get_param(ph.Inport(1),'Line');
        if l>0
            sp = get_param(l,'SrcPortHandle');
            s = get_param(get_param(sp,'Parent'),'Name');
        end
    end
    if ~isempty(ph.Outport)
        l = get_param(ph.Outport(1),'Line');
        if l>0
            dp = get_param(l,'DstPortHandle');
            if dp(1)>0, d = get_param(get_param(dp(1),'Parent'),'Name'); end
        end
    end
    fprintf(fid,'%-22s [%-22s] %s -> %s\n', nm, bt, s, d);
end
fclose(fid);
close_system(mdl,0);
