"""Prepare a project-Pages-compatible static artifact without rebuilding translations."""
from pathlib import Path
from urllib.parse import urlsplit,unquote
import shutil
from lxml import html
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'site'
assert OUT.parent==ROOT and OUT.name=='site'
OUT.mkdir(exist_ok=True)
for name in ['manual','manual_zh']:
 shutil.copytree(ROOT/'sdk'/'docs'/name,OUT/name,dirs_exist_ok=True)
(OUT/'.nojekyll').write_text('','utf-8')
(OUT/'index.html').write_text('''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AngelScript 2.39.0 中文文档</title><meta http-equiv="refresh" content="0;url=manual_zh/index.html">
</head><body><h1>AngelScript 2.39.0 中文文档</h1><p>非官方简体中文翻译。</p>
<p><a href="manual_zh/index.html">进入中文版</a> · <a href="manual/index.html">英文原文</a></p></body></html>''','utf-8')
for name in ['LICENSE','NOTICE.md']:
 shutil.copy2(ROOT/name,OUT/name)
count=0
for page in (OUT/'manual_zh').glob('*.html'):
 doc=html.fromstring(page.read_bytes())
 for el in doc.xpath('//*[@href or @src]'):
  for attr in ['href','src']:
   ref=el.get(attr)
   if not ref:continue
   u=urlsplit(ref)
   if u.scheme or u.netloc:continue
   assert not u.path.startswith('/'),(page.name,ref,'not project-relative')
   target=(page.parent/unquote(u.path)).resolve() if u.path else page.resolve()
   assert target.is_relative_to(OUT.resolve()) and target.is_file(),(page.name,ref)
 count+=1
assert count==155,count
print('Static artifact ready: 155 Chinese HTML files; English/API targets preserved.')
