from pathlib import Path
from lxml import html, etree
import json,re
ROOT=Path(__file__).resolve().parent
SRC=ROOT/'sdk/docs/manual'
WORK=ROOT/'translation_work'
OUT=ROOT/'sdk/docs/manual_zh'
NAV_ROOTS=['main_topics','doc_script']

def nav_data():
    result={}
    def load(name):
        if name in result:return
        text=(SRC/(name+'.js')).read_text('utf-8').split('=',1)[1].strip().rstrip(';')
        entries=json.loads(text);result[name]=entries
        def walk(items):
            for title,href,children in items:
                if isinstance(children,str):load(children)
                elif isinstance(children,list):walk(children)
        walk(entries)
    for root in NAV_ROOTS:load(root)
    return result

def branch_pages(root):
    nav=nav_data();result={root+'.html'}
    def walk(items):
        for title,href,children in items:
            if href:result.add(href.split('#')[0])
            if isinstance(children,str):walk(nav[children])
            elif isinstance(children,list):walk(children)
    walk(nav[root]);return sorted(result)

def pages():
    return sorted(set(branch_pages('main_topics')+branch_pages('doc_script')))

def source_doc(name):
    doc=html.fromstring((SRC/name).read_bytes())
    # Mixed-content Doxygen list/description nodes have prose before nested blocks.
    for el in doc.xpath('//dd | //li'):
        if el.text and el.text.strip() and el.xpath('./p | ./ul | ./ol | ./pre | ./div[contains(@class,"fragment")]'):
            if re.search(r'[A-Za-z]{2,}',el.text):
                span=etree.Element('span',{'class':'translation-prose'})
                span.text=el.text;el.text=None;el.insert(0,span)
        for child in list(el):
            if child.tail and re.search(r'[A-Za-z]{2,}',child.tail) and (not isinstance(child.tag,str) or child.tag=='pre' or 'fragment' in (child.get('class') or '').split()):
                span=etree.Element('span',{'class':'translation-tail'})
                span.text=child.tail;child.tail=None;child.addnext(span)
    return doc

def segments(doc):
    containers=doc.xpath('//div[contains(concat(" ",normalize-space(@class)," ")," contents ")]')
    result=[]
    def walk(el):
        if not isinstance(el.tag,str): return
        tag=el.tag.lower(); classes=el.get('class','').split()
        if tag in ('script','style','pre') or 'fragment' in classes or 'translation-tail' in classes: return
        candidates=('p','h1','h2','h3','h4','h5','h6','td','th','li','dt','dd','center')
        nested=el.xpath('.//*[self::p or self::ul or self::ol or self::table or self::dl or self::div[contains(@class,"fragment")]]')
        if (tag in candidates and not nested) or 'translation-prose' in classes:
            if ''.join(el.itertext()).strip(): result.append(el)
            return
        for child in el: walk(child)
    for container in containers: walk(container)
    # page heading is outside contents
    for el in doc.xpath('//div[@class="headertitle"]/div[@class="title"]'):
        result.insert(0,el)
    # Tail prose is appended so existing reviewed segment IDs remain stable.
    result.extend(doc.xpath('//span[@class="translation-tail"]'))
    return result

def inner(el):
    return (el.text or '')+''.join(etree.tostring(c,encoding='unicode',method='html',with_tail=True) for c in el)

def extract():
    WORK.mkdir(exist_ok=True)
    manifest=[]
    for name in pages():
        doc=source_doc(name)
        units=[{'id':i,'html':inner(el)} for i,el in enumerate(segments(doc))]
        path=WORK/(name+'.json')
        if path.exists():
            assert json.loads(path.read_text('utf-8'))==units,'Existing source extraction differs: '+name
        else:
            path.write_text(json.dumps(units,ensure_ascii=False,indent=2),'utf-8')
        manifest.append({'page':name,'units':len(units),'chars':sum(len(u['html']) for u in units)})
    (WORK/'manifest.json').write_text(json.dumps(manifest,indent=2),'utf-8')
    print(json.dumps(manifest,indent=2));print('TOTAL',len(manifest),sum(x['units'] for x in manifest),sum(x['chars'] for x in manifest))

def apply_inner(el, text):
    # Parse translated inline HTML but preserve the original outer element and its tail.
    wrapper=html.fragment_fromstring('<div>'+text+'</div>')
    for child in list(el): el.remove(child)
    el.text=wrapper.text
    for child in list(wrapper): el.append(child)

def plain(text):
    return ' '.join(html.fragment_fromstring('<div>'+text+'</div>').itertext()).strip()

