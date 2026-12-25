"""Enregistre les morceaux d'une langue (listes/LANGUE.json, tiré de window.__clipList) avec Supertonic 3 et les range en 1600 fichiers.
Usage : python voix.py LANGUE DOSSIER_MODELE DOSSIER_SORTIE [VOIX] [COEURS] [NOMBRE]"""
import json,os,sys,struct,time,multiprocessing as mp
import numpy as np
from nett import nett
ICI=os.path.dirname(os.path.abspath(__file__));N=1600
def fichier(d):
    h=0
    for c in d:h=(h*31+ord(c))&0xffffffff
    return h%N
def mp3(w,k,sr=44100):
    import lameenc
    from scipy.signal import resample_poly
    w=np.squeeze(w).astype('float32');a=np.abs(w);s=max(.01,a.max()*.02);i=np.flatnonzero(a>s)
    if len(i):w=w[max(0,i[0]-2200):i[-1]+3500]
    w=resample_poly(w,80,147) if sr==44100 else w;w=np.concatenate([w,np.zeros(int(24000*(.02 if k==0 else .25)),'float32')])
    e=lameenc.Encoder();e.set_bit_rate(24);e.set_in_sample_rate(24000);e.set_out_sample_rate(24000);e.set_channels(1);e.set_quality(2);e.silence()
    return bytes(e.encode((np.clip(w,-1,1)*32767).astype('<i2').tobytes())+e.flush())
def init(l,d,v):
    global T,S,L
    L=l
    if l=='zh':
        from chinois import Zh
        T=Zh(d);return
    from supertonic import TTS
    T=TTS(model_dir=d,auto_download=False,intra_op_num_threads=1,inter_op_num_threads=1);S=T.get_voice_style(voice_name=v);L=l
def un(x):
    d,(t,k)=x;t=nett(t,L,k)
    if L=='zh':return d,mp3(T.dit(t),k,24000)
    for e in range(3):
        try:
            w,_=T.synthesize(t,voice_style=S,lang=L,total_steps=8);return d,mp3(w,k)
        except ValueError as z:
            m=[c for c in t if repr(c) in str(z)]
            if not m:break
            t=''.join(c for c in t if c not in m)
    return d,None
if __name__=='__main__':
    l,md,out=sys.argv[1:4];v=sys.argv[4] if len(sys.argv)>4 else 'F1';c=int(sys.argv[5]) if len(sys.argv)>5 else 4
    m=list(json.load(open(f'{ICI}/listes/{l}.json')).items())
    if len(sys.argv)>6:m=m[::max(1,len(m)//int(sys.argv[6]))]
    a=time.time();R={};rate=[]
    with mp.get_context('spawn').Pool(c,init,(l,md,v)) as p:
        for i,(d,b) in enumerate(p.imap_unordered(un,m,8)):
            if b:R[d]=b
            else:rate.append(d)
            if i%1000==0:print(l,i,len(m),round(time.time()-a),'s',flush=True)
    F={}
    for d in sorted(R):F.setdefault(fichier(d),[]).append(d)
    os.makedirs(out,exist_ok=True)
    for f,D in F.items():
        j={};o=0
        for d in D:j[d]=[o,len(R[d])];o+=len(R[d])
        h=json.dumps(j,separators=(',',':')).encode();open(f'{out}/{f}.bin','wb').write(struct.pack('<I',len(h))+h+b''.join(R[d] for d in D))
    print(l,'fait',len(R),'ratés',rate,round(sum(map(len,R.values()))/1e6,1),'Mo',round(time.time()-a),'s')
