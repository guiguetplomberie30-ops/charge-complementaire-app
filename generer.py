import json,sys,os,io,wave,subprocess
from piper import PiperVoice, SynthesisConfig
k=int(sys.argv[1]);m=json.load(open('/tmp/tts/list.json'));d='/tmp/tts/siwis-medium/fr_FR-siwis-medium.onnx'
V=PiperVoice.load(d,config_path=d+'.json')
for i,(h,t) in enumerate(m.items()):
    o=f'/tmp/tts/audio/{h}.mp3'
    if i%2!=k or os.path.exists(o): continue
    b=io.BytesIO();w=wave.open(b,'wb');V.synthesize_wav(t,w,syn_config=SynthesisConfig(length_scale=1.05));w.close()
    subprocess.run(['ffmpeg','-v','error','-y','-i','-','-ac','1','-b:a','32k',o+'.t.mp3'],input=b.getvalue(),check=True);os.rename(o+'.t.mp3',o)
print('fini',k)
