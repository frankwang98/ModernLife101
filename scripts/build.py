"""Build both language editions, crawlable articles, share cards and sitemap."""
from pathlib import Path
from html import escape as h
import json, os, re
from urllib.parse import urlparse
import markdown
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT/'site'
CONTENT = ROOT/'content'
BASE = os.environ.get('SITE_URL','https://frankwang98.asia/ModernLife101').rstrip('/')
if urlparse(BASE).scheme != 'https':
    raise ValueError('SITE_URL must be an absolute HTTPS URL')
FONT_PATH = os.environ.get('CJK_FONT','/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc')
if not Path(FONT_PATH).is_file():
    raise RuntimeError('Install fonts-noto-cjk or set CJK_FONT to a Chinese font file')
GITHUB = 'https://github.com/frankwang98/ModernLife101'
TITLES = {'zh-CN':'ModernLife101 · 现代世界生存与探索指南',
          'en':'ModernLife101 · A Field Guide to the Modern World'}
DESCRIPTIONS = {'zh-CN':'没人系统教过你，但生活在现代世界应该知道的 1001 件事。读懂一个问题，再探索真实世界。',
                'en':'1,001 things nobody systematically teaches you, but worth knowing to live in the modern world. Start with a question and explore the real world.'}
WORLD_LABELS = dict(zip(
    ('internet','communication','money','cloud','identity','digital-life','transportation','space','infrastructure','ai'),
    ('互联网','通信','金融','云服务','身份认证','数字生活','交通运输','太空','基础设施','人工智能')))
LOCALES = {'zh-CN': {'folder':'', 'other':'en','label':'EN','nav':'主导航','learn':'读一点','explore':'看世界',
    'skip':'跳到正文','back':'← 回到问题集','mark':'标记读过','share':'复制文章链接',
    'source':'纠错 / 查看 Markdown ↗','random':'再随机读一篇 ↗',
    'note':'阅读记录仅存在当前浏览器；具体产品和地区规则请核对原始说明。',
    'footer':'读懂一点。试做一点。再走远一点。','contribute':'一起写好它 ↗',
    'contrib_file':'CONTRIBUTING.md','featured':'代表作','cover_home':'世界很大。从一个好问题开始。',
    'sections':['三件值得知道的事','试着做一件事','来源与继续阅读','继续探索']},
 'en': {'folder':'en','other':'zh-CN','label':'中文','nav':'Main navigation','learn':'Read','explore':'Explore',
    'skip':'Skip to article','back':'← Back to questions','mark':'Mark as read','share':'Copy article link',
    'source':'Suggest a correction / View Markdown ↗','random':'Read another random article ↗',
    'note':'Reading progress is stored in this browser only; consult original documentation for product and regional rules.',
    'footer':'Learn a little. Try a little. Go a little further.','contribute':'Help improve it ↗',
    'contrib_file':'CONTRIBUTING.en.md','featured':'Start here','cover_home':'The world is vast. Start with a good question.',
    'sections':['Three things worth knowing','Try one thing','Sources and further reading','Keep exploring']}}
FEATURED=['013','011','022']

def read_json(p):
    return json.loads(p.read_text(encoding='utf-8'))

def canonical(locale, path=''):
    folder=LOCALES[locale]['folder']
    return f'{BASE}/'+(folder+'/' if folder else '')+path

def hreflang(path=''):
    return ''.join(f'<link rel="alternate" hreflang="{lang}" href="{h(canonical(lang,path),quote=True)}">' for lang in LOCALES)+f'<link rel="alternate" hreflang="x-default" href="{h(canonical("zh-CN",path),quote=True)}">'

