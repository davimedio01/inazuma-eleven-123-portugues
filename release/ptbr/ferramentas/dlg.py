# dlg.py gera           -> leg/dlg/src.json (textos unicos em ordem: ie1, ie2, ie3, ogre)
# dlg.py ver INI N      -> mostra o lote com nomes e tecnicas ja trocados
# dlg.py junta          -> confere leg/dlg/pNNNNN.txt e monta leg/dlg/dlg.json
import sys,json,re,os,glob,collections
sys.path.insert(0,'work/shared/levantamento')
from dlg_prep import *
D=L+'dlg/'; os.makedirs(D,exist_ok=True)
FORA=set('''lo|Ja|Inazuma|Inazuma J|Para|Claustro|Victoria|Umbrella|Emperadores|Equipo D|Equipo Ogro|Equipo Épsilon|Equipo Géminis|Oscuros|Hombre|Suerte|Bloqueo|Lanza|Regate|Hills|King|Ken|Ra|Oro|Red|Blue|Pink|Yellow|Max|Torre|Mano|Club|Island|Horse Jr|Jim|Sam|Mamá|Mando|Mago|Leche|Pan|Presa|Swing|Dot|Idol|La montaña|La llama|Chocolate|Cooper|Torbellino|Meteoro|Choi|Artic|Nino|Kik|Tom|Ei|Cañón|Daisy|Greene|¡Vamos todos!|Isaac|Andy|Thomas|Minion|Sweet|Lancer|Arnold|Kane|Dale|Eagle|Deer|Maldición|Casa Hobbes|Servicio Secreto|Panda|Hide|Trampolín|Red|Marvin|Franky|Los Reyes|Os Reis|La Tierra|Orfeo|Aurelia|Torres|Steve|Stonewall|Horse|Big Bang|Bash|Defensa en bloque|Presión perfecta|Hills|Cyborg|Peabody|Pogue|Gato'''.split('|'))
FIXO={'Percival':'Kudou','Krueger':'Mark','Rice':'Garshield','Hector':'Rococo','estadio Monumental':'Titanic Stadium','Emperadores':'The Empire','Gladius Arch':'Gladius Arch','Justin':'Suzume','Cammy-Cammy':'Fuyuppe','Isaac':'Kazuto','Mark el Futbolista':'Mamoru do Futebol','Costail':'Cotarl','isla Liocott':'ilha Liocott','Isla Cóndor':'ilha Condor','isla Cóndor':'ilha Condor','Isla Hidra':'ilha Umihebi','isla Hidra':'ilha Umihebi','Isla Pavo Real':'ilha Kujaku','isla Pavo Real':'ilha Kujaku','Isla Gato Montés':'ilha Yamaneko','isla Gato Montés':'ilha Yamaneko','Isla Tortuga Marina':'ilha Umigame','isla Tortuga Marina':'ilha Umigame','Tortuga Marina':'Umigame','Pavo Real':'Kujaku','Gato Montés':'Yamaneko','Torre Cóndor':'Condor Tower','Cóndor':'Condor','Hidra':'Umihebi','Casa Hobbes':'Toranoya','Hobbes':'Utsunomiya','Hawkins':'Hiryuu','Archer Hawkins':'Tobitaka Seiya','Stoutberg':'Hijikata','Greenway':'Midorikawa','William Glass':'Megane Kakeru','William':'Kakeru','Estadio Monumental':'T. Stadium','Lizzy':'Lucé','Gianni':'Paolo','Mr. D':'Mister K','Signor D':'Mister K','Equipo D':'Team K','Cherrybloom':'Sakurazaki','Brocken Brigade':'Brocken Borg','Rai Rai':'Rairaiken','Levin':'Murdock','Levin Murdoch':'Murdock','Thor':'Raiden','Villa Inazuma':'cidade de Inazuma','Ferdinand Foodie':'G Hunter Hiro','Quagmire':'Saginuma','Foster':'Kiyama','Xavier Foster':'Kiyama Hiroto','Whitingale':'Suzuno','Dragonfly':'Someoka','Ironside':'Kurimatsu','Cuarteto del Más Allá':'Halloweens','Sky Team':'Apóstolos do Céu','Dark Team':'Exército Makai Z','Catar':'Catar','Faithfull':'Rashipure','Deathcap':'Assai','Godric':'Ryuuichi','Dora':'Kyan','Cadence':'Otomura','Swift':'Kazemaru','Aiden':'Atsuya','LaChance':'Tachimukai','Balding':'Batten','Jonathan':'Toda','jardín de infancia Don Sol':'orfanato Ohisama-en','Don Sol':'Ohisama-en','Daisy':'Koi','Sharon':'Atsuko','Luckyhill':'Yokato','Osakaland':'Naniwa Land','Wallside':'Kabeyama','Claustro':'Manyuuji','Astram':'Seijirou','Swing':'Doumen','Joe':'Genda','Joe King':'Genda Koujirou','King':'Genda','Dave':'Sakuma','Kik':'Kakita','Crane':'Kakita','Wyles':'Kenzaki','Sr. Wyles':'Sr. Kenzaki','Tassman':'Yuukoku','Harry Tazan':'Tazan','Hekyll Jikiru':'Jikiru','Natsumibuka':'Nishigaki','Marvin':'Masaru','Murdock':'Mukata','Tom Kageyama':'Kageyama Tougo','néctar':'Aqua dos Deuses','Garret':'Kamimura','Jumper':'Sarutobi','Thunderbird':'Jiraiya','Sanders':'Momochi','Bluesea':'Kirigakure','Charles':'Ukishima','señor Island':'seu Ukishima','Señor Island':'Seu Ukishima','Shearer':'Domon','Bobby':'Domon','Dave Evans':'Endou Daisuke','Manny Artic':'Maniya','Sonny':'Souichirou','Sonny Raimon':'Raimon Souichirou','Constant':'Biruda','Edward':'Ikari','Joseph':'Tamiyama','Seymour':'Hibiki','Sharp':'Kidou','Sail':'Kirigakure','Idol':'Aidoru','Brain.':'Mikage Sennou.','señor Sweet':'seu Aida','Sweet':'Aida','Blaze':'Gouenji','Arthur Sweet':'Aida Chikara','Arthur':'Aida','Glass':'Megane','Futblog':'blog','Fútbol Frontier':'Football Frontier','David':'Daisuke','Sweets':'Oyone','El templo de oro':'Kinkakuji','Centella':'Inabikari','Royal':'Teikoku','Sr. Veteran':'Furukabu','señor Veteran':'Furukabu','Veteran':'Furukabu','puntos de pasión':'Pontos de Garra','pontos de Garra':'Pontos de Garra','Evans':'Endou','Stonewall':'Fudou','Génesis':'Genesis','Épsilon':'Epsilon','Épsilon Plus':'Epsilon Kai','Claustro Sagrado':'Manyuuji','Fauxshore':'Yokato','Mary Times':'Ooumihara','Umbrella':'Kasamino','Géminis':'Gemini','Tormenta de Géminis':'Gemini Storm','Silvia':'Aki','Hillman':'Hibiki','Seymour Hillman':'Hibiki Seigou','Celia':'Haruna','Celia Hills':'Otonashi Haruna','Shawn':'Fubuki','Scotty':'Kogure','Smith':'Onigawara','Gregory Smith':'Onigawara Gengorou','Xene':'Gran','Torch':'Burn','Steve':'Handa','Samford':'Sakuma','Canon':'Kanon','Samantha':'Sally','Tod':'Kurimatsu','Timmy':'Shourin','Sam':'Shishido','Emperadores Oscuros':'Dark Emperors','Knights of Queen':'Knights of Queen','Unicorn':'Unicorn','Orfeo':'Orpheus','Ángel Oscuro':'Dark Angel','Big Waves':'Big Waves','Dragones de Fuego':'Fire Dragon','Leones del Desierto':'Desert Lion','Pequeños Gigantes':'Little Gigant','Os Reis':'The Kingdom','Zoolan Team':'Team Garshield','Zoolan':'Garshield','Zoolan Rice':'Garshield Bayhan','Balón Bazar':'Penguigo','Mercazuma':'G-Mart','Todotécnicas':'Hihoudou','Ray Dark':'Kageyama Reiji','Percival Travis':'Kudou Michiya','Travis':'Kudou','Lina Schiller':'Kira Hitomiko','Aquilina Schiller':'Kira Hitomiko','Aquilina':'Hitomiko','Lina':'Hitomiko','Astram Schiller':'Kira Seijirou','Byron Love':'Afuro Terumi','Byron':'Aphrodi','Paolo Bianchi':'Fidio Aldena','Paolo':'Fidio','Mac Robingo':'Mac Ronijo','Robingo':'Ronijo','Hector Helio':'Rococo Urupa','Superpuño':'Seigi no Tekken','Occult':'Okaruto','Wild':'Nosei','Brain':'Mikage Sennou','Otaku':'Shuuyou Meito','Shuriken':'Sengoku Igajima','Farm':'Senbayama','Kirkwood':'Kidokawa Seishuu','Zeus':'Zeus','Alpine':'Hakuren','Cammy':'Fuyuka','Camellia':'Fuyuka','Camelia':'Fuyuka','Royal Academy Redux':'Shin Teikoku Gakuen','Ogro':'Ogre','Mister D':'Mister K','Dark':'Kageyama','David Evans':'Endou Daisuke','Julia Blaze':'Gouenji Yuuka','Julia':'Yuuka','Bryce':'Gazel','Dr. Schiller':'Kira','Firewill':'Hirai','Willy Glass':'Megane Kakeru','Chester Horse':'Kakuma','Suzette':'Rika','Suzette Hartland':'Urabe Rika','Sue Hartland':'Urabe Rika','Nelly':'Natsumi','Trampolín':'Inazuma Otoshi','Teres':'Teres','Thiago Torres':'Teres Torue','Thiago':'Teres','Cotarl':'Cotarl','Isla Liocott':'Ilha Liocott','Mark Kruger':'Mark Kruger','Hide Nakata':'Nakata Hidetoshi','Joseph King':'Genda Koujirou','Vanguard':'Zaizen','Malcolm':'Nishigaki','Señorita Victoria':'Senhorita Touko','Victoria':'Touko','agente Smith':'agente Smith','Agente Smith':'Agente Smith','Instituto Alpino':'Colégio Hakuren','Alpino':'Hakuren','Froste':'Fubuki','Ventisca Froste':'Fubuki da Nevasca','Academia Alius':'Aliea Gakuen','Alius':'Aliea','Tim':'Shourin','Jim':'Kageno','Jammen':'Nushino','Builder':'Biruda','Swiftrun':'Miyasaka','Sr. Island':'seu Ukishima','Gemini Storm':'Gemini Storm','Instituto Alia':'Aliea Gakuen','Alia':'Aliea','Academia Alia':'Aliea Gakuen'}
def tabela():
    T={}
    for e,c in termos().items():
        if e in FORA or e[0] in '¡¿': continue
        v=[x for x,_ in c.most_common() if x!='Dummy' and not x.startswith(('F-','B-','Uniforme','Dummy','@'))]
        if v: T[e]=v[0]
    I=J('itens.json')
    for k,r in linhas(ALL):
        if r['categoria']=='itens: nome':
            e=r['espanhol'].strip(); q=I.get(r['japones']) or I.get(fur(r['japones']))
            if q and ' ' in e and not e.startswith('Equipo ') and re.match('[A-Z][a-z]',e): T.setdefault(e[0].lower()+e[1:],q[0].lower()+q[1:] if q[1:2].islower() else q)
    T.update(FIXO); return T
