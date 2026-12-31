import json, os, sys
from datetime import datetime, timezone
import requests
TOKEN=os.environ.get('SPTRANS_TOKEN','').strip()
if not TOKEN:
    print('Secret SPTRANS_TOKEN ausente'); sys.exit(1)
API='https://api.olhovivo.sptrans.com.br/v2.1'
LINHAS=[('4031',10),('5142',10),('4222',10),('314J',10)]
s=requests.Session()
r=s.post(API+'/Login/Autenticar',params={'token':TOKEN},timeout=30)
print('auth',r.status_code)
if r.text.strip().lower()!='true':
    print('Token recusado'); sys.exit(1)
def get(path,**params):
    r=s.get(API+path,params=params,timeout=30); r.raise_for_status(); return r.json()
out={'atualizado_em':datetime.now(timezone.utc).isoformat(),'linhas':[]}
for letreiro,tipo in LINHAS:
    found=get('/Linha/Buscar',termosBusca=letreiro)
    cands=[l for l in found if str(l.get('lt'))==letreiro and int(l.get('tl',0))==tipo]
    sentidos=[]
    for l in sorted(cands,key=lambda x:x.get('sl',0)):
        destino=l.get('ts') if l.get('sl')==1 else l.get('tp')
        origem=l.get('tp') if l.get('sl')==1 else l.get('ts')
        try:
            pos=get('/Posicao/Linha',codigoLinha=l['cl'])
            veiculos=pos.get('vs') or []
            hr=pos.get('hr')
        except Exception as e:
            veiculos=[]; hr=None; print(letreiro,l['cl'],'erro posicao',e)
        print(letreiro,'cl',l['cl'],'sl',l['sl'],'->',destino,'veiculos',len(veiculos))
        sentidos.append({'cl':l['cl'],'sl':l['sl'],'origem':origem,'destino':destino,'hr':hr,'veiculos':veiculos})
    out['linhas'].append({'letreiro':f'{letreiro}-{tipo}','sentidos':sentidos})
with open('dados.json','w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=1)
print('gravado dados.json')
