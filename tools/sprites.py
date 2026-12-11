import json,os
from PIL import Image
R='/home/claude/raw/icons/';O='/home/claude/site/'
LS=['pt','en','es']
DS={l:json.load(open(O+f'data.{l}.json')) for l in LS}
groups={'q':[],'it':[],'h':[]};seen={}
def reg(fn,kind):
    if not fn: return None
    if fn in seen: return seen[fn]
    g=groups[kind]; g.append(fn); seen[fn]=f'{kind}{len(g)-1}'; return seen[fn]
src={}
for k in ['abilities','items','souvenirs','heroes']:
    for f in os.listdir(R+k): src[f]=R+k+'/'+f
for l,D in DS.items():
    for h in D['heroes']:
        h['ic']=reg(h['ic'],'h')
        for a in h['ab']: a['ic']=reg(a['ic'],'q')
        for s in h['sou']: s['ic']=reg(s['ic'],'q')
    for i in D['items'].values(): i['ic']=reg(i['ic'],'it')
cfg={'q':(96,96,20),'it':(88,64,20),'h':(128,72,8)};meta={}
for k,fns in groups.items():
    w,h,cols=cfg[k];rows=(len(fns)+cols-1)//cols
    sheet=Image.new('RGBA',(w*cols,h*rows),(0,0,0,0))
    for n,fn in enumerate(fns):
        im=Image.open(src[fn]).convert('RGBA');im.thumbnail((w,h),Image.LANCZOS)
        sheet.paste(im,((n%cols)*w+(w-im.width)//2,(n//cols)*h+(h-im.height)//2))
    sheet.save(O+f'sp_{k}.webp','WEBP',quality=88,method=6);meta[k]=[w,h,cols,rows]
for l,D in DS.items():
    D['sp']=meta;json.dump(D,open(O+f'data.{l}.json','w'),ensure_ascii=False,separators=(',',':'))
    print(l,os.path.getsize(O+f'data.{l}.json'))
