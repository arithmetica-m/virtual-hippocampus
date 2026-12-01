# Independent recalculation from saved results (does not use analyse()); extra parts are NOT scored.
import json, statistics as st
R={}
for l in open('results/rested_progress.jsonl',encoding='utf-8'):
    if l.strip():
        d=json.loads(l); s,g,x,on=d['task']; R[(s,g,x,bool(on))]=d['r']
S=range(121,133); L=[.1,.3,.5,.7,.9]
P=[k for k in {k[1:] for k in R} if k[0]=='placebo']; lv=P[0][1]
T=lambda s,g,x,on,f,t='none':R[(s,g,x,on)]['tests'][t][f]
def m(a): a=list(a); return st.mean(a), st.stdev(a)/len(a)**.5
def f(v): return f"{v[0]:+.3f}±{v[1]:.3f}"
pg={s:T(s,'placebo',lv,True,'own2')-T(s,'placebo',lv,False,'own2') for s in S}
print('placebo gain',f(m(pg.values())),'list1 on',f(m(T(s,'placebo',lv,True,'own1') for s in S)),'off',f(m(T(s,'placebo',lv,False,'own1') for s in S)))
print('placebo list2 on',f(m(T(s,'placebo',lv,True,'own2') for s in S)),'right1 on',f(m(T(s,'placebo',lv,True,'right1') for s in S)),'right2 on/off',f(m(T(s,'placebo',lv,True,'right2') for s in S)),f(m(T(s,'placebo',lv,False,'right2') for s in S)))
for g in ('scopolamine','ketamine'):
    q1=q2=q3=0
    print(g)
    for x in L:
        dg=m((T(s,g,x,True,'own2')-T(s,g,x,False,'own2'))-pg[s] for s in S)
        own=m(T(s,g,x,True,'own2')-T(s,g,x,False,'own2') for s in S)
        l1=m(T(s,g,x,True,'own1')-T(s,'placebo',lv,True,'own1') for s in S)
        nl=m(T(s,g,x,True,'own1')-T(s,'placebo',lv,False,'own1') for s in S)
        lk=[m(T(s,g,x,False,k)-T(s,'placebo',lv,False,k) for s in S) for k in('own1','own2')]
        clean=all(abs(a)+2*b<=.02 for a,b in lk)
        r=m(T(s,'placebo',lv,True,'own1',f'{g}@{x}')-T(s,'placebo',lv,True,'own1') for s in S)
        neg=sum(T(s,'placebo',lv,True,'own1',f'{g}@{x}')<T(s,'placebo',lv,True,'own1') for s in S)
        a=clean and dg[0]<-2*dg[1]; q1+=a; q2+=a and l1[0]-2*l1[1]>=-.05; q3+=r[0]<-2*r[1]
        dn=st.mean(abs(R[(s,g,x,True)]['down']) for s in S)/st.mean(abs(R[(s,'placebo',lv,True)]['down']) for s in S)
        print(f"  {x}: gain change {f(dg)}, own gain {f(own)}, list1 vs placebo {f(l1)}, list1 vs no-list-2-learning {f(nl)}, weakening {dn:.2f}x, recall list1 {f(r)} ({neg}/12 circuits lower)")
    print('  levels counted q1,q2,q3:',q1,q2,q3)
