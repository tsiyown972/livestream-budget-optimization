from io_case import *
def run():
    groups=read('ad_groups');audit=[];detail=[]
    for cid in sorted(set(t[0] for t in groups)):
        rows=[t for t in groups if t[0]==cid]
        paid=[t for t in rows if t[3]=='paid'];zero=[t for t in rows if t[3]=='zero']
        def tot(a,k):return sum(float(r[k]) for r in a)
        spend=tot(rows,7)
        audit.append([cid,int(tot(rows,4)),int(tot(rows,10)),int(tot(zero,4)),int(tot(zero,9)),round(spend,2),int(tot(rows,9)),round(spend/tot(rows,9),2),round(spend/tot(paid,9),2)])
        for t in paid:detail.append([cid,*t[1:3],t[4],t[8],t[9],*[round(float(t[7])/int(x),2) if int(x) else '' for x in t[8:10]]])
    save('03_广告数据核对','活动 记录数 转化多于点击的行数 无花费行数 无花费的有效转化 消耗 有效转化数 全部平均成本 付费平均成本',audit)
    save('03_付费广告分组','活动 年龄组 组别 行数 总转化 有效转化 总转化成本 有效转化成本',detail)
    rows=read('rooms');names=[r[0] for r in rows];raw=[list(map(int,r[1:])) for r in rows]
    assert len(set(names))==len(rows)==4 and all(all(a>=b>=0 for a,b in zip(t[:5],t[1:6])) and t[6]>0 for t in raw)
    base=sum(t[5] for t in raw)/sum(t[3] for t in raw)
    def forecast(i,b,e):
        _,_,_,v,_,o,m,_=raw[i]
        return v*(o+30*base)/(v+30)*(b/m)**e
    feasible=[]
    for p in product(*(range(6000,min(18000,t[7])+1,500) for t in raw[:3])):
        last=40000-sum(p)
        if 6000<=last<=min(18000,raw[3][7]):feasible.append(p+(last,))
    assert (10000,)*4 in feasible,'预算或承接上限与基准不符'
    tests=[];maxgap=[0.]*len(feasible);total=[0.]*len(feasible)
    for e,weak,shock in product([.45,.7,.95],[-1,0,1,2,3],[.25,.50]):
        if weak==-1 and shock==.50:continue
        score={(i,m):forecast(i,m,e)*(1-shock if weak==i else 1) for i in range(4) for m in range(6000,18001,500)}
        values=[sum(score[i,m] for i,m in enumerate(p)) for p in feasible]
        best=max(values)
        for i,v in enumerate(values):
            total[i]+=v
            maxgap[i]=max(maxgap[i],best-v)
        tests.append((e,weak,shock,best,values))
    robust=min(range(len(feasible)),key=lambda i:(maxgap[i],-total[i]))
    normal=next(s[4] for s in tests if s[:2]==(.7,-1))
    indices=[feasible.index((10000,)*4),normal.index(max(normal)),robust]
    report=[];compare=[]
    for j,i in enumerate(indices):
        p=feasible[i]
        assert sum(p)==40000 and all(p[k]<=raw[k][-1] for k in range(4))
        compare.append([['均分','常规方案','稳健方案'][j],*p,round(normal[i],3),round(maxgap[i],3),round(min(s[4][i] for s in tests),3),round((normal[i]*7500-40000)/40000,4)])
    for e,weak,shock,best,values in tests:
        report.append([e,names[weak] if weak>=0 else '无',shock if weak>=0 else 0,round(best,3),*[round(values[i],3) for i in indices]])
    save('03_预算分配','策略 '+' '.join(names)+' 正常时预计锁单 与最佳方案的最大差距 最低锁单 预计净回报率',compare)
    save('03_投放方案对比','预算影响系数 受影响直播间 转化下降比例 该情况下最高锁单 均分 常规方案 稳健',report)
    save('03_全部预算方案',' '.join(names)+' 正常时预计锁单 与最佳方案的最大差距',[[*p,round(normal[i],5),round(maxgap[i],5)] for i,p in enumerate(feasible)])
    return [sum(t[1] for t in audit),sum(t[2] for t in audit),len(feasible),len(tests),compare[2][6]]
if __name__=='__main__':print(run())
