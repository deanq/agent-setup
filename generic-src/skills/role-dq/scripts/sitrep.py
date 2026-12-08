import json,sys,re,os
for path in sys.argv[1:]:
    title=None; users=[]; sends=[]; peers=set()
    for line in open(path):
        try: d=json.loads(line)
        except: continue
        if d.get('customTitle'): title=d['customTitle']
        m=d.get('message') or {}
        if d.get('type')=='user' and not d.get('isSidechain'):
            c=m.get('content')
            txt=c if isinstance(c,str) else ' '.join(x.get('text','') for x in c if isinstance(x,dict) and x.get('type')=='text') if isinstance(c,list) else ''
            if txt and not txt.startswith('<') and 'tool_result' not in txt:
                users.append(txt.strip().replace('\n',' ')[:220])
            for mm in re.findall(r'<(?:cross-session|peer|session)[^>]*from="?([^"> ]+)',json.dumps(c)): peers.add(mm)
        if d.get('type')=='assistant' and not d.get('isSidechain'):
            for x in m.get('content') or []:
                if isinstance(x,dict) and x.get('type')=='tool_use' and x.get('name')=='SendMessage':
                    sends.append(str(x['input'].get('to'))+': '+str(x['input'].get('message',''))[:150].replace('\n',' '))
    print('=== %s [%s] %s user-prompts=%d'%(title,os.path.basename(path)[:8],'',len(users)))
    for u in users[:1]: print('  FIRST:',u)
    for u in users[-4:]: print('  LAST :',u)
    for s in sends[-6:]: print('  SEND->',s)
    if peers: print('  FROM :',peers)
