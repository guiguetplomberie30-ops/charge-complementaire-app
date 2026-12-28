"""Réenregistre quelques morceaux et les met à la place des anciens dans une langue déjà rangée.
Usage : python remplace.py LANGUE LISTE.json DOSSIER_MODELE DOSSIER_LANGUE VOIX [COEURS]"""
import json,os,struct,sys,multiprocessing as mp
import voix
if __name__=='__main__':
    l,li,md,out,v=sys.argv[1:6];c=int(sys.argv[6]) if len(sys.argv)>6 else 4;m=list(json.load(open(li)).items())
    with mp.get_context('spawn').Pool(c,voix.init,(l,md,v)) as p:R={d:b for d,b in p.imap_unordered(voix.un,m,4) if b}
    F={}
    for d in R:F.setdefault(voix.fichier(d),[]).append(d)
    for f,D in F.items():
        p=f'{out}/{f}.bin';S={}
        if os.path.exists(p):
            b=open(p,'rb').read();n=struct.unpack('<I',b[:4])[0];S={d:b[4+n+o:4+n+o+k] for d,(o,k) in json.loads(b[4:4+n]).items()}
        for d in D:S[d]=R[d]
        j={};o=0
        for d in S:j[d]=[o,len(S[d])];o+=len(S[d])
        h=json.dumps(j,separators=(',',':')).encode();open(p,'wb').write(struct.pack('<I',len(h))+h+b''.join(S.values()))
    print(l,len(R),'morceaux remplacés sur',len(m))
