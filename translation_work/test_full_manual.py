"""Offline publication acceptance tests; no browser visual test implied."""
from pathlib import Path
import json,re,sys
from urllib.parse import urlsplit,unquote
from lxml import html
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import translate_manual as t
issues=[];data=t.load_translations();expected=set(t.pages())
assert len(t.branch_pages('main_topics'))==98
assert len(t.branch_pages('doc_script'))==56
index=json.loads((t.OUT/'search_index_zh.js').read_text('utf-8').removeprefix('const ZH_SEARCH=').removesuffix(';'))
assert {p['page'] for p in index}==expected
assert len(index)==154
for term in ['注册','上下文','垃圾回收','反射','序列化','JIT','扩展库','句柄','foreach']:
 assert any(term in p['title']+p['text'] for p in index),term
for p in index:
 doc=html.fromstring((t.OUT/p['page']).read_bytes());contents=doc.xpath('//div[@class="contents"]')[0]
 assert ' '.join(p['text'].split())==' '.join(' '.join(contents.itertext()).split()),p['page']
home=html.fromstring((t.OUT/'index.html').read_bytes())
links=[a.get('href').split('#')[0] for a in home.xpath('//nav//a[@href]')]
assert expected.issubset(set(links)),expected-set(links)
for n in ['index.html']+t.pages():
 d=html.fromstring((t.OUT/n).read_bytes())
 for a in d.xpath('//*[@href or @src]'):
  for key in ['href','src']:
   value=a.get(key)
   if not value:continue
   u=urlsplit(value)
   if u.scheme or u.netloc:continue
   dest=(t.OUT/unquote(u.path)).resolve() if u.path else t.OUT/n
   assert dest.is_file(),(n,value)
for n in t.pages():
 doc=t.source_doc(n);covered={el for s in t.segments(doc) for el in s.iter()}
 for c in doc.xpath('//div[@class="contents"]'):
  for el in c.iter():
   if not isinstance(el.tag,str):continue
   for text,owner in [(el.text,el),(el.tail,el.getparent())]:
    if not text or not re.search('[A-Za-z]{2,}',text) or owner in covered:continue
    if any(x.tag in ('pre','script','style') or 'fragment' in (x.get('class') or '').split() for x in [owner]+list(owner.iterancestors())):continue
    issues.append([n,'unextracted prose',text])
assert not issues,issues
assert '.ttc{display:none}' in (t.OUT/'manual_zh.css').read_text('utf-8')
for n in expected:
 assert '\ufffd' not in (t.OUT/n).read_text('utf-8'),n
report={'developer_pages':98,'script_pages':56,'total_pages':154,'search_entries':154,'all_pages_in_navigation':True,'search_matches_published_text':True,'unextracted_prose':issues,'homepage_local_targets_valid':True,'tooltip_metadata_hidden':True,'replacement_characters':0,'visual_browser_test':False}
(t.WORK/'acceptance_full.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
print(json.dumps(report,ensure_ascii=False))