def gera():
    v=[];s=set()
    for k,r in linhas(ALL):
        if r['categoria'].startswith('dialogo') and r['estado'] in('traduzido','só no espanhol','latino'):
            t=norm(r['espanhol'])
            if t and t not in s: s.add(t); v.append(t)
    json.dump(v,open(D+'src.json','w',encoding='utf8'),ensure_ascii=False,indent=0); T=tabela(); json.dump(T,open(D+'termos.json','w',encoding='utf8'),ensure_ascii=False,indent=0); print(len(v))
def ver(i,n):
    S=json.load(open(D+'src.json',encoding='utf8')); T=json.load(open(D+'termos.json',encoding='utf8'))
    ks=sorted(T,key=len,reverse=True); R=re.compile(r'(?<![\wáéíóúñÁÉÍÓÚÑ])('+'|'.join(map(re.escape,ks))+r')(?![\wáéíóúñ])')
    for a in range(i,min(i+n,len(S))):
        if a%10==0: print('#',a,sep='')
        print(R.sub(lambda m:T[m[1]],S[a]))
def junta(v=True):
    S=json.load(open(D+'src.json',encoding='utf8')); O={}; ruim=0
    for f in sorted(glob.glob(D+'p*.txt')):
        k=None; g=collections.OrderedDict()
        for l in open(f,encoding='utf8').read().split('\n'):
            m=re.fullmatch(r'#(\d+)',l.strip())
            if m: k=int(m[1]); g[k]=[]
            elif l.strip(): g[k].append(l.strip())
        for k,x in g.items():
            alvo=S[k:k+10]
            if len(x)!=len(alvo): print(os.path.basename(f),'#%d'%k,len(x),'de',len(alvo)); ruim+=1; continue
            for a,b in zip(alvo,x):
                O[a]=b; nb=2*len(b)-(b.count(' ') if k>=10630 else 0)
                if nb>246: print('LONGO',k,nb,b)
                if sorted(re.findall('%[a-z0-9]+',a))!=sorted(re.findall('%[a-z0-9]+',b)): print('codigo',k,a,'=>',b)
                r=len(b)/max(1,len(a))
                if len(a)>25 and not .45<r<1.85: print('tamanho',k,a[:70],'=>',b[:70])
                if re.search('[áéíóú]?ñ|¿|¡',b): print('espanhol?',k,b)
    json.dump(O,open(D+'dlg.json','w',encoding='utf8'),ensure_ascii=False,indent=0); print(len(O),'de',len(S),'ruins',ruim)
if __name__=='__main__':
    a=sys.argv
    if a[1]=='gera': gera()
    elif a[1]=='ver': ver(int(a[2]),int(a[3]))
    else: junta()
