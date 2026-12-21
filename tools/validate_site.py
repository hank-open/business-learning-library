#!/usr/bin/env python3
"""Validate the public artifact with the Python standard library only."""
from __future__ import annotations
from collections import Counter
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import unquote,urlsplit
import zipfile

ROOT=Path(__file__).resolve().parents[1]
PUBLIC=ROOT/'public'
PREFIX='/business-learning-library/'

class Document(HTMLParser):
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.ids=[];self.references=[];self.title=False;self.lang=False
        self.feed(text)
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='html':self.lang=attrs.get('lang')=='zh-CN'
        if tag=='title':self.title=True
        if attrs.get('id'):self.ids.append(attrs['id'])
        for name in ['href','src']:
            if attrs.get(name):self.references.append((tag,name,attrs[name]))

def resolve(path,href):
    parts=urlsplit(href)
    if parts.scheme or parts.netloc:return None,None
    local=unquote(parts.path)
    if local.startswith(PREFIX):target=PUBLIC/local[len(PREFIX):]
    elif local.startswith('/'):target=PUBLIC/local.lstrip('/')
    else:target=path.parent/local if local else path
    if target.is_dir():target=target/'index.html'
    return target.resolve(),unquote(parts.fragment)

def main():
    errors=[];documents={};files=[p for p in PUBLIC.rglob('*') if p.is_file()]
    total=sum(p.stat().st_size for p in files)
    if total>1024**3:errors.append('Published artifact exceeds 1 GiB')
    oversized=[str(p.relative_to(PUBLIC)) for p in files if p.stat().st_size>=100*1024**2]
    if oversized:errors.append('GitHub file-size limit exceeded: '+str(oversized))
    for path in PUBLIC.rglob('*.html'):
        text=path.read_text(encoding='utf-8')
        document=Document(text);documents[path.resolve()]=document
        if not document.lang or not document.title:errors.append('Missing Chinese document language/title: '+str(path.relative_to(PUBLIC)))
        duplicates=[name for name,n in Counter(document.ids).items() if n>1]
        if duplicates:errors.append('Duplicate anchors: '+str(path.relative_to(PUBLIC))+' '+str(duplicates[:3]))
        if re.search(r'ZXM\d{6}XZ',text):errors.append('Unrestored translation placeholders: '+str(path.relative_to(PUBLIC)))
    reference_count=0
    for path,document in documents.items():
        for tag,attr,href in document.references:
            if href.startswith(('data:','mailto:','tel:')):continue
            if urlsplit(href).scheme in {'javascript','file'}:
                errors.append('Unsupported public reference: '+str(path.relative_to(PUBLIC))+' '+href[:120]);continue
            target,fragment=resolve(path,href)
            if target is None:continue
            reference_count+=1
            if not target.is_relative_to(PUBLIC.resolve()):errors.append('Reference escapes public artifact: '+href);continue
            if not target.exists():errors.append('Missing local resource: '+str(path.relative_to(PUBLIC))+' -> '+href)
            elif fragment and target.suffix=='.html':
                destination=documents.get(target)
                if destination and fragment not in destination.ids:errors.append('Missing anchor: '+str(path.relative_to(PUBLIC))+' -> '+href)
    forbidden_parts={'source','work','tmp','.git','.env','__pycache__'}
    for path in files:
        relative=path.relative_to(PUBLIC)
        if forbidden_parts.intersection(relative.parts):errors.append('Non-public working content in artifact: '+str(relative))
        if path.suffix in {'.html','.md','.json','.css','.js','.txt','.svg'}:
            text=path.read_text(encoding='utf-8')
            if '/Users/fangminghuang' in text or '/private/tmp/' in text:errors.append('Private local path in artifact: '+str(relative))
            if re.search(r'(?:gh[pousr]_[A-Za-z0-9]{36,}|sk-[A-Za-z0-9]{32,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)',text):errors.append('Credential-shaped content in artifact: '+str(relative))
    catalog=json.loads((PUBLIC/'catalog.json').read_text())
    if {b['id'] for b in catalog}!={'business','economics','accounting'}:errors.append('Expected three publications')
    for book in catalog:
        folder=PUBLIC/book['id']
        if not (folder/'book.md').exists():errors.append('Missing editable text: '+book['id'])
        with zipfile.ZipFile(folder/'book.epub') as epub:
            if epub.testzip() is not None or epub.read('mimetype')!=b'application/epub+zip':errors.append('Invalid EPUB: '+book['id'])
        about=(folder/'about.html').read_text()
        if book['license_url'] not in about or book['source_url'] not in about:errors.append('Missing license/source attribution: '+book['id'])
    report={'status':'passed' if not errors else 'failed','publication_count':len(catalog),
            'html_pages':len(documents),'local_references_checked':reference_count,
            'files':len(files),'total_bytes':total,'largest_file_bytes':max(p.stat().st_size for p in files),
            'errors':errors}
    (ROOT/'site-validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if errors:raise SystemExit(1)

if __name__=='__main__':main()
