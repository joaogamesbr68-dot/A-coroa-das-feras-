"""Download opcional de referências privadas, somente quando autorizado. Sem contornar bloqueios."""
import json, urllib.request, pathlib, hashlib
root=pathlib.Path(__file__).resolve().parent
out=root/'imagens'; out.mkdir(exist_ok=True)
results=[]
for r in json.loads((root/'reference_spec.json').read_text(encoding='utf-8')):
    if 'image_url' not in r: continue
    try:
        req=urllib.request.Request(r['image_url'],headers={'User-Agent':'ACF-reference-study/1.0'})
        with urllib.request.urlopen(req,timeout=15) as f:
            typ=f.headers.get_content_type(); data=f.read(20_000_001)
        ext={'image/jpeg':'.jpg','image/png':'.png','image/webp':'.webp'}.get(typ)
        if not ext or len(data)>20_000_000 or not data: raise ValueError('Formato ou tamanho inválido')
        if not (data.startswith(b'\xff\xd8\xff') if ext=='.jpg' else data.startswith(b'\x89PNG\r\n\x1a\n') if ext=='.png' else data[:4]==b'RIFF' and data[8:12]==b'WEBP'): raise ValueError('Assinatura inválida')
        target=out/(r['id']+ext); target.write_bytes(data)
        results.append({'id':r['id'],'status':'DOWNLOADED','file':str(target.relative_to(root)),'sha256':hashlib.sha256(data).hexdigest()})
    except Exception as exc:
        results.append({'id':r['id'],'status':'FAILED','reason':str(exc)})
    print(results[-1])
(root/'download_report.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf-8')
raise SystemExit(1 if any(x['status']=='FAILED' for x in results) else 0)