def cover(directory,name,title,subtitle,lang):
    im=Image.new('RGB',(1200,630),'#f5f3eb');d=ImageDraw.Draw(im)
    def font(size):return ImageFont.truetype(FONT_PATH,size)
    d.rounded_rectangle((65,55,119,109),radius=14,fill='#234d3e')
    d.polygon([(105,65),(96,94),(75,101),(86,80)],fill='#ecb477')
    d.text((140,57),'ModernLife101',font=font(32),fill='#234d3e')
    d.text((70,155),subtitle,font=font(23),fill='#64716a')
    def wrap(size):
        lines=[];line=''
        tokens=title.split(' ') if lang=='en' else list(title)
        joiner=' ' if lang=='en' else ''
        for word in tokens:
            trial=(line+joiner+word) if line else word
            if d.textlength(trial,font=font(size))>1030 and line:
                lines.append(line);line=word
            else:line=trial
        if line:lines.append(line)
        return lines
    size=58
    lines=wrap(size)
    while len(lines)>3 and size>32:
        size-=2;lines=wrap(size)
    for i,line in enumerate(lines):
        d.text((70,230+i*(size+20)),line,font=font(size),fill='#233b32')
    d.line((70,525,1130,525),fill='#d9ded2',width=2)
    d.text((70,554),LOCALES[lang]['footer'],font=font(24),fill='#64716a')
    d.text((900,554),'modernlife101',font=font(23),fill='#b56e39')
    im.save(directory/f'{name}.png',optimize=True)

def meta(title,description,locale,path,image,kind='article'):
    url=canonical(locale,path)
    og_locale='en_US' if locale=='en' else 'zh_CN'
    alternate='zh_CN' if locale=='en' else 'en_US'
    return f'''<meta name="description" content="{h(description,quote=True)}"><link rel="canonical" href="{h(url,quote=True)}">{hreflang(path)}
<meta property="og:site_name" content="ModernLife101"><meta property="og:locale" content="{og_locale}"><meta property="og:locale:alternate" content="{alternate}"><meta property="og:type" content="{kind}"><meta property="og:title" content="{h(title,quote=True)}"><meta property="og:description" content="{h(description,quote=True)}"><meta property="og:url" content="{h(url,quote=True)}"><meta property="og:image" content="{h(image,quote=True)}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta property="og:image:alt" content="{h(title,quote=True)}"><meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{h(title,quote=True)}"><meta name="twitter:description" content="{h(description,quote=True)}"><meta name="twitter:image" content="{h(image,quote=True)}">'''

def title_map(items): return {item['id']:item for item in items}

def check_catalogs():
    zh=read_json(CONTENT/'index.json')
    en=read_json(CONTENT/'en/index.json')
    assert len({x['id'] for x in zh})==len(zh)>0,'duplicate or empty IDs'
    assert [x['id'] for x in zh]==[x['id'] for x in en],'English and Chinese IDs must match in order'
    for a,b in zip(zh,en):
        assert all(a[k]==b[k] for k in ('id','world','related','verified','minutes')),'locale metadata mismatch '+a['id']
        c=(CONTENT/f"{a['id']}.md").read_text(encoding='utf-8')
        e=(CONTENT/'en'/f"{a['id']}.md").read_text(encoding='utf-8')
        links=lambda text: set(re.findall(r'\]\((https?://[^)]+)\)',text))
        assert links(c)==links(e),'source URL mismatch '+a['id']
    for path,items in ((CONTENT,zh),(CONTENT/'en',en)):
        assert set(p.stem for p in path.glob('[0-9][0-9][0-9].md'))=={x['id'] for x in items},'article/index mismatch'
    for file,key in (('worlds.json','id'),('explore.json','url')):
        a=read_json(CONTENT/file);b=read_json(CONTENT/'en'/file)
        assert [x[key] for x in a]==[x[key] for x in b],'locale resource mismatch '+file
    return {'zh-CN':zh,'en':en}

