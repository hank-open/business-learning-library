#!/usr/bin/env python3
"""Package only the three authorized learning publications for GitHub Pages.

Usage: python tools/build_site.py --source-root /path/to/500company
Dependencies for rebuilding: beautifulsoup4, markdown.
Publishing and CI validation do not require a translation service or credentials.
"""
from __future__ import annotations
import argparse
from datetime import datetime
import html
import json
from pathlib import Path
import re
import shutil

from bs4 import BeautifulSoup
import markdown

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'
PUBLIC.mkdir(exist_ok=True)
REPO_URL='https://github.com/hank-open/business-learning-library'
SITE_URL='https://hank-open.github.io/business-learning-library/'
BOOKS=[
    {'id':'business','folder':'openstax-introduction-business-zh','stem':'商业导论',
     'title':'商业导论','subtitle':'Introduction to Business · 第一版',
     'description':'从客户、产品和运营，到组织、营销与财务，建立理解一门生意的全景。',
     'scope':'17章 · 附录、索引与参考文献','authors':'Lawrence J. Gitman、Carl McDaniel、Amit Shah、Monique Reece、Linda Koffel、Bethann Talsma、James C. Hyatt',
     'year':'2018','license':'CC BY 4.0','license_url':'https://creativecommons.org/licenses/by/4.0/',
     'first':1,'priority':[1,6,10,11,14]},
    {'id':'economics','folder':'openstax-principles-economics-3e-zh','stem':'经济学原理第3版',
     'title':'经济学原理','subtitle':'Principles of Economics 3e · 第三版',
     'description':'理解供需、弹性、企业成本与市场结构，再把视角扩展到宏观经济与政策。',
     'scope':'34章 · 5个附录、自测题答案与索引','authors':'Steven A. Greenlaw、David Shapiro、Daniel MacDonald',
     'year':'2022','license':'CC BY-NC-SA 4.0','license_url':'https://creativecommons.org/licenses/by-nc-sa/4.0/',
     'first':1,'priority':[3,5,7,8,9,10]},
    {'id':'accounting','folder':'mit-15-501-accounting-zh','stem':'MIT财务与管理会计',
     'title':'财务与管理会计导论','subtitle':'MIT 15.501 · 2004年春季课程',
     'description':'从报表使用者的角度，学习资产负债表、利润表、现金流量表与成本会计。',
     'scope':'54份公开PDF · 725页及课程说明','authors':'Sugata Roychowdhury；Massachusetts Institute of Technology / MIT OpenCourseWare',
     'year':'2004','license':'CC BY-NC-SA 4.0','license_url':'https://creativecommons.org/licenses/by-nc-sa/4.0/',
     'first':7,'priority':[7,8,9,10,11,12,15,16]},
]

