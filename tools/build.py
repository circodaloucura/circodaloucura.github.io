import json,re,os,shutil,sys
LG=sys.argv[1] if len(sys.argv)>1 else 'pt'
def G(o,k):
    for c in ([k+'_pt',k+'_en'] if LG=='pt' else [k+'_'+LG,k+'_en']):
        v=o.get(c)
        if v not in (None,'','None'): return v
    return None
R='/home/claude/raw/';O='/home/claude/site/'
H=json.load(open(R+'data/heroes.json'));A=json.load(open(R+'data/affixes.json'));I=json.load(open(R+'data/items.json'));S=json.load(open(R+'data/souvenirs.json'));M=json.load(open(R+'data/icons_manifest.json'))
os.makedirs(O+'i',exist_ok=True)
used={}
def icon(kind,key):
    p=M.get(kind,{}).get(key)
    if not p:
        ex={'marci_grapple_throw_dc':'marci_grapple.png','techies_suicide_launch_dc':'techies_suicide.png'}.get(key)
        if not ex: return None
        os.makedirs(R+'icons/abilities',exist_ok=True); shutil.copy(R+ex,R+'icons/abilities/'+ex); shutil.copy(R+ex,O+'i/'+ex); return ex
    fn=os.path.basename(p)
    if fn not in used:
        shutil.copy(R+p,O+'i/'+fn); used[fn]=1
    return fn
def clean(h):
    if not h: return ''
    h=h.replace('\n','<br>')
    h=re.sub(r"<span class=['\"](DarkCarnivalChange|dc-change)['\"]>",'<mark>',h)
    # close marks: replace remaining </span> following mark - naive: convert all spans
    h=re.sub(r"<span[^>]*>",'<i>',h).replace('</span>','</i>')
    h=re.sub(r"<font color=['\"]#?([0-9A-Fa-f]{6})['\"]>",r'<em>',h).replace('</font>','</em>')
    h=re.sub(r"<h1>(.*?)</h1>",r'<b>\1</b><br>',h)
    h=re.sub(r'<(?!/?(b|br|mark|i|em)\b)[^>]*>','',h)
    # fix mark closing: <mark>...</i> -> </mark>
    out=[];stack=[]
    for tok in re.split(r'(<[^>]+>)',h):
        if tok in('<mark>','<i>'): stack.append(tok[1:-1]);out.append(tok)
        elif tok=='</i>':
            out.append('</'+(stack.pop() if stack else 'i')+'>')
        else: out.append(tok)
    h=''.join(out)
    h=re.sub(r'^(Em inglês|En inglés|In English):\s*(<b>)?(<em>)?[^<\n]*(</em>)?(</b>)?\.?(<br>|\s)*','',h.strip())
    h=re.sub(r'(<br>\s*)*(Em inglês|En inglés|In English):\s*<b>(<em>)?[^<]*(</em>)?</b>\.?','',h)
    h=re.sub(r'(^|<br>)\s*((?:Passive|Active|Pasiva|Activa|Pasivo|Activo|Toggle|Alternar)\s*:[^<]*?)(?=<br>|$)',r'\1<b>\2</b>',h)
    h=re.sub(r'(<br>\s*){3,}','<br><br>',h)
    return h.strip()
def sub(s,vals):
    def f(m):
        v=vals.get(m.group(1));v=v.get('value') if isinstance(v,dict) else v
        return str(v) if v is not None else '?'
    return re.sub(r'\{s:(\w+)\}',f,s or '')
attr={'DOTA_ATTRIBUTE_STRENGTH':'str','DOTA_ATTRIBUTE_AGILITY':'agi','DOTA_ATTRIBUTE_INTELLECT':'int','DOTA_ATTRIBUTE_ALL':'uni'}
IM={i['id']:i for i in I}; SM={s['id']:s for s in S}
items_out={}
def additem(iid,depth=0):
    if iid in items_out or iid not in IM: return
    it=IM[iid]; rec=it.get('recipe') or None
    items_out[iid]={'n':G(it,'name') or it['name_en'],'en':it['name_en'],'c':it['category'],'cost':it.get('cost'),'ic':icon('items',iid),
      'd':clean(it.get('description_html_'+LG) or (it.get('description_'+LG) or G(it,'description') or '').replace('\n','<br>')),
      'r':({'cost':rec.get('recipe_cost'),'v':rec.get('variants')} if rec else None),'used':it.get('used_in') or [], 'h':it.get('heroes') or []}
    if rec:
        for v in rec.get('variants') or []:
            for c in v: additem(c,depth+1)