def render_article(item,world,lang,directory,content_dir):
    L=LOCALES[lang];folder=L['folder'];is_en=lang=='en'
    article_id=item['id']
    text=(content_dir/f'{article_id}.md').read_text(encoding='utf-8')
    assert text.startswith(f"# {article_id} · {item['title']}\n"), 'article title mismatch '+article_id
    assert all(f'## {s}' in text for s in L['sections']), 'missing article sections '+article_id
    assert re.findall(r'\]\((\d{3})\.md\)',text)==item['related'],'related links mismatch '+article_id
    text=re.sub(r'\]\((\d{3})\.md\)',r'](\1.html)',text)
    item['html']=markdown.markdown(text,extensions=['extra'])
    item['source']=f"{GITHUB}/blob/main/content/"+(folder+'/' if folder else '')+f"{article_id}.md"
    item['url']=f"articles/{article_id}.html"
    url=canonical(lang,item['url']);image=canonical(lang,f"covers/{article_id}.png")
    minutes=f"{item['minutes']} min" if is_en else f"约 {item['minutes']} 分钟"
    cover(directory/'covers',article_id,item['title'],f"{article_id} / {world['label']} / {minutes}",lang)
    schema=json.dumps({'@context':'https://schema.org','@type':'Article','headline':item['title'],'description':item['summary'],'image':image,'dateModified':item['verified'],'author':{'@type':'Organization','name':'ModernLife101'},'mainEntityOfPage':url,'inLanguage':lang},ensure_ascii=False).replace('<','\\u003c')
    asset='../../' if is_en else '../'
    lang_link=('../../' if is_en else '../en/')+item['url']
    update=('Updated ' if is_en else '更新 ')+item['verified']
    page=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(item['title'])} · ModernLife101</title>{meta(item['title'],item['summary'],lang,item['url'],image)}<link rel="icon" href="{asset}logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{asset}style.css"><script type="application/ld+json">{schema}</script><script src="{asset}article.js?v=3" defer></script></head><body><a class="skip" href="#article-content">{L['skip']}</a><header><a class="brand" href="../"><img src="{asset}logo.svg" width="36" height="36" alt="">ModernLife<span>101</span></a><nav aria-label="{L['nav']}"><a href="../#learn">{L['learn']}</a><a href="../#topics">{'Deep Dives' if is_en else '专题探索'}</a><a href="../#explore">{L['explore']}</a><a href="{GITHUB}">GitHub ↗</a><a class="lang-switch" href="{lang_link}" lang="{L['other']}" hreflang="{L['other']}">{L['label']}</a></nav></header><main><article id="reader" data-id="{article_id}"><a class="back" href="../#learn">{L['back']}</a><p class="eyebrow">{h(world['label'])} / {minutes} / {update}</p><div id="article-content">{item['html']}</div><div class="reader-end"><button id="mark" hidden>{L['mark']}</button><button id="share" hidden>{L['share']}</button><a href="{item['source']}" target="_blank" rel="noopener">{L['source']}</a><a href="../#random">{L['random']}</a></div><p id="share-status" role="status"></p><p class="fine">{L['note']}</p></article></main><footer><a class="brand" href="../">ModernLife101</a><p>{L['footer']}</p><a href="{GITHUB}/blob/main/{L['contrib_file']}">{L['contribute']}</a></footer></body></html>'''
    (directory/item['url']).write_text(page,encoding='utf-8')

def replace_contents(html,tag_id,contents):
    # This pattern is only used on containers whose generated children are anchors, with no nested div.
    pattern=rf'(<div id="{tag_id}"[^>]*>)[\s\S]*?(</div>)'
    html,n=re.subn(pattern,lambda m:m[1]+contents+m[2],html,count=1)
    assert n==1, 'missing home element '+tag_id
    return html

def read_topics():
    topics=read_json(CONTENT/'topics/index.json')
    assert len({t['id'] for t in topics})==len(topics),'duplicate topic ID'
    for t in topics:
        tid=t['id']
        assert re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',tid),'invalid topic ID'
        for lang in LOCALES:
            folder=LOCALES[lang]['folder']
            loc=t['en' if lang=='en' else 'zh']
            text=(CONTENT/folder/'topics'/f'{tid}.md').read_text(encoding='utf-8')
            assert text.startswith(f"# {loc['title']}\n"), 'topic title mismatch '+tid
            assert loc['summary'] and loc['category'] and t['minutes']>0
    for folder in ('','en'):
        assert {p.stem for p in (CONTENT/folder/'topics').glob('*.md')}=={t['id'] for t in topics},'topic/index mismatch'
    return topics

def render_topic(topic,lang,directory):
    L=LOCALES[lang];is_en=lang=='en';tid=topic['id']
    loc=topic['en' if is_en else 'zh']
    folder=L['folder'];asset='../../' if is_en else '../'
    path=f'topics/{tid}.html';image=canonical(lang,f'covers/topic-{tid}.png')
    switch=('../../' if is_en else '../en/')+path
    text=(CONTENT/folder/'topics'/f'{tid}.md').read_text(encoding='utf-8')
    body=markdown.markdown(text,extensions=['extra'])
    minutes=f"{topic['minutes']} min" if is_en else f"约 {topic['minutes']} 分钟"
    cover(directory/'covers',f'topic-{tid}',loc['title'],f"{loc['category']} / {minutes}",lang)
    heading='At a glance' if is_en else '时间轴速览'
    timeline=''.join(f'<li><time>{h(m["year"] if is_en or m["year"]!="1980s" else "1980年代")}</time><span>{h(m["en" if is_en else "zh"])}</span></li>' for m in topic.get('milestones',[]))
    overview=f'<aside class="topic-overview" aria-label="{heading}"><h2>{heading}</h2><ol class="topic-timeline">{timeline}</ol></aside>' if timeline else ''
    # Keep the H1 and intro prominent, then offer a quick overview before the first chapter.
    if overview:
        body,n=re.subn(r'(?=<h2>)',lambda _: overview,body,count=1)
        assert n==1,'topic needs a chapter'
    label='Deep Dives' if is_en else '专题探索'
    back='← Back to deep dives' if is_en else '← 回到专题探索'
    source=f'{GITHUB}/blob/main/content/'+(folder+'/' if folder else '')+f'topics/{tid}.md'
    schema=json.dumps({'@context':'https://schema.org','@type':'Article','headline':loc['title'],'description':loc['summary'],'image':image,'dateModified':topic['verified'],'author':{'@type':'Organization','name':'ModernLife101'},'mainEntityOfPage':canonical(lang,path),'inLanguage':lang},ensure_ascii=False).replace('<','\\u003c')
    page=f'''<!doctype html><html lang="{lang}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{h(loc['title'])} · ModernLife101</title>{meta(loc['title'],loc['summary'],lang,path,image)}<link rel="icon" href="{asset}logo.svg" type="image/svg+xml"><link rel="stylesheet" href="{asset}style.css?v=4"><script type="application/ld+json">{schema}</script><script src="{asset}article.js?v=3" defer></script></head><body><a class="skip" href="#article-content">{L['skip']}</a><header><a class="brand" href="../"><img src="{asset}logo.svg" width="36" height="36" alt="">ModernLife<span>101</span></a><nav aria-label="{L['nav']}"><a href="../#learn">{L['learn']}</a><a href="../#topics">{label}</a><a href="../#explore">{L['explore']}</a><a class="lang-switch" href="{switch}" lang="{L['other']}" hreflang="{L['other']}">{L['label']}</a></nav></header><main><article class="deep-dive" id="reader" data-id="topic-{tid}"><a class="back" href="../#topics">{back}</a><p class="eyebrow">{h(label)} / {h(loc['category'])} / {minutes}</p><div id="article-content">{body}</div><div class="reader-end"><button id="mark" hidden>{L['mark']}</button><button id="share" hidden>{L['share']}</button><a href="{source}" target="_blank" rel="noopener">{L['source']}</a><a href="../#topics">{back}</a></div><p id="share-status" role="status"></p><p class="fine">{L['note']}</p></article></main><footer><a class="brand" href="../">ModernLife101</a><p>{L['footer']}</p><a href="{GITHUB}/blob/main/{L['contrib_file']}">{L['contribute']}</a></footer></body></html>'''
    (directory/path).write_text(page,encoding='utf-8')
    return path

