import json, os, sys, unicodedata
from datetime import datetime, timezone
import requests
TOKEN=os.environ.get('SPTRANS_TOKEN','').strip()
if not TOKEN:
    print('Secret SPTRANS_TOKEN ausente'); sys.exit(1)
API='https://api.olhovivo.sptrans.com.br/v2.1'
s=requests.Session()
r=s.post(API+'/Login/Autenticar',params={'token':TOKEN},timeout=30)
print('auth',r.status_code)
if r.text.strip().lower()!='true':
    print('Token recusado'); sys.exit(1)
def get(path,**params):
    r=s.get(API+path,params=params,timeout=30); r.raise_for_status(); return r.json()
def norm(x):
    return ''.join(c for c in unicodedata.normalize('NFD',x or '') if not unicodedata.combining(c)).upper()
lines=get('/Linha/Buscar',termosBusca='4031')
cands=[l for l in lines if str(l.get('lt'))=='4031' and int(l.get('tl',0))==10]
line=next((l for l in cands if 'MADALENA' in norm(l.get('ts') if l.get('sl')==1 else l.get('tp'))),cands[0] if cands else None)
if not line:
    print('Linha nao encontrada'); sys.exit(1)
# Previsao/Linha traz todos os pontos atendidos com veiculos previstos
prev=get('/Previsao/Linha',codigoLinha=line['cl'])
ps=prev.get('ps') or []
print('pontos na previsao da linha:',len(ps))
for p in ps: print(p.get('cp'),p.get('np'),len(p.get('vs') or []))
pontos=[]
for p in ps:
    pontos.append({'parada':{'cp':p.get('cp'),'np':p.get('np'),'ed':'','py':p.get('py'),'px':p.get('px')},
                   'veiculos':p.get('vs') or []})
out={'atualizado_em':datetime.now(timezone.utc).isoformat(),'hr':prev.get('hr'),'linha':line,'pontos':pontos}
with open('dados.json','w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=1)
print('gravado dados.json com',len(pontos),'pontos')

# Diagnóstico (sem token): posições e busca de parada
try:
    pos=get('/Posicao/Linha',codigoLinha=line['cl'])
    print('posicao veiculos sentido escolhido:',len(pos.get('vs') or []), 'hr',pos.get('hr'))
except Exception as e: print('posicao erro',e)
for cand in cands:
    try:
        pos=get('/Posicao/Linha',codigoLinha=cand['cl'])
        print('posicao cl',cand['cl'],'sl',cand['sl'],'veiculos',len(pos.get('vs') or []))
    except Exception as e: print('posicao cand erro',e)
for termo in ['Casa Grande','CASA GRANDE']:
    try:
        found=get('/Parada/Buscar',termosBusca=termo)
        print('parada buscar',termo,len(found) if isinstance(found,list) else type(found))
        for f in (found or [])[:20]: print(' parada',f)
    except Exception as e: print('parada buscar erro',e)
