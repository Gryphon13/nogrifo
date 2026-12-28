"""Constrói apenas páginas públicas com as informações da edição publicada."""
import html,json,re,sys,subprocess,hashlib,io,os,unicodedata
from urllib.parse import urlparse,unquote,quote
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
base=Path(sys.argv[1]).resolve()
host='https://www.universogryphon.com.br/'
ng='https://nogrifo.com.br/'
api='https://yasqxdskeawmpexwwmjj.supabase.co/rest/v1/'
key=re.search(r'publishableKey:"([^"]+)',(base/'boot.js').read_text())[1]
def request(url):
    headers=['-H','apikey: '+key] if url.startswith(api) else []
    return json.loads(subprocess.check_output(['curl','-fsS','--retry','2','--max-time','35',*headers,url]))
def rows(selector):
    data=[]
    while True:
        page=request(api+selector+'&limit=500&offset='+str(len(data)))
        data.extend(page)
        if len(page)<500:return data
def ident(s):return hashlib.sha256(s.encode()).hexdigest()[:16]
def valid(u):
    try:return u and u.startswith('https://') and urlparse(u).hostname and not urlparse(u).username and not re.search(r'[\s<>"]',u)
    except ValueError:return False
def slug(t):
    return re.sub('[^a-z0-9]+','-',unicodedata.normalize('NFKD',t).encode('ascii','ignore').decode().lower()).strip('-')[:44].rstrip('-') or 'item'
def read(p,d):
    return json.loads(Path(p).read_text()) if Path(p).is_file() else d
def save(p,data):Path(p).write_text(json.dumps(data,ensure_ascii=False,sort_keys=True,separators=(',',':')))
tpl=Path('404.html').read_text()
config=request(api+'rpc/ng_public_cards')
managed={r['slug']:r for r in config['links']}
assert 'inicio' in managed
edits=config['edits']
reserved=read('reservas.json',{})
old=read('catalogo.json',{})
cards={};routes={};warnings={};media={}
blocked={'index','404','www','ir','arte','admin','painel','api','fonte','login','divulgacao','health'}
taken=blocked|set(managed)|set(reserved.values())|{k[6:] for k in reserved if k.startswith('alias:')}
def allocate(route,name):
    if route not in reserved or reserved[route] in managed:
        code=slug(name)
        if code in taken:code+='-'+ident(route)[:8]
        if code in taken:raise ValueError('Conflito de nome')
        reserved[route]=code;taken.add(code)
    return reserved[route]
def register(code,route,title,desc,cover,source='',note=''):
    if not re.fullmatch('[a-z0-9-]{1,60}',code) or code in blocked:raise ValueError(code)
    cards[code]=[route,title,desc,cover,source,note]
    if route and (code not in managed or managed[code]['kind']!='campaign'):
        if code in managed and routes.get(route,'').startswith(('ler-','post-')):routes[route]=code
        else:routes.setdefault(route,code)