def load_translations():
    data={}
    for name in pages():
        path=WORK/(name+'.zh.json')
        if not path.exists(): path=WORK/(Path(name).stem+'.zh.json')
        if not path.exists(): raise ValueError('Missing translation: '+name)
        units=json.loads(path.read_text('utf-8'))
        expected=json.loads((WORK/(name+'.json')).read_text('utf-8'))
        assert [u['id'] for u in units]==[u['id'] for u in expected],name+' IDs missing or reordered'
        data[name]=units
    return data

def make_nav(data, current):
    import html as stdhtml
    allnav=nav_data()
    labels={}
    for name,units in data.items():
        source=json.loads((WORK/(name+'.json')).read_text('utf-8'))
        for a,b in zip(source,units):
            labels[plain(a['html']).strip()]=plain(b['html']).strip()
    def contains_page(entries):
        for _,href,children in entries:
            if href.split('#')[0]==current:return True
            if isinstance(children,str):children=allnav[children]
            if children and contains_page(children):return True
        return False
    def render(entries):
        items=[]
        for title,href,children in entries:
            title=labels.get(title,title)
            if isinstance(children,str): children=allnav[children]
            mark=' class="current"' if href.split('#')[0]==current else ''
            link='<a'+mark+' href="'+stdhtml.escape(href,quote=True)+'">'+stdhtml.escape(title)+'</a>'
            if children:
                isopen=' open' if contains_page(children) or current==href.split('#')[0] else ''
                link='<details'+isopen+'><summary>'+link+'</summary>'+render(children)+'</details>'
            items.append('<li>'+link+'</li>')
        return '<ul>'+''.join(items)+'</ul>'
    roots=[['开发者手册','main_topics.html','main_topics'],['脚本语言参考','doc_script.html','doc_script'],['引擎 API 参考（英文）','../manual/topics.html',None]]
    return '<nav class="zh-nav"><a class="home" href="index.html">AngelScript 2.39.0<br>开发者与脚本语言手册</a><label for="zh-search">搜索中文正文 / API 名称</label><input id="zh-search" type="search" placeholder="输入关键字…"><div id="zh-results"></div>'+render(roots)+'</nav>'

CSS='''
:root{color-scheme:light;--ink:#1d3147;--accent:#176d85;--line:#dce4ea}
*{box-sizing:border-box}body{margin:0;background:#fff;color:var(--ink);font:16px/1.8 "Microsoft YaHei","Noto Sans SC",Arial,sans-serif}
a{color:var(--accent)}a:hover{text-decoration:underline}.zh-nav{position:fixed;left:0;top:0;bottom:0;width:300px;overflow:auto;background:#f3f6f8;border-right:1px solid var(--line);padding:22px 16px;font-size:14px;line-height:1.65}
.zh-nav .home{display:block;font-size:20px;font-weight:bold;line-height:1.6;margin-bottom:20px}.zh-nav label{display:block}.zh-nav input{width:100%;padding:8px;border:1px solid #a9bdc9;border-radius:5px;margin-bottom:12px}.zh-nav ul{list-style:none;margin:4px 0;padding-left:14px}.zh-nav>ul{padding-left:0}.zh-nav li{margin:5px 0}.zh-nav summary{cursor:pointer}.zh-nav a.current{font-weight:bold;color:#1c4258}.zh-nav #zh-results a{display:block;padding:4px;border-bottom:1px solid var(--line)}
.zh-main{margin-left:300px;padding:28px 42px 70px;max-width:1500px}.zh-banner{padding:10px 14px;margin-bottom:24px;border-left:4px solid var(--accent);background:#eef7f9;font-size:14px}.header .title{font-size:30px;font-weight:bold;border-bottom:1px solid var(--line);margin:0 0 24px;padding-bottom:12px}.contents{max-width:1080px}h1,h2,h3{color:#174a60;scroll-margin-top:20px}h1{font-size:25px}h2{font-size:22px}h3{font-size:19px}p{margin:12px 0}table{border-collapse:collapse;max-width:100%;margin:14px 0;display:block;overflow:auto}td,th{border:1px solid #c8d5de;padding:6px 10px;text-align:left}th{background:#eef3f6}.fragment,pre{background:#f3f5f7;border:1px solid var(--line);border-radius:5px;padding:12px 16px;overflow:auto;font:14px/1.6 Consolas,"Courier New",monospace;white-space:pre}.fragment .line{white-space:pre;min-height:1.6em}.fragment div{margin:0}.tt,code{font-family:Consolas,"Courier New",monospace;color:#824728}.comment{color:#41753b}.keyword,.keywordtype{color:#1552a0}.stringliteral{color:#a2462b}.memSeparator,.ttc{display:none}.section{border-left:3px solid #b7ccd7;padding-left:14px}.image{text-align:center}.zh-footer{border-top:1px solid var(--line);font-size:13px;color:#627485;margin-top:40px;padding-top:14px}#local-toc{float:right;max-width:320px;border:1px solid var(--line);padding:10px;margin:0 0 16px 20px;font-size:14px}a.anchor{scroll-margin-top:20px}
@media(max-width:850px){.zh-nav{position:relative;width:auto;max-height:420px;border-bottom:1px solid var(--line)}.zh-main{margin-left:0;padding:20px}#local-toc{float:none;max-width:none;margin:10px 0}.fragment,pre{font-size:12px}}@media print{.zh-nav,.zh-banner{display:none}.zh-main{margin:0;padding:0}.fragment,pre{white-space:pre-wrap}a{color:inherit}}
'''

