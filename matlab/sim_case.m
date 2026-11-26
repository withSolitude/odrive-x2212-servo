function Y = sim_case(P, simin, Tstop, cog_x, cog_y, Tff)
%SIM_CASE  按给定输入运行 x2212_servo.slx，返回信号结构体
in = Simulink.SimulationInput('x2212_servo');
in = in.setVariable('simin', simin);
if nargin>3 && ~isempty(cog_x)
    in = in.setVariable('cog_x', cog_x);
    in = in.setVariable('cog_y', cog_y);
end
if nargin>5 && ~isempty(Tff), in = in.setVariable('Tff', Tff); end
in = in.setModelParameter('StopTime', sprintf('%.6g',Tstop), ...
    'SolverType','Fixed-step','Solver','ode4','FixedStep',sprintf('%.6g',P.Ts_sim));
so = sim(in);
y = so.get('y'); M = y.signals.values; t = y.time;
Y.t = t; Y.theta_ref = M(:,1); Y.theta = M(:,2); Y.theta_hat = M(:,3);
Y.w_ref = M(:,4); Y.w_hat = M(:,5); Y.id = M(:,6); Y.iq = M(:,7);
Y.vd = M(:,8); Y.vq = M(:,9); Y.Te = M(:,10); Y.Tload = M(:,11);
Y.iq_ref = M(:,12); Y.m = M(:,13);
end
