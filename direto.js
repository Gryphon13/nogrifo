// Destinos gerados a partir de conteúdo público. Nunca aceita um destino na URL.
const route=document.querySelector('meta[name="ug-route"]').content;
if(/^#(obra|escolhas|contraponto\/ler)\/[^#?]+$|^#(analises|inicio)\?(arquivo=acervo|ref=[a-f0-9]{16})$/.test(route)){
  const u=new URL('https://www.universogryphon.com.br/'),args=new URLSearchParams(location.search);
  const tag=args.get('via'),group=args.get('g');
  if(['leitor','grifo','wa'].includes(tag))u.searchParams.set('via',tag);
  const channels={qr:'qr',ig:'instagram',fb:'facebook',yt:'youtube',ss:'substack',wa:'whatsapp'};
  if(Object.hasOwn(channels,tag)){
    u.searchParams.set('utm_source',channels[tag]);
    if(tag!=='wa')u.searchParams.set('via','grifo');
  }
  if(tag==='wa'&&/^[a-f0-9]{12}$/.test(group))u.searchParams.set('g',group);
  u.hash=route;location.replace(u.href);
}
