"""Chinois : Supertonic ne le parle pas, on prend Kokoro 82M v1.1 zh (Apache 2.0). Mêmes entrées et sorties que voix.py."""
import json,os,re
import numpy as np
A=dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ','ˈA bˈi sˈi dˈi ˈi ˈɛf ʤˈi ˈAʧ ˈI ʤˈA kˈA ˈɛl ˈɛm ˈɛn ˈO pˈi kjˈu ˈɑɹ ˈɛs tˈi jˈu vˈi dˈʌbəlju ˈɛks wˈI zˈi'.split()))
class Zh:
    def __init__(s,d,v='zf_001',th=1):
        import onnxruntime as ort
        from misaki import zh
        o=ort.SessionOptions();o.intra_op_num_threads=th;s.S=ort.InferenceSession(d+'/onnx/model.onnx',o)
        s.V=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/kokoro_zh.json'))['vocab'];s.g=zh.ZHG2P(version='1.1',en_callable=lambda t:t);s.st=np.fromfile(f'{d}/voices/{v}.bin','float32').reshape(-1,1,256)
    def pho(s,t):
        t=re.sub(r'\s*/\s*','、',t);p=''
        for m in re.findall(r'[A-Za-z]+|[^A-Za-z]+',t):p+=(' '+' '.join(A[c] for c in m.upper())+' ') if m[0].isascii() and m[0].isalpha() else (s.g(m)[0] if re.search(r'\w',m) else m)
        return re.sub(r'\s+',' ',p).strip()
    def dit(s,t):
        i=[s.V[c] for c in s.pho(t) if c in s.V][:500]
        return np.squeeze(s.S.run(None,{'input_ids':np.array([[0,*i,0]],'int64'),'style':s.st[min(len(i),509)],'speed':np.array([1.0],'float32')})[0])
