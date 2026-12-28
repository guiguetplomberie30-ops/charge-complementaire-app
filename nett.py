"""Texte affiché -> texte à dire, avant la voix de synthèse."""
import re
U={'LG','TCL','AEG','CTA','MDV','CTC','NIBE'}
# ~  <  >  +  ohm
M={'fr':('environ','moins de','plus de','plus','ohms'),'en':('about','less than','more than','plus','ohms'),'es':('aproximadamente','menos de','más de','más','ohmios'),'pt':('cerca de','menos de','mais de','mais','ohms'),'de':('etwa','weniger als','mehr als','plus','Ohm'),'it':('circa','meno di','più di','più','ohm'),'nl':('ongeveer','minder dan','meer dan','plus','ohm'),'pl':('około','mniej niż','więcej niż','plus','omów'),'ro':('aproximativ','mai puțin de','mai mult de','plus','ohmi'),'tr':('yaklaşık','küçük','büyük','artı','ohm'),'ru':('около','меньше','больше','плюс','ом'),'ar':('حوالي','أقل من','أكثر من','زائد','أوم'),'zh':('约','小于','大于','加','欧姆'),'ja':('約','未満','超','プラス','オーム'),'ko':('약','미만','초과','플러스','옴'),'vi':('khoảng','nhỏ hơn','lớn hơn','cộng','ôm'),'hi':('लगभग','से कम','से अधिक','प्लस','ओम'),'id':('sekitar','kurang dari','lebih dari','plus','ohm')}
C={'fr':'zéro un deux trois quatre cinq six sept huit neuf','en':'zero one two three four five six seven eight nine','es':'cero uno dos tres cuatro cinco seis siete ocho nueve','pt':'zero um dois três quatro cinco seis sete oito nove','de':'null eins zwei drei vier fünf sechs sieben acht neun','it':'zero uno due tre quattro cinque sei sette otto nove','nl':'nul een twee drie vier vijf zes zeven acht negen','pl':'zero jeden dwa trzy cztery pięć sześć siedem osiem dziewięć','ro':'zero unu doi trei patru cinci șase șapte opt nouă','tr':'sıfır bir iki üç dört beş altı yedi sekiz dokuz','ru':'ноль один два три четыре пять шесть семь восемь девять','ar':'صفر واحد اثنان ثلاثة أربعة خمسة ستة سبعة ثمانية تسعة','zh':'零 一 二 三 四 五 六 七 八 九','ja':'ゼロ いち に さん よん ご ろく なな はち きゅう','ko':'공 일 이 삼 사 오 육 칠 팔 구','vi':'không một hai ba bốn năm sáu bảy tám chín','hi':'शून्य एक दो तीन चार पांच छह सात आठ नौ','id':'nol satu dua tiga empat lima enam tujuh delapan sembilan'}
L={'ar':'إيه بي سي دي إي إف جي إتش آي جيه كيه إل إم إن أو بي كيو آر إس تي يو في دبليو إكس واي زد','hi':'ए बी सी डी ई एफ जी एच आई जे के एल एम एन ओ पी क्यू आर एस टी यू वी डब्ल्यू एक्स वाई ज़ेड'}
# un code se lit signe par signe : E261 -> E, deux six un ; un ou deux chiffres se lisent comme un nombre
def code(t,l):
    c=C[l].split();sp='、' if l in('ja','zh') else ' '
    t=re.sub(r'(?<![A-Za-z])([A-Za-z]{1,3})(?=[-.]?\d)',lambda m:' '.join(m.group(1).upper())+' \x01',t)
    t=re.sub(r'(?<=\d)([A-Za-z])(?![A-Za-z])',lambda m:', '+m.group(1).upper(),t)
    t=re.sub(r'(?<=\d)[.](?=\d)',', ',t); t=re.sub(r'(?<=\d)-(?=\w)',', ',t)
    t=re.sub(r'(\x01)?(\d+)',lambda m:sp.join(c[int(d)] for d in m.group(2)) if m.group(1) or len(m.group(2))>2 or len(m.group(2))==1 or m.group(2)[0]=='0' or l in ('ar','hi','ko','ja','tr','vi','ru','pl','ro','nl','id') else m.group(2),t).replace('\x01','')
    if l in L: t=re.sub(r'(?<![A-Za-z])[A-Z]{1,3}(?![A-Za-z])',lambda m:' '.join(L[l].split()[ord(x)-65] for x in m.group(0)),t)
    return t
def nett(t,l,k):
    if k==0:
        t=' '.join(w if w.strip('.') in U else (w[0]+w[1:].lower() if len(w.strip('.'))>3 else w) for w in t.split(' '))
    if k==1: t=code(t,l) if len(t)<60 else t
    
    else: t=re.sub(r'(?<![A-Za-z\d])([A-Z]{1,3})(?=\d{1,3}(?!\w))',lambda x:' '.join(x.group(1))+' ',t)
    m=M[l]
    t=re.sub(r'<\s*[~≈]',' < ',t); t=re.sub(r'[~≈]\s*(?=\d)',f' {m[0]} ',t)
    if l in ('ja','ko','hi'): t=re.sub(r'([<>])\s*([-\d.,]+\s*[^\s,.;:。]*)',lambda x:f" {x.group(2)} {m[1] if x.group(1)=='<' else m[2]} ",t)
    t=t.replace('<',f' {m[1]} ').replace('>',f' {m[2]} ').replace('±',f' {m[3]} / ').replace(' + ',f' {m[3]} ').replace('Ω',f' {m[4]} ').replace('\u200f','').replace('\u090b','रि')
    for a,b in {'؛':'،','،,':'،','→':', ','↔':' - ','≈':'~','−':'-','–':'-','—':', ','×':'x','“':'','”':'','„':'','…':'.','·':' ','•':' ','²':'2','³':'3','：':': ','；':'; ','，':', ','（':', ','）':', ','、':'、'}.items(): t=t.replace(a,b)
    t=re.sub(r'\s*([,;:،])(\s*[,;:،.])+',lambda m:'. ' if '.' in m.group(0) else ', ',t)
    t=re.sub(r'\s+',' ',t).strip(' ,;:')
    return t
