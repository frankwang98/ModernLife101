"""Validate the generated deep-dive catalog, citations and locale symmetry."""
from pathlib import Path
from html.parser import HTMLParser
from collections import Counter
import json,re
ROOT=Path(__file__).resolve().parents[1]
SITE=ROOT/'site'
TOPICS=json.loads((ROOT/'content/topics/index.json').read_text(encoding='utf-8'))
class Audit(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.ids=[]; self.anchors=[]; self.classes=Counter(); self.links=[]; self.h1=0
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, attr):
        a=dict(attr)
        if tag=='h1':self.h1+=1
        if id_:=a.get('id'): self.ids.append(id_)
        for cl in a.get('class','').split():self.classes[cl]+=1
        if tag=='a' and 'href' in a:
            href=a['href']; self.links.append(href)
            if href.startswith('#'):self.anchors.append(href[1:])
for topic in TOPICS:
    tid=topic['id']
    pair=[]
    for locale in ('','en'):
        page=SITE/locale/'topics'/f'{tid}.html'
        p=Audit(page)
        assert p.h1==1, page
        assert len(p.ids)==len(set(p.ids)), f'Duplicate IDs: {page}'
        assert set(p.anchors)<=set(p.ids), f'Broken fragments: {page} {set(p.anchors)-set(p.ids)}'
        refs=sorted(int(id_.split('-')[1]) for id_ in p.ids if re.fullmatch(r'ref-\d+',id_))
        assert refs==list(range(1,len(refs)+1)),f'Noncontiguous references: {page}'
        assert p.classes['editorial-chapter']>=len(topic.get('milestones',[])),page
        assert p.classes['gallery-tile']==p.classes['topic-photo'],page
        related={x['id']+'.html' for x in TOPICS if topic.get('series') and x.get('series')==topic['series'] and x['id']!=tid}
        assert related<=set(p.links),f'Missing series links: {page}'
        pair.append((p.classes['editorial-chapter'],len(refs),p.classes['topic-photo']))
    assert pair[0]==pair[1], f'Bilingual chapter/reference/photo mismatch: {tid}'
    print(tid, 'chapters, references, photos:',pair[0])
for locale in ('','en'):
    home=Audit(SITE/locale/'index.html')
    assert home.classes['topic-card']==len(TOPICS)
    catalog=json.loads((SITE/locale/'data.json').read_text(encoding='utf-8'))
    assert home.classes['card']==len(catalog['items']), 'Short-read catalog mismatch'
    assert home.classes['worldlink']==len(catalog['explore']), 'Observation catalog mismatch'
print(f'Checked {len(TOPICS)*2} topic pages and two homepages')