CSS='''
:root{color-scheme:light dark;--bg:#f5f7f5;--surface:#fff;--ink:#172b24;--muted:#586b61;--line:#d9e3dc;--accent:#1b684b;--soft:#e9f2ec}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:1rem}body{margin:0;background:var(--bg);color:var(--ink);font:1rem/1.8 -apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
a{color:var(--accent);text-underline-offset:.2em;overflow-wrap:anywhere}a:focus-visible{outline:3px solid var(--accent);outline-offset:4px}.wrap{max-width:1120px;margin:auto;padding:0 28px}
.site-header{border-bottom:1px solid var(--line);background:var(--surface)}.header-inner{min-height:76px;display:flex;align-items:center;justify-content:space-between;gap:24px}.brand{font-weight:650;font-size:1.12rem;text-decoration:none;color:var(--ink)}.main-nav{display:flex;gap:24px;flex-wrap:wrap}.main-nav a{color:var(--muted);text-decoration:none}
.intro{padding:64px 0 36px}.eyebrow{color:var(--accent);margin:0 0 10px;font-size:.93rem;font-weight:600}h1{font-size:clamp(2rem,4.5vw,3.4rem);letter-spacing:-.03em;line-height:1.25;margin:0 0 22px}h2{font-size:1.6rem;line-height:1.4;margin:0 0 18px}h3{font-size:1.23rem;line-height:1.45;margin:0 0 12px}.lead{font-size:1.15rem;color:var(--muted);max-width:750px;margin:0}.muted{color:var(--muted)}.small{font-size:.92rem}.section{padding:24px 0 48px}
.shelf{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:22px}.book-card{background:var(--surface);border:1px solid var(--line);padding:28px;display:flex;flex-direction:column;min-width:0}.book-card h2{font-size:1.5rem}.book-card .subtitle{font-size:.9rem;color:var(--muted);margin:0 0 26px}.book-card .desc{margin:0 0 20px;flex:1}.scope{font-size:.9rem;color:var(--muted);margin:0 0 22px}.actions{display:flex;gap:14px;align-items:center;flex-wrap:wrap}.button{display:inline-block;background:var(--accent);color:#fff;padding:10px 18px;text-decoration:none;border:1px solid var(--accent);font-weight:500}.button.secondary{background:transparent;color:var(--accent)}.card-download{font-size:.91rem}.license-label{font-size:.86rem;color:var(--muted);margin:18px 0 0}
.route-grid{display:grid;grid-template-columns:1fr 1fr;gap:30px}.route{padding:28px;background:var(--soft)}.route ol{padding-left:1.3em;margin:0}.route li{margin:.5em 0}.notice{border-left:3px solid var(--accent);padding:14px 20px;margin:20px 0;background:var(--soft)}.site-footer{border-top:1px solid var(--line);padding:28px 0 36px;font-size:.92rem;color:var(--muted)}.site-footer p{margin:.5em 0}
.book-intro{display:grid;grid-template-columns:1fr auto;gap:36px;align-items:start}.book-intro h1{font-size:clamp(1.9rem,4vw,2.75rem)}.book-downloads{display:flex;flex-direction:column;gap:12px;min-width:175px}.toc-list{list-style:none;padding:0;margin:0;border-top:1px solid var(--line)}.toc-list li{border-bottom:1px solid var(--line);margin:0}.toc-list a{display:flex;justify-content:space-between;align-items:center;gap:16px;padding:14px 0;text-decoration:none;color:var(--ink)}.toc-list a:hover{color:var(--accent)}.page-count{white-space:nowrap;color:var(--muted);font-size:.9rem}.priority{display:inline-block;font-size:.85rem;color:var(--accent);margin-left:12px}.toc-group{margin:28px 0 40px}.prose{max-width:860px;padding-bottom:64px}.prose h2{margin-top:38px}.prose h3{margin-top:28px}.prose table{border-collapse:collapse;width:100%;display:block;overflow-x:auto;font-size:.95rem}.prose th,.prose td{border:1px solid var(--line);padding:12px;min-width:100px;vertical-align:top}.prose th{background:var(--soft)}.prose li{margin:.5em 0}.prose img{max-width:100%}.breadcrumb{color:var(--muted);margin:24px 0 0;font-size:.93rem}.stats-line{color:var(--muted);margin-top:20px}.resource-links{display:flex;flex-wrap:wrap;gap:16px;margin-top:20px}
@media(max-width:900px){.shelf{grid-template-columns:1fr}.book-card{padding:24px}.book-card .subtitle{margin-bottom:16px}.route-grid{grid-template-columns:1fr}.intro{padding-top:40px}.book-intro{grid-template-columns:1fr}.book-downloads{flex-direction:row;flex-wrap:wrap}.header-inner{padding-top:16px;padding-bottom:16px;min-height:0;flex-wrap:wrap}.main-nav{gap:18px}}
@media(max-width:480px){.wrap{padding:0 18px}.main-nav{gap:16px;font-size:.94rem}.book-card{padding:22px}.intro{padding-bottom:24px}.route{padding:22px}.toc-list a{align-items:flex-start}.page-count{padding-top:3px}.button{padding:10px 16px}}
@media(prefers-color-scheme:dark){:root{--bg:#151d19;--surface:#1b2720;--ink:#e4eee7;--muted:#b0c0b5;--line:#34493c;--accent:#99d4b1;--soft:#22392b}.button{color:#102116}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
'''

