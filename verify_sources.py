from io_case import *
def extract(folder,init=False):
    folder=Path(folder)
    def load(name):
        return folder/name
    raw=get(load('KAG_conversion_data.csv'))
    agg=defaultdict(lambda:[0]*7)
    for r in raw[1:]:
        if not r:continue
        a=agg[(r[1],r[3],r[4],'paid' if float(r[8]) else 'zero')]
        for i,v in enumerate([1,int(r[6]),int(r[7]),float(r[8]),int(r[9]),int(r[10]),int(r[9])>int(r[7])]):a[i]+=v
    if init:
        save('ad_groups','campaign age group spend_type rows impressions clicks spent total approved more_than_clicks',[list(k)+a for k,a in agg.items()],DATA)
    assert len(agg)==len(read('ad_groups'))
    for z in read('ad_groups'):assert all(abs(float(x)-y)<1e-5 for x,y in zip(z[4:],agg[tuple(z[:4])]))
    print('PASS')
if __name__=='__main__':extract(ROOT/'raw')