Path('arte').mkdir(exist_ok=True)
generated=set()
def banner(code,title,covers):
    path=Path('arte')/(code+'.jpg')
    im=Image.new('RGB',(960,504),'#12233b')
    d=ImageDraw.Draw(im)
    for x in range(960):d.line((x,0,x,504),(16+int(x*.025),42-int(x*.016),65+int(x*.017)))
    font=next((s for s in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'] if Path(s).exists()),None)
    def face(n):return ImageFont.truetype(font,n) if font else ImageFont.load_default(n)
    if (base/'icon-192.png').exists():
        logo=Image.open(base/'icon-192.png').convert('RGBA').resize((84,84))
        im.paste(logo,(48,48),logo)
    d.text((152,73),'Universo Gryphon',font=face(31),fill='#85d7ff')
    clean=' '.join(title.split())[:50];lines=['']
    for word in clean.split():
        if len(lines[-1]+word)>19 and lines[-1]:lines.append('')
        lines[-1]+=' '+word
    d.multiline_text((35,160),'\n'.join(lines)[:72],font=face(42),fill='white',spacing=7)
    for i,url in enumerate(covers[:4]):
        try:
            if not valid(url):continue
            h=urlparse(url).hostname
            if h=='www.universogryphon.com.br' and re.fullmatch(r'/covers/[\w.-]+',urlparse(url).path):
                data=(base/urlparse(url).path[1:]).read_bytes()
            elif h in {'images-na.ssl-images-amazon.com','m.media-amazon.com','i.discogs.com','i.scdn.co','image.tmdb.org','yasqxdskeawmpexwwmjj.supabase.co','i.ytimg.com','cdn.cloudflare.steamstatic.com','shared.fastly.steamstatic.com'}:
                data=subprocess.check_output(['curl','-fsS','--max-time','6','--max-filesize','5000000',url])
            else:continue
            art=Image.open(io.BytesIO(data));art.thumbnail((174,206))
            x=560+190*(i%2);y=32+222*(i//2)
            im.paste(art,(x+(174-art.width)//2,y+(206-art.height)//2))
        except Exception:continue
    d.text((52,427),'nogrifo.com.br',font=face(25),fill='#85d7ff')
    im.save(path,quality=87)
    generated.add(code)
    return ng+str(path)+'?v='+hashlib.sha256(path.read_bytes()).hexdigest()[:10]
index=read(base/'previas.json',{})
assert len(index)>100
works=rows('works?published=eq.true&select=id,title,kind,collected,genres&order=id')
series=json.loads(subprocess.check_output(['node','--input-type=module','-e',"""import {shelves} from './leituras.js';let s='';for await(const b of process.stdin)s+=b;console.log(JSON.stringify(shelves(JSON.parse(s)).filter(g=>g.volumes)))"""],cwd=base,input=json.dumps([w for w in works if w['collected'] and w['kind'] in ['Livro','HQ','Mangá']]).encode()))
entries={};extra_versions={};extra_cards={}
for route,p in index.items():
    raw=(base/p/'index.html').read_text()
    def prop(n):return html.unescape(re.search('<meta property="og:'+n+'" content="([^"]*)"',raw)[1])
    if route.startswith('extras/'):
        version=re.search(r'<meta name="ug-version" content="([0-9]+)">',raw)
        if version:extra_versions['#'+unquote(route)]=version[1]
    img=prop('image')
    if img==host+p+'capa.jpg':img+='?v='+hashlib.sha256((base/p/'capa.jpg').read_bytes()).hexdigest()[:10]
    entries['#'+unquote(route)]=[prop('title'),prop('description'),img]
members={}
for g in series:
    w=next((v['work'] for v in g['volumes'] if '#obra/'+v['work']['id'] in entries),None)
    if not w:continue
    members['#obra/series:'+g['key']]={v['work']['id']:v['number'] for v in g['volumes']}
    entries['#obra/series:'+g['key']]=[g['name'],str(len(g['volumes']))+' '+g['unit']+' · '+w['kind'],entries['#obra/'+w['id']][2]]
for pick in rows('picks?select=id,work_id,quote&order=id'):
    w=entries.get('#obra/'+pick['work_id'])
    if w:entries['#escolhas/'+pick['id']]=['Grifo nosso · '+w[0],pick['quote'] or w[1],w[2]]
def encoded(route):
    if route.startswith('#obra/'):return '#obra/'+quote(route[6:],safe="!'()*-._~")
    return route
for code,r in managed.items():
    target=r.get('target') or ''
    row=entries.get(unquote(target))
    dest=encoded(unquote(target)) if row else target
    if row:register(code,dest,*row)
    else:
        title=r['title']
        covers=edits.get(code,{}).get('covers') or []
        if not covers and r['kind']=='list':
            for w in works:
                if not w['collected']:continue
                if code=='lps-sem-infantil' and w['kind']=='LP' and 'Infantil' not in (w['genres'] or []) or code=='mangas' and w['kind']=='Mangá' or code=='livros-livro' and w['kind']=='Livro':
                    if '#obra/'+w['id'] not in entries:continue
                    covers.append(entries['#obra/'+w['id']][2])
                    if len(covers)==4:break
        register(code,dest,title,'Seleção de Fábio Souza · Universo Gryphon' if r['kind']=='list' else 'Encontra lá no Grifo · Universo Gryphon',banner(code,title,covers))
for target,(title,desc,img) in sorted(entries.items(),key=lambda it:('series:' not in it[0],it[0])):
    route=encoded(target)
    if route in routes and not routes[route].startswith(('post-','ler-')):
        if route in reserved and reserved[route]!=routes[route] and reserved[route] not in managed:register(reserved[route],route,title,desc,img)
        continue
    code=allocate(route,'carteiro' if title=='Um jogo de carteiro' else title)
    register(code,route,title,desc,img);routes[route]=code
route='#analises?arquivo=acervo'
register(allocate(route,'acervo-videos'),route,'Acervo de vídeos','Entrevistas, apresentações e análises',banner('acervo-videos','Acervo de vídeos',[]))
feed=read(sys.argv[2],{}) if len(sys.argv)>2 else request('https://raw.githubusercontent.com/Gryphon13/biblioteca-jogos/edicoes/data/portal.json')
sources=feed['items']+rows('pinned_news?select=*&order=url')+rows('ug_editorial_links?select=*&order=url')
for r in sources:
    url=r['url']
    if not valid(url):continue
    vid=bool(r.get('video'));note=r.get('annotation') or {}
    token=ident(url);route=('#analises' if vid else '#inicio')+'?ref='+token
    title=note.get('headline') or r['title']
    image=note.get('image') or r.get('image')
    code=allocate(route,('video-' if vid else 'ler-')+title[:30]+'-'+token[:6])
    register(code,route,title,r['source'],image,url,note.get('phrase',''))
    media[token]=[url,title,r['source'],image,vid,r.get('date')]
def esc(s):return html.escape(str(s),quote=True)
def output(code,original,row):
    route,title,desc,image,source,note=row
    change=edits.get(original,{})
    title=change.get('heading') or title
    desc=change.get('summary') or desc or title
    image=change.get('picture') or image
    if not valid(image) or image.endswith('icon-512.png'):
        warnings[code]='Sem capa própria'
        image=ng+'arte/'+('noticias' if route.startswith('#inicio?ref') else 'indica')+'.jpg'
    fields={'title':title,'description':' '.join(desc.split())[:240],'image':image,'url':ng+code+'/','type':'article','site_name':'Universo Gryphon'}
    tags='\n'.join('<meta property="og:'+k+'" content="'+esc(v)+'">' for k,v in fields.items())
    tags+='\n<meta name="twitter:card" content="summary_large_image"><meta name="twitter:image" content="'+esc(image)+'">'
    tags+='\n<meta name="ug-code" content="'+esc(original)+'">'
    doc=re.sub(r'<title>.*?<link rel="icon"',lambda m:'<title>'+esc(title)+'</title>\n'+tags+'\n<link rel="icon"',tpl,flags=re.S)
    if original not in managed:
        doc=doc.replace('<title>','<meta name="ug-route" content="'+esc(route)+'"><title>').replace('/go.js','/direto.js?v=144')
        if route in extra_versions:
            # O botão só usa o atalho se o cartão reproduz a prévia desta edição.
            if [fields[k] for k in ('title','description','image')]==entries[route]:
                extra_cards[code]=extra_versions[route]
        doc=doc.replace('href="'+host+'"','href="'+esc(host+route)+'"').replace('Ir para a página inicial','Abrir no Universo Gryphon')
    else:doc=doc.replace('/go.js','/go.js?v=128')
    Path(code).mkdir(exist_ok=True)
    (Path(code)/'index.html').write_text(doc)
details={}
for code,row in cards.items():
    dest=row[0]
    change=edits.get(code,{})
    alias=change.get('alias')
    if alias and alias!=code:
        if alias in managed or alias in blocked or alias in taken and reserved.get('alias:'+alias)!=code:warnings[code]='Nome já utilizado'
        else:
            reserved['alias:'+alias]=code;taken.add(alias)
            if dest:routes[dest]=alias
    output(code,code,row)
    details[code]=[row[1],row[2][:240],row[3],row[5],change.get('updated')]
    if code not in managed:
        route=unquote(dest)
        details[code].append(route)
        if route in members:details[code].append(members[route])
for key,code in reserved.items():
    if key.startswith('alias:') and code in cards and key[6:] not in cards:
        output(key[6:],code,cards[code])
for token,row in media.items():
    code=routes[('#analises' if row[4] else '#inicio')+'?ref='+token]
    if not valid(row[3]):row[3]=''
    Path('midia').mkdir(exist_ok=True)
    save('midia/'+token+'.json',row)
# Manter links de edições anteriores e retirar somente as prévias de conteúdo despublicado.
removed=(set(old.get('codes',[]))|set(old.get('aliases',{})))-cards.keys()-{k[6:] for k,v in reserved.items() if k.startswith('alias:') and v in cards}
for code in removed:
    page=Path(code)/'index.html'
    if re.fullmatch('[a-z0-9-]{1,60}',code) and page.exists() and 'ug-code' in page.read_text() and code not in blocked:
        if 'name="ug-route" content="#' in page.read_text() and '?ref=' in page.read_text():continue
        page.write_text(tpl)
# Uma imagem pode sobreviver à página ou ficar para trás quando o destino
# passa a usar a foto da obra. Incluir pautas já ausentes do catálogo anterior.
fixed={'inicio','noticias','indica','acervo-videos'}
for path in Path('arte').glob('*.jpg'):
    code=path.stem
    if code in generated or code in fixed or path.is_symlink():continue
    if code in removed or re.fullmatch(r'post-[0-9a-f]{8}(?:-[0-9]+)?',code):
        if 'inicio' not in generated:banner('inicio','Universo Gryphon',[])
        path.write_bytes(Path('arte/inicio.jpg').read_bytes())
save('reservas.json',reserved)
# Uma campanha pode compartilhar destino com outras. Cada código precisa de página própria.
for code in managed:
    if code not in cards or not (Path(code)/'index.html').is_file():
        raise ValueError('Falta a prévia do atalho '+code)
save('catalogo.json',{'extraVersions':extra_cards,'routes':routes,'codes':sorted(cards),'warnings':warnings,'aliases':{k[6:]:c for k,c in reserved.items() if k.startswith('alias:') and c in cards}})
save('detalhes.json',details)
print(len(cards),'cartões,',len(media),'links de mídia,',len(warnings),'avisos')
