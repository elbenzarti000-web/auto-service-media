# Les vidéos de la semaine (du 2 au 6 janvier 2027) : conseils d'hiver, une voix et un décor différents à chaque fois
import json
LIENS="\n\niPhone : https://apps.apple.com/fr/app/autoservicepro/id6760113642\nAndroid : https://play.google.com/store/apps/details?id=app.emergent.proadminbuild0d6c5d7e\nSite : https://autoservicepro.win"
def vue(c,l,av=.93): m=[l[i]+(c[i]-l[i])*av for i in range(3)]; return [c,m,l,l]
def gros(p,d=2.1): x,z=p; return [[x+d,1.55,z+.06],[x+d-.25,1.52,z+.03],[x,1.36,z],[x,1.36,z]]
D=[-2.7,-2.55]; M0=[-2.6,-.3]
large=vue([5.2,2.6,-6.6],[-3.6,.85,-.9]); pare=vue([-3.5,2.25,-4.6],[-4.6,1.2,-.75]); parel=vue([-2.8,2.6,-6.3],[-4.25,1.2,-.9]); capot=vue([-.9,2.5,-5.6],[-4.5,1.35,-1.4])
roue=vue([-.9,1.15,-3.9],[-3.7,.55,-1.3]); flanc=vue([2.4,1.9,-5.2],[-3.9,.8,-1.0]); arrivee=vue([1.6,2.2,-6.4],[-3.6,1.0,4.0])
def a(at,look=None,idle='Idle',mood='neutral',to=None):
    d={'at':at,'idle':idle,'mood':mood,'look':look or [at[0]+3,at[1]]}
    if to: d['to']=to
    return d
def S(cut,texte,cam,act,**k): return dict({'dur':round(cut[1]-cut[0]+.3,2),'cut':cut,'voice':texte,'cam':cam,'act':act},**k)
def fin(cut,texte,big,mood='happy'):
    s=S(cut,texte,large,{'lea':a(D,[4,-4],'Victory',mood),'meca':a(M0,[4,-4],mood='happy')},big=big); s['dur']=round(s['dur']+2.0,2); return s
def ecrire(nom,date,env,color,femme,shots,titre,legende,x,tags,arrive_shot,van=None):
    if 'big' in shots[-1] and shots[-1]['cam']==arrivee: shots[-1]['dur']=round(shots[-1]['dur']+2.0,2)
    d={'id':nom,'date':date,'title':titre,'env':dict(env,lowpoly=True),'car':{'color':color},
       'props':{'driver_f':femme,'hood':False,'hazard':False,'arrive':'van','arrive_at':round(sum(s['dur'] for s in shots[:arrive_shot])-3.0,2),'people':['conducteur','mecano'],'van':van},
       'caption':legende,'x':x,'tags':tags,'shots':shots}
    json.dump(d,open(f'kit3d/exemples/{nom}.json','w'),ensure_ascii=False,indent=1)
    t=0;T=[]
    for s in shots: T.append(round(t+s['dur']*.65,2));t+=s['dur']
    print(nom,round(t,1),' '.join(map(str,T)))

# 1) givre, montagne, voix de femme
ecrire('givre','2027-01-02',{'place':'montagne','night':False},'#c8332f',False,[
 S([0,4.02],"Pare-brise gelé ce matin ? Surtout pas d'eau bouillante, le verre peut se fendre !",parel,{'lea':a([-3.25,-1.05],[-2.8,-6.3],mood='worried')},fx='frost',hook='Pare-brise gelé ?'),
 S([4.14,6.4],"Prends un grattoir, et mets le dégivrage.",parel,{'lea':a([-3.25,-1.05],[-4.6,-.9],'Punch')},fx='scrape',cap='Grattoir + dégivrage',n='1'),
 S([6.42,8.36],"Dégage toutes les vitres avant de rouler.",flanc,{'lea':a(D,[2.4,-5.2],mood='happy')},cap='Toutes les vitres',n='2'),
 fin([8.4,12.38],"Pare-brise abîmé ? Un pro peut venir chez toi, avec Auto Service PRO.",'Un pro vient\n*chez toi*')],
 "Pare-brise gelé : ce qu'il ne faut pas faire","Pare-brise gelé ce matin ? Jamais d'eau bouillante : le verre peut se fendre. Grattoir, dégivrage, et toutes les vitres dégagées avant de rouler. Abîmé ? Trouve un pro sur Auto Service PRO. Tu grattes ou tu attends ?",
 "Pare-brise gelé ? Jamais d'eau bouillante. Grattoir, dégivrage, vitres dégagées.",['hiver','parebrise','voiture','securiteroutiere'],3)

# 2) pluie de nuit, route, voix d'homme
ecrire('essuie-glaces','2027-01-03',{'place':'ville','night':True,'rain':True},'#d8d8d8',True,[
 S([0,2.42],"Sous la pluie, tes essuie-glaces laissent des traces ?",pare,{'lea':a(D,mood='worried')},wipers=True,hook='Des traces\nsur le pare-brise ?'),
 S([2.42,4.82],"Les balais sont sûrement usés. Change-les.",pare,{'lea':a(D,mood='neutral')},wipers=True,cap='Balais usés',n='1'),
 S([4.82,7.38],"Et remplis le lave-glace avec un produit antigel.",vue([-2.7,2.45,-4.9],[-4.15,1.35,-1.75]),{},fx='jug',hood=True,cap='Lave-glace antigel',n='2'),
 S([7.38,10.36],"En attendant, ralentis et garde tes distances.",gros(D),{'lea':a(D,mood='neutral')},cap='Ralentis',n='3'),
 dict(fin([10.36,13.24],"Besoin d'aide ? Trouve un pro sur Auto Service PRO.",'Trouve un pro sur\n*Auto Service PRO*'),cam=vue([.6,2.1,-7.2],[-3.6,.85,-.9]),act={'lea':a(D,[.6,-7.2],'Victory','happy'),'meca':a(M0,[.6,-7.2],mood='happy')})],
 "Essuie-glaces qui laissent des traces","Des traces sur le pare-brise sous la pluie ? Balais usés : change-les, mets un lave-glace antigel, et ralentis en attendant. Trouve un pro sur Auto Service PRO. Tu les changes tous les combien ?",
 "Essuie-glaces qui laissent des traces ? Change les balais et roule plus doucement.",['pluie','essuieglaces','voiture','conseilauto'],4)

