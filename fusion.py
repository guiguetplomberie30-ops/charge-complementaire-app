"""Ajoute des morceaux déjà enregistrés (petit dossier LANGUE-f ou -h) dans les dossiers de voix en ligne, sans rien réenregistrer.
Usage : python3 fusion.py DOSSIER_NOUVEAUX DOSSIER_VOIX [DOSSIER_VOIX...]   (ne touche que les langues présentes des deux côtés ; relançable)"""
import json,os,struct,sys
def lit(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[:4])[0];return {d:b[4+n+o:4+n+o+k] for d,(o,k) in json.loads(b[4:4+n]).items()}
def ecrit(p,S):
    j={};o=0
    for d in S:j[d]=[o,len(S[d])];o+=len(S[d])
    h=json.dumps(j,separators=(',',':')).encode();t=p+'.tmp';open(t,'wb').write(struct.pack('<I',len(h))+h+b''.join(S.values()));os.replace(t,p)
if __name__=='__main__':
    src=sys.argv[1];vus=set()
    for r in sys.argv[2:]:
        for v in sorted(os.listdir(src)):
            if not os.path.isdir(f'{r}/{v}'):continue
            vus.add(v);n=t=0
            for f in os.listdir(f'{src}/{v}'):
                if not f.endswith('.bin'):continue
                N=lit(f'{src}/{v}/{f}');p=f'{r}/{v}/{f}';S=lit(p) if os.path.exists(p) else {};a=len(S);S.update(N);ecrit(p,S);n+=len(N);t+=sum(map(len,N.values()))
            print(r,v,n,'morceaux',t//1000,'ko')
    m=set(os.listdir(src))-vus
    if m:print('PAS PLACÉS :',sorted(m))
