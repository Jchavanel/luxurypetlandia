from pathlib import Path
import json, urllib.request, re, mimetypes
from urllib.parse import urlparse
base=Path(__file__).resolve().parent
html=base/'index.html'; manifest=base/'catalogo.json'; products=json.loads(manifest.read_text(encoding='utf-8'))
folder=base/'fotos'; folder.mkdir(exist_ok=True)
for p in products:
 for i,url in enumerate(p['photoSources']):
  try:
   req=urllib.request.Request(url,headers={'User-Agent':'Mozilla/5.0','Accept':'image/*'})
   with urllib.request.urlopen(req,timeout=18) as r:
    mime=r.headers.get_content_type(); data=r.read(15_000_001)
   if not mime.startswith('image/') or len(data)>15_000_000 or len(data)<500: raise ValueError('Respuesta no válida')
   ext={'image/jpeg':'.jpg','image/png':'.png','image/webp':'.webp','image/gif':'.gif','image/avif':'.avif'}.get(mime)
   if not ext: raise ValueError('Formato no admitido: '+mime)
   name=p['id']+'-'+str(i+1)+ext; (folder/name).write_bytes(data); p['photos'][i]='fotos/'+name
   print('OK',name)
  except Exception as e: print('NO DESCARGADA',p['id'],i+1,str(e))
s=html.read_text(encoding='utf-8'); start=s.index('const PRODUCTS=')+len('const PRODUCTS='); _,n=json.JSONDecoder().raw_decode(s[start:]); html.with_suffix('.html.bak').write_text(s,encoding='utf-8'); html.write_text(s[:start]+json.dumps(products,ensure_ascii=False)+s[start+n:],encoding='utf-8'); manifest.write_text(json.dumps(products,ensure_ascii=False,indent=2),encoding='utf-8')
print('Terminado. Comprueba imágenes y permisos antes de publicar.')