# 3) surchauffe, ville, voix de femme
ecrire('surchauffe','2027-01-04',{'place':'ville','night':False},'#2e8b57',False,[
 S([12.34,14.48],"L'aiguille de température monte dans le rouge ?",capot,{'lea':a(D,mood='surprised')},fx='temp',hood=True,hook='Aiguille dans le rouge ?'),
 S([14.5,16.96],"Arrête-toi en sécurité, et coupe le moteur.",flanc,{'lea':a(D,[2.4,-5.2],mood='worried')},fx='steam',hood=True,cap='Arrêt + moteur coupé',n='1'),
 S([16.98,20.4],"N'ouvre jamais le bouchon de refroidissement à chaud : tu peux te brûler.",vue([-2.4,2.6,-5.0],[-4.3,1.25,-1.7]),{},fx='cap',hood=True,cap='Bouchon : jamais à chaud',n='2'),
 S([20.42,22.14],"Attends, puis appelle un pro.",arrivee,{'lea':a(D,[-3,8],mood='happy'),'meca':a([-2.3,7.0],None,to=[-2.6,.6])},cap='Appelle un pro',n='3'),
 fin([22.14,24.75],"Sur Auto Service PRO, il vient jusqu'à toi.",'Il vient jusqu\'à toi :\n*Auto Service PRO*')],
 "Moteur qui chauffe : le bon réflexe","Aiguille de température dans le rouge ? Arrête-toi, coupe le moteur, et n'ouvre jamais le bouchon à chaud. Appelle un pro : sur Auto Service PRO, il vient jusqu'à toi. Ça t'est déjà arrivé ?",
 "Moteur qui chauffe ? Arrête-toi, coupe le moteur, bouchon fermé à chaud.",['surchauffe','moteur','panne','mecanicien'],3)

# 4) freins, parking, voix d'homme
ecrire('freins','2027-01-05',{'place':'parking','night':False},'#f2b01e',True,[
 S([13.24,14.62],"Ça grince quand tu freines ?",roue,{},fx='sparks',hook='Ça grince\nquand tu freines ?'),
 S([14.64,16.2],"Tes plaquettes sont peut-être usées.",flanc,{'lea':a(D,[2.4,-5.2],mood='surprised')},cap='Plaquettes usées ?',n='1'),
 S([16.2,19.24],"N'attends pas : plus tu roules, plus la réparation coûte cher.",roue,{},fx='sparks',cap='N\'attends pas',n='2'),
 S([19.24,20.42],"Fais contrôler tes freins.",flanc,{'lea':a(D,[2.4,-5.2],mood='neutral'),'meca':a([-2.9,-1.3],[-4.6,-1.3],'Punch')},cap='Contrôle des freins',n='3'),
 fin([20.42,22.75],"Un mécano près de chez toi ? Auto Service PRO.",'Un mécano près de toi :\n*Auto Service PRO*')],
 "Freins qui grincent : n'attends pas","Ça grince quand tu freines ? Les plaquettes sont peut-être usées. N'attends pas et fais contrôler tes freins. Mécano près de chez toi sur Auto Service PRO. Tes freins, contrôlés quand ?",
 "Ça grince au freinage ? Fais contrôler tes freins sans attendre.",['freins','securiteroutiere','entretienauto','mecanicien'],3)

# 5) sel d'hiver, devant la maison, voix de femme
ecrire('sel-hiver','2027-01-06',{'place':'maison','night':False},'#2f6fd6',False,[
 S([24.74,28.66],"L'hiver, le sel s'accroche sous ta voiture, et il favorise la rouille.",roue,{},hook='Le sel abîme\nta voiture'),
 S([28.68,32.1],"Rince la carrosserie, et surtout le dessous et les passages de roues.",flanc,{'meca':a([-2.3,-1.0],[-4.6,-1.0],'Punch','happy')},fx='water',cap='Dessous + passages de roues',n='1'),
 S([32.12,34.52],"Pas le temps ? Un laveur vient jusqu'à chez toi.",arrivee,{'lea':a(D,[-3,8],mood='happy'),'meca':a([-2.3,6.0],None,to=[-2.6,.6])},cap='Lavage à domicile'),
 fin([34.55,35.65],"Auto Service PRO.",'Un laveur chez toi :\n*Auto Service PRO*')],
 "Sel d'hiver : rince le dessous","Le sel de l'hiver s'accroche sous la voiture et favorise la rouille. Rince la carrosserie, surtout le dessous et les passages de roues. Un laveur peut venir chez toi : Auto Service PRO. Tu laves souvent l'hiver ?",
 "Le sel d'hiver favorise la rouille : rince le dessous de ta voiture.",['hiver','lavageauto','rouille','voiture'],2,van='LAVAGE')
