"""Retire d'une voix les morceaux que l'appli ne dit plus (textes corrigés ou supprimés), pour gagner de la place.
Usage : python3 allege.py DOSSIER_LISTES DEPOT_PUBLIC [--fait]   (listes de l'appli à jour, voix/listes.js ; sans --fait : compte seulement)"""
import json,os,sys
from fusion import lit,ecrit
li,r=sys.argv[1:3];fait='--fait' in sys.argv;T=0
for v in sorted(os.listdir(f'{r}/voix')):
    p=f'{li}/{v[:2]}.json'
    if not os.path.exists(p):continue
    m=set(json.load(open(p)));assert len(m)>5000
    n=t=0
    for f in os.listdir(f'{r}/voix/{v}'):
        q=f'{r}/voix/{v}/{f}';S=lit(q);K={d:b for d,b in S.items() if d in m or d[0]=='#'}
        if len(K)<len(S):
            n+=len(S)-len(K);t+=sum(map(len,S.values()))-sum(map(len,K.values()))
            if fait:ecrit(q,K)
    T+=t;print(v,n,'morceaux',t//1000,'ko')
print('total',T//1000,'ko')
