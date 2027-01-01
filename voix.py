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
def opus(w,k,sr=44100):
    """Paquets Opus de 60 ms, 24 kHz mono, environ 11 kb/s, chacun précédé de sa taille (2 octets) : l'appli les décode elle-même."""
    import av
    from scipy.signal import resample_poly
    w=np.squeeze(w).astype('float32');a=np.abs(w);s=max(.01,a.max()*.02);i=np.flatnonzero(a>s)
    if len(i):w=w[max(0,i[0]-sr//20):i[-1]+sr//12]
    if sr==44100:w=resample_poly(w,80,147)
    w=np.concatenate([w,np.zeros(int(24000*(.02 if k in(0,4) else .2)),'float32')])
    c=av.CodecContext.create('libopus','w');c.sample_rate=24000;c.format='s16';c.layout='mono';c.bit_rate=12000
    c.options={'application':'voip','frame_duration':'60','vbr':'on','compression_level':'10'};c.open();n=c.frame_size;w=np.pad(w,(0,-len(w)%n));P=[]
    for i in range(0,len(w),n):
        f=av.AudioFrame.from_ndarray((np.clip(w[i:i+n],-1,1)*32767).astype('<i2')[None],format='s16',layout='mono');f.sample_rate=24000;f.pts=i;P+=c.encode(f)
    return b''.join(len(b).to_bytes(2,'little')+b for b in map(bytes,P+c.encode(None)))
def init(l,d,v):
    global T,S,L
    L=l
    if l=='zh':
        from chinois import Zh
        T=Zh(d,v);return
    from supertonic import TTS
    T=TTS(model_dir=d,auto_download=False,intra_op_num_threads=1,inter_op_num_threads=1);S=T.get_voice_style(voice_name=v);L=l
def un(x):
    d,(t,k)=x;t=nett(t,L,k)
    if L=='zh':return d,opus(T.dit(t),k,24000)
    for e in range(3):
        try:
            w,_=T.synthesize(t,voice_style=S,lang=L,total_steps=6);return d,opus(w,k)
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