SEARCH_JS='''document.addEventListener('DOMContentLoaded',function(){const q=document.getElementById('zh-search'),box=document.getElementById('zh-results');if(!q)return;q.addEventListener('input',function(){box.textContent='';let term=q.value.trim().toLowerCase();if(!term)return;let hits=ZH_SEARCH.filter(p=>p.title.toLowerCase().includes(term)||p.text.toLowerCase().includes(term)).slice(0,20);for(let p of hits){let a=document.createElement('a');a.href=p.page;a.textContent=p.title;box.appendChild(a);}if(!hits.length)box.textContent='未找到匹配内容';});});'''

def build():
    import html as stdhtml, shutil
    data=load_translations();OUT.mkdir(exist_ok=True)
    (OUT/'manual_zh.css').write_text(CSS,'utf-8')
    (OUT/'search_zh.js').write_text(SEARCH_JS,'utf-8')
    for asset in SRC.iterdir():
        if asset.is_file() and asset.suffix.lower() in ('.png','.jpg','.svg','.gif'):
            shutil.copyfile(asset,OUT/asset.name)
    search=[]
    for name,units in data.items():
        doc=source_doc(name)
        for el,unit in zip(segments(doc),units): apply_inner(el,unit['html'])
        title=plain(units[0]['html'])
        header=doc.xpath('//div[@class="header"]')[0]
        contents=doc.xpath('//div[@class="contents"]')[0]
        # References outside the user manual deliberately open the unchanged English original.
        for a in contents.xpath('.//a[@href]'):
            href=a.get('href');base=href.split('#')[0]
            if base.endswith('.html') and base not in data and not re.match(r'^[a-z]+:',href):
                a.set('href','../manual/'+href)
        body=etree.tostring(header,encoding='unicode',method='html')+etree.tostring(contents,encoding='unicode',method='html')
        search.append({'page':name,'title':title,'text':' '.join(contents.itertext())})
        banner='<div class="zh-banner">AngelScript 2.39.0 中文文档 ｜ <a href="index.html">中文总目录</a> ｜ <a href="../manual/'+name+'">英文原文</a><br>开发者手册、扩展库、示例与脚本语言参考已翻译；引擎 API 参考保持英文。代码、关键字和 API 名称保留原样。</div>'
        page='<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>AngelScript 中文手册：'+stdhtml.escape(title)+'</title><link rel="stylesheet" href="manual_zh.css"><script src="search_index_zh.js" defer></script><script src="search_zh.js" defer></script></head><body>'+make_nav(data,name)+'<main class="zh-main">'+banner+body+'<footer class="zh-footer">依据随 SDK 发布的 AngelScript 2.39.0 开发者手册与脚本语言参考翻译。技术含义如有疑义，请对照英文原文。</footer></main></body></html>'
        (OUT/name).write_text(page,'utf-8')
    (OUT/'search_index_zh.js').write_text('const ZH_SEARCH='+json.dumps(search,ensure_ascii=False)+';','utf-8')
    intro=(OUT/'main_topics.html').read_text('utf-8')
    intro=intro.replace('<div class="contents">','<div class="contents"><div class="zh-banner"><strong>中文文档总目录</strong><br><a href="main_topics.html">开发者手册（含高级主题）</a> · <a href="doc_addon.html">扩展库</a> · <a href="doc_samples.html">示例</a> · <a href="doc_script.html">脚本语言参考</a> · <a href="../manual/topics.html">引擎 API 参考（英文）</a></div>',1)
    (OUT/'index.html').write_text(intro,'utf-8')
    coverage={'developer_pages':branch_pages('main_topics'),'script_pages':branch_pages('doc_script'),'excluded':'Engine API reference remains in English by user request','pages':len(data),'segments':sum(len(x) for x in data.values())}
    (WORK/'coverage_full.json').write_text(json.dumps(coverage,ensure_ascii=False,indent=2),'utf-8')
    print('Built',len(data),'translated pages plus index in',OUT)