def render_home(items,worlds,explore,topics,lang,directory):
    L=LOCALES[lang]; is_en=lang=='en'; p=directory/'index.html'; home=p.read_text(encoding='utf-8')
    home=re.sub(r'<!-- SHARE META -->[\s\S]*?<!-- /SHARE META -->','',home)
    home=re.sub(r'<meta name="description"[^>]*>','',home)
    home=home.replace('</head>',f'<!-- SHARE META -->{meta(TITLES[lang],DESCRIPTIONS[lang],lang,"",canonical(lang,"covers/home.png"),"website")}<!-- /SHARE META --></head>')
    home=re.sub(r'(<span data-item-count>)\d+(</span>)',lambda m:m[1]+str(len(items))+m[2],home)
    home=re.sub(r'(<span data-world-count>)\d+(</span>)',lambda m:m[1]+str(len(worlds))+m[2],home)
    cover(directory/'covers','home',L['cover_home'],f'{len(worlds)} worlds · {len(items)} short reads' if is_en else f'现代世界生存与探索指南 / {len(worlds)} 个世界 · {len(items)} 篇短读',lang)
    by_id=title_map(items)
    featured=[]
    for article_id in FEATURED:
        x=by_id[article_id]
        featured.append(f'<a class="feature" href="{x["url"]}"><small>{article_id} / {L["featured"]}</small><h3>{h(x["title"])}</h3><p>{h(x["summary"])}</p></a>')
    home=replace_contents(home,'featured',''.join(featured))
    topic_cards=[]
    for topic in topics:
        loc=topic['en' if is_en else 'zh']
        title=h(loc['title']);summary=h(loc['summary']);category=h(loc['category'])
        minutes=f"{topic['minutes']} min" if is_en else f"约 {topic['minutes']} 分钟"
        cta='Read deep dive' if is_en else '开始探索'
        topic_cards.append(f'<a class="topic-card" href="topics/{topic["id"]}.html"><span class="topic-kicker">{category} · {minutes}</span><h3>{title}</h3><p>{summary}</p><span class="topic-cta">{cta} ↗</span></a>')
    home=replace_contents(home,'topic-cards',''.join(topic_cards))
    world=title_map(worlds)
    cards=[]
    for x in items:
        w=world[x['world']]
        minutes=str(x['minutes'])+' min' if is_en else '约 '+str(x['minutes'])+' 分钟'
        cards.append(f'<a class="card" href="{x["url"]}"><span class="meta"><small>{x["id"]} / {w["icon"]} {h(w["label"])}</small><small>{minutes}</small></span><h3>{h(x["title"])}</h3><p>{h(x["summary"])}</p><span class="bottom">{"Read article ↗" if is_en else "读一点 ↗"}</span></a>')
    home=replace_contents(home,'articles',''.join(cards))
    links=[]
    for x in explore:
        links.append(f'<a class="worldlink" href="{h(x["url"],quote=True)}" target="_blank" rel="noopener noreferrer"><span>{h(x["icon"])}</span><span><h3>{h(x["title"])} · {h(x["name"])}</h3><p>{h(x["note"])}</p></span><span>↗</span></a>')
    home=replace_contents(home,'worldlinks',''.join(links))
    p.write_text(home,encoding='utf-8')
    (directory/'data.json').write_text(json.dumps(dict(items=items,worlds=worlds,explore=explore),ensure_ascii=False),encoding='utf-8')

