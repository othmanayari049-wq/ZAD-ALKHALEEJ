% Independent reduced G3 fixture, MATLAB Optimization Toolbox (linprog).
% Do not import Python results or matrices. Variables [transfer, fulfilled, settlement].
% Transfer day 1, arrival day 2. Old batch 2 kg expires after day 1,
% own demand 1 kg, leaving 1 kg disposal. Donor only dispatches long-life stock.
% Recipient has 6 kg demand, penalty 10 QAR/kg, sender pays 1 QAR/kg.
% Settlement b paid by B to A: b>=x, b<=10*q; zero sum implicit.
clear; clc;
opt=optimoptions('linprog','Display','none');
C={ 'eligible',2,15,5,100,2,true,6.5; ...
    'same_day',2,15,5,100,1,true,60.5; ...
    'reserve',2,8,5,100,2,true,33.5; ...
    'short_life',12,0,5,100,2,true,65.5; ...
    'zero_settlement',2,15,5,0,2,true,60.5; ...
    'disabled_right',2,15,5,100,2,false,60.5};
for j=1:size(C,1)
    old=C{j,2}; long=C{j,3}; reserve=C{j,4}; cap=C{j,5}; due=C{j,6}; right=C{j,7};
    lim=min([6,max(0,long-reserve),long])*double(right && due==2);
    fixed=60+0.5*max(old-1,0);
    % q<=x; x<=b (donor rationality); b<=10*q (recipient rationality)
    A=[-1 1 0; 1 0 -1; 0 -10 1]; b=zeros(3,1);
    [x,v,flag]=linprog([1;-10;0],A,b,[],[],zeros(3,1),[lim;6;cap],opt);
    assert(flag==1 && abs(fixed+v-C{j,8})<1e-7 && all(A*x<=b+1e-7));
    fprintf('%s: %.6f QAR, transfer %.6f, settlement %.6f\n',C{j,1},fixed+v,x(1),x(3));
end
% Exact weighted fractional-tail example: 95% loss 1; 5% loss 11.
L=[1;11]; p=[.95;.05]; alpha=.9;
% eta unrestricted, u>=0, eta+u>=loss
[~,v,flag]=linprog([1;p/(1-alpha)],[-ones(2,1),-eye(2)],-L,[],[],[-Inf;0;0],[],opt);
assert(flag==1 && abs(v-6)<1e-8);fprintf('Weighted CVaR90: %.6f\n',v);
fprintf('7 independent MATLAB checks passed.\n');