def validate():
    from urllib.parse import urlsplit, unquote
    data=load_translations(); issues=[];unchanged=[];count=0;codeblocks=0
    anchor_cache={}
    def target_anchors(path):
        if path not in anchor_cache:
            doc=html.fromstring(path.read_bytes())
            anchor_cache[path]={v for el in doc.xpath('//*[@id or @name]') for v in (el.get('id'),el.get('name')) if v}
        return anchor_cache[path]
    for name,units in data.items():
        before=source_doc(name)
        after=html.fromstring((OUT/name).read_bytes())
        original=json.loads((WORK/(name+'.json')).read_text('utf-8'))
        source_segments=segments(before)
        published_segments=segments(after)
        if len(source_segments)!=len(original) or len(published_segments)!=len(units):
            issues.append({'page':name,'issue':'source or published segment count differs'})
        if [inner(el) for el in source_segments]!=[unit['html'] for unit in original]:
            issues.append({'page':name,'issue':'English source differs from extracted baseline'})
        for el,unit in zip(published_segments,units):
            expected=html.fragment_fromstring('<div>'+unit['html']+'</div>')
            normalize=lambda text:' '.join(text.split())
            if normalize(''.join(el.itertext()))!=normalize(''.join(expected.itertext())):
                issues.append({'page':name,'id':unit['id'],'issue':'published translation differs from reviewed translation'})
        for a,b in zip(original,units):
            count+=1
            sa=html.fragment_fromstring('<div>'+a['html']+'</div>')
            sb=html.fragment_fromstring('<div>'+b['html']+'</div>')
            def shape(el):return [(x.tag,sorted(x.attrib.items())) for x in el.iter() if isinstance(x.tag,str)]
            if shape(sa)!=shape(sb): issues.append({'page':name,'id':a['id'],'issue':'inline markup changed'})
            inline=lambda el:[''.join(x.itertext()) for x in el.xpath('.//code | .//span[contains(concat(" ",normalize-space(@class)," ")," tt ")]')]
            if inline(sa)!=inline(sb): issues.append({'page':name,'id':a['id'],'issue':'inline code differs'})
            if a['html']==b['html'] and re.search('[A-Za-z]{3}',plain(a['html'])):
                unchanged.append({'page':name,'id':a['id'],'text':plain(a['html'])})
        sel='//div[contains(concat(" ",normalize-space(@class)," ")," fragment ")] | //pre'
        # Relocate API hyperlinks exactly as build() does; displayed code stays unchanged.
        for block in before.xpath(sel):
            for link in block.xpath('.//a[@href]'):
                href=link.get('href');base=href.split('#')[0]
                if base.endswith('.html') and base not in data and not re.match(r'^[a-z]+:',href):
                    link.set('href','../manual/'+href)
        codes_a=[etree.tostring(x,method='html',with_tail=False).replace(b'\r\n',b'\n') for x in before.xpath(sel)]
        codes_b=[etree.tostring(x,method='html',with_tail=False).replace(b'\r\n',b'\n') for x in after.xpath(sel)]
        if codes_a!=codes_b: issues.append({'page':name,'issue':'code blocks differ'})
        codeblocks+=len(codes_a)
        for el in after.xpath('//*[@href or @src]'):
            for attr in ('href','src'):
                ref=el.get(attr)
                if not ref:continue
                uri=urlsplit(ref)
                if uri.scheme or uri.netloc:continue
                target=(OUT/unquote(uri.path)).resolve() if uri.path else OUT/name
                if not target.is_file():issues.append({'page':name,'issue':'missing link target','ref':ref})
                elif uri.fragment and target.suffix=='.html':
                    if unquote(uri.fragment) not in target_anchors(target):
                        issues.append({'page':name,'issue':'missing anchor','ref':ref})
    report={'pages':len(data),'segments':count,'code_blocks_preserved':codeblocks,'issues':issues,'unchanged_segments_for_review':unchanged}
    (WORK/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),'utf-8')
    print('VALIDATION',len(data),'pages',count,'segments',codeblocks,'code blocks',len(issues),'issues',len(unchanged),'unchanged (technical entries to review)')
    for issue in issues: print(issue)
    if issues: raise SystemExit(1)

if __name__=='__main__':
    import sys
    action=sys.argv[1] if len(sys.argv)>1 else 'extract'
    {'extract':extract,'build':build,'validate':validate}[action]()
