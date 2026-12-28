"""Ne garde dans listes/LANGUE.json que les morceaux absents d'une voix déjà en ligne, et y ajoute les nombres (nombres.py).
Usage : python manque.py LANGUE DOSSIER_VOIX_EXISTANTE"""
import json,os,struct,sys
ICI=os.path.dirname(os.path.abspath(__file__))
def ids(d):
    s=set()
    for f in os.listdir(d):
        with open(f'{d}/{f}','rb') as h:n=struct.unpack('<I',h.read(4))[0];s|=set(json.loads(h.read(n)))
    return s
if __name__=='__main__':
    from nombres import nombres
    l,d=sys.argv[1:3];p=f'{ICI}/listes/{l}.json';m={**json.load(open(p)),**nombres(l)};h=ids(d)
    assert len(h)>5000,'voix existante mal lue'
    r={k:v for k,v in m.items() if k not in h};json.dump(r,open(p,'w'),ensure_ascii=False);print(l,len(m),'demandés',len(r),'à enregistrer',sum(len(v[0]) for v in r.values()),'signes')
