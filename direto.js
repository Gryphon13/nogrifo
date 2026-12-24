function androidSource(ref){
  const apps={
    'com.whatsapp':'whatsapp','com.whatsapp.w4b':'whatsapp',
    'com.instagram.android':'instagram','com.instagram.lite':'instagram',
    'com.facebook.katana':'facebook','com.facebook.lite':'facebook',
    'com.google.android.youtube':'youtube','com.google.android.googlequicksearchbox':'google'
  };
  const id=ref.hostname.toLowerCase();
  return !ref.username&&!ref.password&&!ref.port&&Object.hasOwn(apps,id)?apps[id]:'outros';
}
// Destinos gerados a partir de conteúdo público. Nunca aceita um destino na URL.
const route=document.querySelector('meta[name="ug-route"]').content;
if(/^#(obra|escolhas|extras|contraponto\/ler)\/[^#?]+$|^#(analises|inicio)\?(arquivo=acervo|ref=[a-f0-9]{16})$/.test(route)){
  const u=new URL('https://www.universogryphon.com.br/'),args=new URLSearchParams(location.search);
  const tag=args.get('via'),group=args.get('g');
  if(['leitor','grifo','wa'].includes(tag))u.searchParams.set('via',tag);
  const channels={qr:'qr',ig:'instagram',fb:'facebook',yt:'youtube',ss:'substack',wa:'whatsapp'};
  if(Object.hasOwn(channels,tag)){
    u.searchParams.set('utm_source',channels[tag]);
    if(tag==='ig')u.searchParams.set('utm_content','ig-gryphon');
    if(tag!=='wa')u.searchParams.set('via','grifo');
  }
  if(!u.searchParams.has('utm_source')){
    const source=args.get('utm_source');
    if([...Object.values(channels),'google','busca','outros'].includes(source))u.searchParams.set('utm_source',source);
    else if(document.referrer){
      try{
        const ref=new URL(document.referrer),host=ref.hostname;
        const sites={instagram:['instagram.com'],facebook:['facebook.com','fb.com'],whatsapp:['whatsapp.com','wa.me'],
          youtube:['youtube.com','youtu.be'],substack:['substack.com'],google:['google.com','google.com.br'],busca:['bing.com','duckduckgo.com','search.yahoo.com']};
        const key=ref.protocol==='android-app:'?androidSource(ref):Object.keys(sites).find(k=>sites[k].some(s=>host===s||host.endsWith('.'+s)));
        if(key)u.searchParams.set('utm_source',key);
        else if(!['www.universogryphon.com.br','universogryphon.com.br','nogrifo.com.br'].includes(host))u.searchParams.set('utm_source','outros');
      }catch{}
    }
  }
  if(tag==='wa'&&/^[a-f0-9]{12}$/.test(group))u.searchParams.set('g',group);
  u.hash=route;location.replace(u.href);
}