READER_NAV_CSS='''
.library-nav{max-width:900px;margin:0 auto;padding:16px 28px;display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;border-bottom:1px solid var(--line);font-size:16px;line-height:1.6}.library-nav .library-links{display:flex;gap:18px;flex-wrap:wrap}.library-nav a{white-space:normal}.library-nav.bottom{border-bottom:0;border-top:1px solid var(--line);margin-top:32px}@media(max-width:600px){.library-nav{padding:14px 18px;align-items:flex-start}.library-nav .library-links{gap:12px}}@media print{.library-nav{display:none}}
'''

def esc(value):return html.escape(str(value),quote=True)
def size_label(n):return f'{n/1024/1024:.1f} MB'
def header(prefix=''):
    return f'<header class="site-header"><div class="wrap header-inner"><a class="brand" href="{prefix}index.html">商业学习书架</a><nav class="main-nav" aria-label="主导航"><a href="{prefix}index.html">书架</a><a href="{prefix}study-guide.html">学习顺序</a><a href="{prefix}licenses.html">来源与许可</a></nav></div></header>'
def footer(prefix=''):
    return f'<footer class="site-footer"><div class="wrap"><p>非官方中文初译。机器辅助翻译，未经逐句人工审校；请结合英文原文学习。</p><p>资料按各自许可提供，部分内容限非商业使用并须相同方式共享。<a href="{prefix}licenses.html">查看完整署名与许可</a> · <a href="{REPO_URL}">GitHub 仓库</a></p></div></footer>'
def page(title,body,prefix='',description='商业、经济学与财务会计的中文学习资料，提供章节阅读、原文对照与电子书下载。'):
    return '<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="'+esc(description)+'"><meta name="theme-color" content="#1b684b"><title>'+esc(title)+' · 商业学习书架</title><link rel="icon" href="'+prefix+'favicon.svg" type="image/svg+xml"><link rel="stylesheet" href="'+prefix+'site.css"></head><body>'+header(prefix)+body+footer(prefix)+'</body></html>'

def reader_nav(book,group,total,is_full=False):
    inside='' if is_full else '../'
    root='../' if is_full else '../../'
    previous=f'<a rel="prev" href="{group-1:02d}.html">上一节</a>' if group>0 and not is_full else ''
    following=f'<a rel="next" href="{group+1:02d}.html">下一节</a>' if group+1<total and not is_full else ''
    return f'<nav class="library-nav" aria-label="阅读导航"><div class="library-links"><a href="{root}index.html">商业学习书架</a><a href="{inside}index.html">本书目录</a><a href="{inside}book.epub" download>下载 EPUB</a></div><div class="library-links">{previous}{following}</div></nav>'

def adapt_reader(text,book,group,total,is_full=False):
    text=text.replace(book['stem']+'_中文初译.epub','book.epub').replace(book['stem']+'_中文全文.md','book.md')
    nav=reader_nav(book,group,total,is_full)
    text=text.replace('<main>',nav+'<main>',1)
    text=text.replace('</main>','</main>'+nav.replace('class="library-nav"','class="library-nav bottom"'),1)
    icon='../favicon.svg' if is_full else '../../favicon.svg'
    text=text.replace('</head>','<link rel="icon" href="'+icon+'" type="image/svg+xml"></head>',1)
    return text

def get_chapter_title(path):
    soup=BeautifulSoup(path.read_text(encoding='utf-8'),'lxml')
    return soup.find('h1').get_text(' ',strip=True)

