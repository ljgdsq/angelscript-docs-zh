"""Pre-publication invariants and residual-English audit, without touching HTML."""
from pathlib import Path
import sys,json,re
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import translate_manual as t
from lxml import html
issues=[];unchanged=[];missing=[];done=0;segs=0
for name in t.branch_pages('main_topics'):
 p=t.WORK/(name+'.zh.json')
 if not p.exists():missing.append(name);continue
 src=json.loads((t.WORK/(name+'.json')).read_text('utf-8'));dst=json.loads(p.read_text('utf-8'));done+=1;segs+=len(dst)
 if [x['id'] for x in src]!=[x['id'] for x in dst]:issues.append([name,'IDs'])
 for a,b in zip(src,dst):
  sa=html.fragment_fromstring('<div>'+a['html']+'</div>');sb=html.fragment_fromstring('<div>'+b['html']+'</div>')
  shape=lambda el:[(x.tag,sorted(x.attrib.items())) for x in el.iter() if isinstance(x.tag,str)]
  if shape(sa)!=shape(sb):issues.append([name,a['id'],'markup'])
  code=lambda el:[''.join(x.itertext()) for x in el.xpath('.//code | .//span[contains(concat(" ",normalize-space(@class)," ")," tt ")]')]
  if code(sa)!=code(sb):issues.append([name,a['id'],'code'])
  if t.plain(a['html']).strip()==t.plain(b['html']).strip() and re.search('[A-Za-z]{3}',t.plain(a['html'])):unchanged.append([name,a['id'],t.plain(a['html'])])
r={'translated_pages':done,'segments':segs,'missing_pages':missing,'issues':issues,'unchanged':unchanged}
(t.WORK/'developer_preflight.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),'utf-8')
print('TRANSLATED',done,'SEGMENTS',segs,'MISSING',len(missing),'ISSUES',len(issues),'UNCHANGED',len(unchanged))
for i in issues:print(i)
if issues:raise SystemExit(1)