def build():
    catalogs=check_catalogs()
    topics=read_topics()
    entries=[]
    for lang,items in catalogs.items():
        folder=LOCALES[lang]['folder']
        directory=SITE/folder; content_dir=CONTENT/folder
        worlds=read_json(content_dir/'worlds.json'); explore=read_json(content_dir/'explore.json')
        for w in worlds: w['label']=w['name'] if lang=='en' else WORLD_LABELS.get(w['id'],w['name'])
        ids={x['id'] for x in items};by_world=title_map(worlds)
        (directory/'articles').mkdir(parents=True,exist_ok=True);(directory/'covers').mkdir(parents=True,exist_ok=True)
        for item in items:
            assert re.fullmatch(r'\d{3}',item['id']), 'invalid ID'
            assert item['world'] in by_world,'unknown world'
            assert all(x in ids for x in item['related']), 'unknown related article'
            render_article(item,by_world[item['world']],lang,directory,content_dir)
        (directory/'topics').mkdir(parents=True,exist_ok=True)
        topic_entries=[(lang,render_topic(t,lang,directory),t['verified']) for t in topics]
        render_home(items,worlds,explore,topics,lang,directory)
        entries.extend(topic_entries)
        entries.append((lang,'',max(x['verified'] for x in items+topics)))
        entries.extend((lang,x['url'],x['verified']) for x in items)
    urls=[]
    for lang,path,date in entries:
        alternates=''.join(f'<xhtml:link rel="alternate" hreflang="{locale}" href="{h(canonical(locale,path),quote=True)}"/>' for locale in LOCALES)
        alternates+=f'<xhtml:link rel="alternate" hreflang="x-default" href="{h(canonical("zh-CN",path),quote=True)}"/>'
        urls.append(f'<url><loc>{h(canonical(lang,path))}</loc><lastmod>{date}</lastmod>{alternates}</url>')
    (SITE/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">'+''.join(urls)+'</urlset>\n',encoding='utf-8')
    (SITE/'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n',encoding='utf-8')
    print(f'Built {len(catalogs["en"])} bilingual articles ({len(entries)} pages) with share cards and language alternates')

if __name__=='__main__': build()