def package_book(book,source_root):
    source=source_root/'output'/book['folder']
    validation=json.loads((source/'validation-report.json').read_text())
    if validation['status']!='passed':raise RuntimeError('Source validation did not pass: '+book['id'])
    manifest=json.loads((source/'manifest.json').read_text())
    figures=json.loads((source/'work/figures.json').read_text())
    target=PUBLIC/book['id'];(target/'chapters').mkdir(parents=True,exist_ok=True)
    for image in figures.values():
        relative=Path(image['path'])
        if relative.is_absolute() or '..' in relative.parts or relative.parts[0]!='assets':raise ValueError('Only reading assets may be published')
        destination=target/relative;destination.parent.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(source/relative,destination)
    chapters=[]
    for i,group in enumerate(manifest['chapters']):
        path=source/'chapters'/f'{i:02d}.html'
        title=get_chapter_title(path)
        count=sum(p['group']==i for p in manifest['pages'])
        chapters.append({'number':i,'title':title,'pages':count,'category':group.get('category','')})
        (target/'chapters'/path.name).write_text(adapt_reader(path.read_text(),book,i,len(manifest['chapters'])),encoding='utf-8')
    (target/'full.html').write_text(adapt_reader((source/(book['stem']+'_中文阅读版.html')).read_text(),book,0,len(chapters),True),encoding='utf-8')
    (target/'reader.css').write_text((source/'reader.css').read_text()+'\n'+READER_NAV_CSS,encoding='utf-8')
    shutil.copyfile(source/(book['stem']+'_中文初译.epub'),target/'book.epub')
    shutil.copyfile(source/(book['stem']+'_中文全文.md'),target/'book.md')
    book.update(chapters=chapters,pages=len(manifest['pages']),edition=manifest['book_id'],source_url=manifest['source_url'],
                epub_bytes=(target/'book.epub').stat().st_size,asset_count=len(figures),validation=validation)
    (target/'index.html').write_text(book_landing(book),encoding='utf-8')
    (target/'about.html').write_text(book_about(book),encoding='utf-8')
    print(f"Packaged {book['id']}: {len(chapters)} groups, {book['pages']} content pages, {len(figures)} image resources",flush=True)

def toc_rows(book,chapters):
    items=[]
    for chapter in chapters:
        priority='<span class="priority">优先学习</span>' if chapter['number'] in book['priority'] else ''
        items.append('<li><a href="chapters/'+f'{chapter["number"]:02d}'+'.html"><span>'+esc(chapter['title'])+priority+'</span><span class="page-count">'+str(chapter['pages'])+' 页</span></a></li>')
    return '<ul class="toc-list">'+''.join(items)+'</ul>'

def book_landing(book):
    content='<main class="wrap"><p class="breadcrumb"><a href="../index.html">书架</a> / '+esc(book['title'])+'</p><section class="intro book-intro"><div><p class="eyebrow">'+esc(book['subtitle'])+'</p><h1>'+esc(book['title'])+'</h1><p class="lead">'+esc(book['description'])+'</p><p class="stats-line">'+esc(book['scope'])+' · '+str(book['pages'])+' 个内容页</p><div class="resource-links"><a href="full.html">打开中英对照全文</a><a href="about.html">版本、来源与许可</a></div></div><div class="book-downloads"><a class="button" href="chapters/'+f'{book["first"]:02d}'+'.html">从第一讲或第一章开始</a><a class="button secondary" href="book.epub" download>下载 EPUB · '+size_label(book['epub_bytes'])+'</a><a href="book.md" download>下载可编辑 Markdown</a></div></section>'
    if book['id']=='accounting':
        content+='<div class="notice">按原PDF页码整理，原页图可展开对照。资料保留2004年及相关历史学期的教学口径，复杂表格请结合原文核对。</div>'
    elif book['id']=='economics':
        content+='<div class="notice">建议优先学习第3章供需、第5章弹性、第7章成本，以及第8—10章市场结构。<a href="../study-guide.html">查看完整学习顺序</a>。</div>'
    content+='<section class="section"><h2>阅读目录</h2>'
    if book['id']=='accounting':
        categories=[('课程说明与目录',lambda c:c['number']<7),('会计讲义',lambda c:7<=c['number']<30),('作业与参考答案',lambda c:30<=c['number']<46),('考试、公式与参考答案',lambda c:c['number']>=46)]
        for label,predicate in categories:content+='<div class="toc-group"><h3>'+label+'</h3>'+toc_rows(book,[c for c in book['chapters'] if predicate(c)])+'</div>'
    else:content+=toc_rows(book,book['chapters'])
    content+='</section></main>'
    return page(book['title'],content,'../')

