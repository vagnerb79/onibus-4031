import json, os, sys, unicodedata
from datetime import datetime, timezone
import requests

TOKEN = os.environ.get('SPTRANS_TOKEN','').strip()
if not TOKEN:
    print('Secret SPTRANS_TOKEN ausente'); sys.exit(1)
API='https://api.olhovivo.sptrans.com.br/v2.1'
s=requests.Session()
r=s.post(API+'/Login/Autenticar', params={'token':TOKEN}, timeout=30)
print('auth', r.status_code, r.text[:20])
if r.text.strip().lower()!='true':
    print('Token recusado'); sys.exit(1)
def get(path, **params):
    r=s.get(API+path, params=params, timeout=30); r.raise_for_status(); return r.json()
def norm(x):
    return ''.join(c for c in unicodedata.normalize('NFD', x or '') if not unicodedata.combining(c)).upper()
lines=get('/Linha/Buscar', termosBusca='4031')
cands=[l for l in lines if str(l.get('lt'))=='4031' and int(l.get('tl',0))==10]
line=next((l for l in cands if 'MADALENA' in norm(l.get('ts') if l.get('sl')==1 else l.get('tp'))), cands[0] if cands else None)
if not line:
    print('Linha nao encontrada'); sys.exit(1)
stops=get('/Parada/BuscarParadasPorLinha', codigoLinha=line['cl'])
casa=[p for p in stops if 'CASA GRANDE' in norm((p.get('np') or '')+' '+(p.get('ed') or ''))]
out={'atualizado_em':datetime.now(timezone.utc).isoformat(),'linha':line,'pontos':[]}
for p in casa:
    try:
        prev=get('/Previsao', codigoParada=p['cp'], codigoLinha=line['cl'])
    except Exception as e:
        prev={'erro':str(e)}
    out['pontos'].append({'parada':p,'previsao':prev})
with open('dados.json','w',encoding='utf-8') as f:
    json.dump(out,f,ensure_ascii=False,indent=1)
print('pontos Casa Grande:',len(casa))
for p in casa: print(p)