for i in I: additem(i['id'])
heroes=[]
for h in H:
    ab=[];tal=[]
    for a in h['abilities']:
        if a['is_talent']:
            tv=None
            for b2 in h['abilities']:
                for k,v in (b2.get('values') or {}).items():
                    if isinstance(v,dict) and a['id'] in v: tv=str(v[a['id']]).lstrip('+-').replace('x','')
            vals=dict(a.get('values') or {})
            n=sub(G(a,'name') or a.get('name_en'),vals)
            if tv: n=n.replace('?',tv,1)
            tal.append(n);continue
        st=[]
        for s0 in (a.get('stats') or []):
            l=G(s0,'label') or s0.get('label_en') or ''
            dc=bool(s0.get('is_dc_change')) or 'DarkCarnivalChange' in l or 'dc-change' in l
            l=re.sub(r'<[^>]+>','',l).strip().rstrip(':').strip()
            st.append({'l':l,'v':s0['value'],'dc':dc})
        ab.append({'id':a['id'],'n':G(a,'name') or a['name_en'],'en':a['name_en'],'ic':icon('abilities',a['id']),'dc':a['is_dc_override'],'inn':a['is_innate'],
           'd':clean(G(a,'description_html')),'note':G(a,'note'),'cd':a.get('cooldown'),'mc':a.get('mana_cost'),'st':st,
           'sc':clean(G(a,'scepter_html') or ''),'sh':clean(G(a,'shard_html') or ''),'dmg':(a.get('damage_type') or '').replace('DAMAGE_TYPE_','')})
    affs=[]
    for x in A:
        if x['target_hero']!=h['id'] or x['source']!='ability_or_item': continue
        affs.append({'t':G(x,'target_name') or x.get('target_name_en'),'tid':x['target_id'],'p':x['pool'],
          's':[{'l':re.sub(r'<[^>]+>','',G(s,'stat_label') or s.get('stat_label_en') or '').strip().rstrip(':'),'t':s.get('tiers'),'pct':s.get('is_pct'),'neg':s.get('is_penalty')} for s in x['stats']]})
    def sv(sid,kind):
        s=SM.get(sid)
        if not s: return None
        return {'id':sid,'n':G(s,'name') or s['name_en'],'en':s['name_en'],'ic':icon('souvenirs',sid),'cost':s.get('cost'),'k':kind,
            'd':clean(s.get('description_html_'+LG) or (s.get('description_'+LG) or s.get('description_en') or '').replace('\n','<br>')),
            'na':len([x for x in A if x['target_id']==sid])}
    sous=[x for x in [sv(s,'core') for s in h['pools']['souvenirs']]+[sv(s,'flex') for s in h['pools']['flex_souvenirs']] if x]
    b=h['base_stats']
    heroes.append({'id':h['short_name'],'n':G(h,'name') or h['name_en'],'a':attr[h['primary_attribute']],'ic':icon('heroes',h['id']),
      'starter':h.get('is_starter'),'cogs':h.get('unlock_cost_cogs'),'ch2':h.get('requires_chapter_2'),
      'b':{k:b.get(k) for k in ['hp','mana','armor','damage_min','damage_max','move_speed','attack_range','is_ranged','str','str_gain','agi','agi_gain','int','int_gain']},
      'ab':ab,'tal':tal,'aff':affs,'sou':sous,'ant':h['pools']['antiques'],'items':h['pools']['items']})
heroes.sort(key=lambda x:(['str','agi','int','uni'].index(x['a']),x['n'].lower()))
json.dump({'heroes':heroes,'items':items_out},open(O+'data.'+LG+'.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(heroes),len(items_out),len(used),os.path.getsize(O+'data.'+LG+'.json'))
miss=[a['id'] for h in heroes for a in h['ab'] if not a['ic']];print('miss',miss)
