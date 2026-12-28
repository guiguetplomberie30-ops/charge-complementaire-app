"""Dit, voix par voix, combien de pannes passeraient à la voix du téléphone faute d'enregistrement.
Usage : python3 controle.py DOSSIER_LISTES DEPOT_PUBLIC [DEPOT_PUBLIC...]   (listes : voix/listes.js). Code de sortie 1 s'il en manque."""
import json,os,sys
from manque import ids
li,*R=sys.argv[1:];ko=0
for r in R:
    for v in sorted(os.listdir(f'{r}/voix')) if os.path.isdir(f'{r}/voix') else []:
        l=v[:2]
        if not os.path.exists(f'{li}/{l}.json'):continue
        h=ids(f'{r}/voix/{v}');n=sum(k not in h for k in json.load(open(f'{li}/{l}.json')));P=json.load(open(f'{li}/{l}.pannes.json'));p=sum(any(d not in h for d in x[2]) for x in P)
        if n:ko=1;print(f'VOIX {v} : {n} morceaux manquent, {p} pannes sur {len(P)} en voix du téléphone')
print('voix : il manque des enregistrements, voir voix/voix-lot.yml.modele' if ko else 'voix : tout est enregistré');sys.exit(ko)