def book_about(book):
    special=('图内英文保留原内容，另附可识别文字的辅助译注。' if book['id']!='accounting' else 'PDF文本按页提取后翻译，表格按提取列重排。12133个受保护数字表达的逐页检查通过；这不等于完成逐格人工审校。原PDF页图随译文保留。')
    if book['id']=='economics':special+='原书11处FRED交互图另附10张不同图表的静态快照，抓取日期为2026-12-20；网站数据可能与教材编写时不同，原图链接已保留。'
    body='<main class="wrap prose"><p class="breadcrumb"><a href="index.html">'+esc(book['title'])+'</a> / 来源与许可</p><section class="intro"><h1>来源与许可</h1><h2>'+esc(book['title'])+'</h2><p>'+esc(book['subtitle'])+'</p><p><strong>原作者及提供方：</strong>'+esc(book['authors'])+'</p><p><strong>原资料：</strong><a href="'+esc(book['source_url'])+'">'+esc(book['source_url'])+'</a></p><p><strong>版本：</strong>'+esc(book['edition'])+'</p><p><strong>许可：</strong><a href="'+book['license_url']+'">'+book['license']+'</a>。图片或第三方内容如有独立署名和许可，以原图注、原页中的说明为准。</p>'
    if 'NC' in book['license']:body+='<p>本中文改编稿按相同的 CC BY-NC-SA 4.0 许可提供：署名、非商业性使用、相同方式共享。</p>'
    else:body+='<p>本中文改编稿依原资料归档版所列 CC BY 4.0 许可提供。原资料与译稿的署名和修改说明应随再利用保留。</p>'
    body+='<h2>译稿说明</h2><p>非官方机器辅助中文初译。翻译以 Google Translate 初稿为基础，作了结构整理、部分术语统一和少量抽查修正，未经全书逐句人工审校。原作者和出版方未对本译稿作出背书。</p><p>'+esc(special)+'</p><p>对原作的修改包括英译中、阅读排版、部分术语统一，以及明确标示的辅助译注。教材案例、数据和制度背景以其所处时期为准。</p><h2>检查范围</h2><p>内容页覆盖、内部链接、插图文件和EPUB结构检查已通过。检查证明文件结构完整，不构成译文语义准确性的全面保证。</p><p><a href="index.html">返回阅读目录</a></p></section></main>'
    return page(book['title']+'的来源与许可',body,'../')

def home():
    cards=[]
    for book in BOOKS:
        cards.append('<article class="book-card"><p class="eyebrow">'+('商业全景' if book['id']=='business' else '经济学基础' if book['id']=='economics' else '读懂财务报表')+'</p><h2>'+esc(book['title'])+'</h2><p class="subtitle">'+esc(book['subtitle'])+'</p><p class="desc">'+esc(book['description'])+'</p><p class="scope">'+esc(book['scope'])+'</p><div class="actions"><a class="button" href="'+book['id']+'/index.html">打开目录</a><a class="card-download" href="'+book['id']+'/book.epub" download>下载 EPUB</a></div><p class="license-label">'+book['license']+'</p></article>')
    body='<main class="wrap"><section class="intro"><p class="eyebrow">开放资料 · 中文初译</p><h1>商业学习书架</h1><p class="lead">从商业全景，到经济学与财务报表。按章节阅读，对照英文原文，也可以下载电子书离线学习。</p></section><section class="section" aria-label="三套学习资料"><div class="shelf">'+''.join(cards)+'</div></section><section class="section"><h2>从这些内容开始</h2><div class="route-grid"><div class="route"><h3>理解一门生意</h3><ol><li>先用《商业导论》建立全景。</li><li>学习供需、弹性和企业成本。</li><li>比较完全竞争、垄断和寡头市场。</li></ol><p><a href="economics/chapters/03.html">阅读需求与供给</a></p></div><div class="route"><h3>理解钱怎样流动</h3><ol><li>先理解资产、负债与所有者权益。</li><li>学习利润表与权责发生制。</li><li>用现金流量表解释利润与现金的差别。</li></ol><p><a href="accounting/chapters/07.html">阅读会计框架</a></p></div></div><p><a href="study-guide.html">查看完整阅读顺序与学习提醒</a></p></section><section class="section"><h2>关于这份书架</h2><p class="muted">这里保存的是非官方中文初译。章节中保留来源链接，双语全文可展开英文对照；MIT课程资料还可以展开原PDF页图。不同资料的授权范围不同，再利用前请查看对应说明。</p><a href="licenses.html">查看来源与许可</a></section></main>'
    (PUBLIC/'index.html').write_text(page('首页',body),encoding='utf-8')

