"""Nombres et unités dits par morceaux : mêmes clés que sayVal dans src/app.js (« #12 », « #300 », « #,35 », « #+ », « #u°C », « #h9 »).
nombres(LANGUE) -> {clé: [texte à dire, 4]}. Besoin de num2words (sauf zh et hi)."""
import re
from nett import C
UN=['°C','°F','kW','m³/h','L/min','gpm','m/s','ft/s','mm²','AWG','gal','K','L','V','%']
# plus | moins | virgule | heure | unités dans l'ordre de UN
T={
'fr':'plus|moins|virgule|heures|degrés|degrés Fahrenheit|kilowatts|mètres cubes par heure|litres par minute|gallons par minute|mètres par seconde|pieds par seconde|millimètres carrés|A W G|gallons|kelvins|litres|volts|pour cent',
'en':'plus|minus|point|hours|degrees Celsius|degrees Fahrenheit|kilowatts|cubic metres per hour|litres per minute|gallons per minute|metres per second|feet per second|square millimetres|A W G|gallons|kelvins|litres|volts|percent',
'es':'más|menos|coma|horas|grados|grados Fahrenheit|kilovatios|metros cúbicos por hora|litros por minuto|galones por minuto|metros por segundo|pies por segundo|milímetros cuadrados|A W G|galones|kelvin|litros|voltios|por ciento',
'pt':'mais|menos|vírgula|horas|graus|graus Fahrenheit|quilowatts|metros cúbicos por hora|litros por minuto|galões por minuto|metros por segundo|pés por segundo|milímetros quadrados|A W G|galões|kelvin|litros|volts|por cento',
'de':'plus|minus|Komma|Uhr|Grad|Grad Fahrenheit|Kilowatt|Kubikmeter pro Stunde|Liter pro Minute|Gallonen pro Minute|Meter pro Sekunde|Fuß pro Sekunde|Quadratmillimeter|A W G|Gallonen|Kelvin|Liter|Volt|Prozent',
'it':'più|meno|virgola|ore|gradi|gradi Fahrenheit|chilowatt|metri cubi all\'ora|litri al minuto|galloni al minuto|metri al secondo|piedi al secondo|millimetri quadrati|A W G|galloni|kelvin|litri|volt|per cento',
'nl':'plus|min|komma|uur|graden|graden Fahrenheit|kilowatt|kubieke meter per uur|liter per minuut|gallon per minuut|meter per seconde|voet per seconde|vierkante millimeter|A W G|gallon|kelvin|liter|volt|procent',
'pl':'plus|minus|przecinek|godzina|stopni|stopni Fahrenheita|kilowatów|metrów sześciennych na godzinę|litrów na minutę|galonów na minutę|metrów na sekundę|stóp na sekundę|milimetrów kwadratowych|A W G|galonów|kelwinów|litrów|woltów|procent',
'ro':'plus|minus|virgulă|ora|grade|grade Fahrenheit|kilowați|metri cubi pe oră|litri pe minut|galoane pe minut|metri pe secundă|picioare pe secundă|milimetri pătrați|A W G|galoane|kelvini|litri|volți|la sută',
'tr':'artı|eksi|virgül|saat|derece|derece Fahrenhayt|kilovat|metreküp bölü saat|litre bölü dakika|galon bölü dakika|metre bölü saniye|fit bölü saniye|milimetre kare|A W G|galon|kelvin|litre|volt|yüzde',
'ru':'плюс|минус|и|часов|градусов|градусов по Фаренгейту|киловатт|кубических метров в час|литров в минуту|галлонов в минуту|метров в секунду|футов в секунду|квадратных миллиметров|А В Г|галлонов|кельвинов|литров|вольт|процентов',
'ar':'زائد|ناقص|فاصلة|الساعة|درجة مئوية|درجة فهرنهايت|كيلوواط|متر مكعب في الساعة|لتر في الدقيقة|غالون في الدقيقة|متر في الثانية|قدم في الثانية|مليمتر مربع|إيه دبليو جي|غالون|كلفن|لتر|فولت|بالمئة',
'zh':'加|负|点|点|摄氏度|华氏度|千瓦|立方米每小时|升每分钟|加仑每分钟|米每秒|英尺每秒|平方毫米|A W G|加仑|开尔文|升|伏|百分比',
'ja':'プラス|マイナス|点|時|度|華氏度|キロワット|立方メートル毎時|リットル毎分|ガロン毎分|メートル毎秒|フィート毎秒|平方ミリメートル|エー ダブリュー ジー|ガロン|ケルビン|リットル|ボルト|パーセント',
'ko':'플러스|마이너스|점|시|도|화씨 도|킬로와트|세제곱미터 매시|리터 매분|갤런 매분|미터 매초|피트 매초|제곱밀리미터|에이 더블유 지|갤런|켈빈|리터|볼트|퍼센트',
'vi':'cộng|âm|phẩy|giờ|độ|độ F|ki lô oát|mét khối trên giờ|lít trên phút|ga lông trên phút|mét trên giây|phít trên giây|mi li mét vuông|A W G|ga lông|ken vin|lít|vôn|phần trăm',
'hi':'प्लस|माइनस|दशमलव|बजे|डिग्री|डिग्री फ़ारेनहाइट|किलोवाट|घन मीटर प्रति घंटा|लीटर प्रति मिनट|गैलन प्रति मिनट|मीटर प्रति सेकंड|फ़ुट प्रति सेकंड|वर्ग मिलीमीटर|ए डब्ल्यू जी|गैलन|केल्विन|लीटर|वोल्ट|प्रतिशत',
'id':'plus|minus|koma|jam|derajat|derajat Fahrenheit|kilowatt|meter kubik per jam|liter per menit|galon per menit|meter per detik|kaki per detik|milimeter persegi|A W G|galon|kelvin|liter|volt|persen'}
HI='शून्य एक दो तीन चार पांच छह सात आठ नौ दस ग्यारह बारह तेरह चौदह पंद्रह सोलह सत्रह अठारह उन्नीस बीस इक्कीस बाईस तेईस चौबीस पच्चीस छब्बीस सत्ताईस अट्ठाईस उनतीस तीस इकतीस बत्तीस तैंतीस चौंतीस पैंतीस छत्तीस सैंतीस अड़तीस उनतालीस चालीस इकतालीस बयालीस तैंतालीस चवालीस पैंतालीस छियालीस सैंतालीस अड़तालीस उनचास पचास इक्यावन बावन तिरपन चौवन पचपन छप्पन सत्तावन अट्ठावन उनसठ साठ इकसठ बासठ तिरसठ चौंसठ पैंसठ छियासठ सड़सठ अड़सठ उनहत्तर सत्तर इकहत्तर बहत्तर तिहत्तर चौहत्तर पचहत्तर छिहत्तर सतहत्तर अठहत्तर उन्यासी अस्सी इक्यासी बयासी तिरासी चौरासी पचासी छियासी सत्तासी अट्ठासी नवासी नब्बे इक्यानवे बानवे तिरानवे चौरानवे पचानवे छियानवे सत्तानवे अट्ठानवे निन्यानवे'.split()
assert len(HI)==100
def mot(n,l):
    if l=='zh':return str(n)
    if l=='hi':return HI[n] if n<100 else HI[n//100]+' सौ' if n<1000 else HI[n//1000]+' हज़ार'
    from num2words import num2words
    return num2words(n,lang=l).replace('-',' ' if l!='fr' else '-')
def nombres(l):
    pl,mo,vi,he,*U=T[l].split('|');c=C[l].split();o={}
    for n in [*range(100),*range(100,1000,100),*range(1000,10000,1000)]:o[f'#{n}']=mot(n,l)
    for d in [*map(str,range(1,10)),*(f'{n:02d}' for n in range(1,100) if n%10)]:o[f'#,{d}']=f'{vi} '+' '.join(c[int(x)] for x in d)
    o['#+'],o['#-']=pl,mo
    for u,t in zip(UN,U,strict=True):o['#u'+u]=t
    dev=l in('ar','ro','tr','pl','id')
    for h in range(24):o[f'#h{h}']=f'{he} {mot(h,l)}' if dev else f'{mot(h,l)}{"" if l in("zh","ja") else " "}{he}'
    return {k:[v,4] for k,v in o.items()}
if __name__=='__main__':
    import sys
    for l in sys.argv[1:] or T:
        N=nombres(l);print(l,len(N),[N[k][0] for k in('#0','#21','#75','#300','#2000','#,35','#h9','#u°C')])