def write_guide(source_root):
    text=(source_root/'output/商业学习资料_阅读入口.md').read_text()
    for book in BOOKS:
        text=text.replace(book['folder']+'/',book['id']+'/')
        text=text.replace(book['stem']+'_中文阅读版.html','full.html').replace(book['stem']+'_中文初译.epub','book.epub').replace(book['stem']+'_中文全文.md','book.md')
        text=text.replace(book['id']+'/README.md',book['id']+'/about.html')
    text=text.replace('原文、来源、翻译缓存和检查报告都保存在各资料目录内。','原文与来源保留供对照，检查范围见各书的来源与许可说明。')
    content=markdown.markdown(text,extensions=['tables','fenced_code'])
    (PUBLIC/'study-guide.html').write_text(page('阅读顺序','<main class="wrap prose"><section class="intro">'+content+'</section></main>'),encoding='utf-8')

def license_index():
    body='<main class="wrap prose"><section class="intro"><h1>来源与许可</h1><p>三套资料均来自公开教材或公开课程，中文稿属于非官方改编。每套资料及其图片、第三方引用可能适用不同许可，请保留原作者署名、原文来源、许可链接与修改说明。</p>'
    for book in BOOKS:
        body+='<h2>'+esc(book['title'])+'</h2><p>'+esc(book['authors'])+'</p><p><a href="'+book['license_url']+'">'+book['license']+'</a> · <a href="'+book['id']+'/about.html">查看本书完整说明</a> · <a href="'+esc(book['source_url'])+'">访问原资料</a></p>'
    body+='<h2>再利用说明</h2><p>《经济学原理》第三版和MIT课程中文改编稿按 CC BY-NC-SA 4.0 提供，限非商业使用；分享改编作品须采用相同许可。不要将这些内容或原作者标识用于暗示官方认可。</p><h2>翻译与版式</h2><p>翻译以Google Translate初稿为基础，作了阅读排版、部分术语统一和少量人工抽查修正。中文译稿、OCR辅助译注和表格提取可能存在错误；请通过保留的英文原文、公式与原PDF页图核对。</p><p>本书架不代表OpenStax、莱斯大学、MIT或原作者的官方产品。</p></section></main>'
    (PUBLIC/'licenses.html').write_text(page('来源与许可',body),encoding='utf-8')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--source-root',type=Path,required=True);args=parser.parse_args()
    for book in BOOKS:package_book(book,args.source_root.resolve())
    (PUBLIC/'site.css').write_text(CSS)
    (PUBLIC/'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><rect width="64" height="64" rx="12" fill="#1b684b"/><path d="M15 16h16c7 0 12 2 18 5v29c-6-3-11-5-18-5H15zm16 0v29" fill="none" stroke="#fff" stroke-width="3" stroke-linejoin="round"/></svg>')
    home();write_guide(args.source_root.resolve());license_index()
    (PUBLIC/'.nojekyll').write_text('')
    (PUBLIC/'robots.txt').write_text('User-agent: *\nAllow: /\n')
    (PUBLIC/'404.html').write_text(page('页面未找到','<main class="wrap"><section class="intro"><h1>页面未找到</h1><p>可以从书架重新选择资料或章节。</p><p><a href="/business-learning-library/">返回书架</a></p></section></main>'))
    summary=[{k:b[k] for k in ['id','title','subtitle','scope','authors','license','license_url','source_url','edition','pages','epub_bytes','asset_count']} for b in BOOKS]
    (PUBLIC/'catalog.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2))
    (ROOT/'publication-manifest.json').write_text(json.dumps({'built_at':datetime.now().astimezone().isoformat(),'books':summary,'source_policy':'Only prepared reading pages, reading assets and public download files; no private repository history, research files or translation caches.'},ensure_ascii=False,indent=2))
    print('Static learning library packaged.',flush=True)

if __name__=='__main__':main()
