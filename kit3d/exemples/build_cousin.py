# Sketch « Le cousin qui s'y connaît » : écrit cousin.json (mise en scène + voix calées sur les horodatages)
import json
def gros(p,d=2.1): x,z=p; return [[x+d,1.55,z+.06],[x+d-.25,1.52,z+.03],[x,1.36,z],[x,1.36,z]]
def vue(c,l,av=.93): m=[l[i]+(c[i]-l[i])*av for i in range(3)]; return [c,m,l,l]
L=[-2.7,-2.4]; K=[-2.7,-.5]; LK=[-1.0,-1.1]; KL=[-1.0,-1.8]; T=[-4.6,3.05]; CAR=[-4.6,-1.2]; R=[-4.6,1.5]
duo=vue([3.2,2.0,-1.45],[-2.8,1.05,-1.45]); arriere=vue([-2.6,2.5,7.8],[-4.6,1.05,2.3]); large=vue([5.4,2.9,-6.8],[-3.9,.9,1.2])
def a(at,look=None,idle='Idle',mood='neutral',to=None):
    d={'at':at,'idle':idle,'mood':mood}
    if look: d['look']=look
    if to: d['to']=to
    return d
F=lambda p:[p[0]+3,p[1]]   # regarde la caméra des gros plans
shots=[]
def parle(qui,cut,texte,cam,act,**k): shots.append(dict({'dur':round(cut[1]-cut[0]+.3,2),'speaker':qui,'cut':cut,'voice':texte,'cam':cam,'act':act},**k))
def muet(d,cam,act,**k): shots.append(dict({'dur':d,'cam':cam,'act':act},**k))
parle('conducteur',[0,2.92],'La voiture démarre pas, et on part dans une heure !',gros(L),{'lea':a(L,F(L),'Defeat','worried')},hook='Ton cousin\n« s\'y connaît » ?')
parle('cousin',[0,3.48],"Bouge pas ! Les voitures, je connais. J'ai vu deux vidéos.",duo,{'lea':a(L,LK,mood='worried'),'karim':a([-2.7,.9],KL,mood='happy',to=K)})
parle('conducteur',[2.95,3.66],'Deux ?',gros(L),{'lea':a(L,F(L),mood='surprised')})
parle('cousin',[3.5,4.27],'Une et demie.',gros(K),{'karim':a(K,F(K),mood='happy')})
parle('cousin',[4.27,5.3],'Ouvre le capot.',duo,{'lea':a(L,LK,mood='worried'),'karim':a(K,KL,mood='happy')})
muet(2.6,arriere,{'karim':a([-2.9,3.6],R,mood='happy',to=T)},trunk='ouvre')
parle('conducteur',[3.66,4.88],"Ça, c'est le coffre.",gros(L),{'lea':a(L,F(L),mood='neutral')})
parle('cousin',[5.3,6.58],'Je vérifiais le coffre.',vue([-1.0,1.8,5.4],[-4.5,1.15,2.7]),{'karim':a(T,[-1.0,5.4],mood='surprised')},trunk=True)
parle('cousin',[6.58,9.36],"C'est la batterie. Ou le moteur. Ou l'hiver.",duo,{'lea':a(L,LK,mood='worried'),'karim':a(K,F(K),'Idle','neutral')},hood=True)
parle('conducteur',[4.95,6.4],'Ou le cousin.',gros(L),{'lea':a(L,F(L),mood='neutral')},hood=True)
parle('cousin',[9.38,10.33],'On la pousse !',gros(K),{'karim':a(K,F(K),'Victory','happy')})
muet(2.8,arriere,{'karim':a([-4.6,3.2],CAR,'Punch','happy',to=[-4.6,2.75])},push=.16)
parle('conducteur',[6.45,7.6],"C'est une automatique.",gros(L),{'lea':a(L,F(L),mood='neutral')})
parle('cousin',[10.35,12.1],'On la pousse... doucement.',vue([-1.2,1.9,5.6],[-4.5,1.1,2.6]),{'karim':a([-4.6,3.2],[-1.2,5.6],mood='worried')})
muet(2.2,arriere,{'karim':a([-4.6,2.75],CAR,'Punch','worried')},push=.05)
parle('conducteur',[7.65,10.78],"Stop. J'appelle un vrai mécano sur Auto Service PRO.",gros(L,2.4),{'lea':a(L,F(L),mood='happy')},big='',small='',cap='Auto Service PRO',n='')
arrive=sum(s['dur'] for s in shots)
muet(4.2,vue([1.6,2.2,-4.4],[-3.6,1.0,4.6]),{'lea':a(L,[-3,8],mood='happy'),'karim':a([-2.8,3.4],[-4,9],mood='surprised'),'meca':a([-2.3,7.4],None,to=[-2.7,1.2])})
M=[-2.7,.3]
parle('mecano',[0,2.75],"Bonjour ! C'est juste la batterie, elle est à plat.",gros(M),{'meca':a(M,F(M),mood='happy')},hood=True)
parle('cousin',[12.12,13.52],"Ah ! Je l'avais dit !",gros(K),{'karim':a(K,F(K),'Victory','happy')})
parle('conducteur',[10.8,12.9],"Tu avais aussi dit l'hiver.",gros(L),{'lea':a(L,F(L),mood='happy')})
parle('mecano',[2.85,6.64],'En panne ? Appelle un pro, pas ton cousin. Auto Service PRO.',vue([4.6,2.4,-2.6],[-3.2,.95,-.7]),
  {'lea':a([-2.6,-2.0],[4,-2.6],'Victory','happy'),'karim':a([-2.6,.4],[4,-2.6],'Defeat','worried'),'meca':a([-3.0,-.8],[4,-2.6],mood='happy')},hood=True,big='Appelle un pro,\n*pas ton cousin*')
shots[-1]['dur']=round(shots[-1]['dur']+2.0,2)
d={'id':'sketch-cousin','title':"Le cousin qui « s'y connaît » en voitures",'env':{'place':'maison','night':False,'lowpoly':True},'car':{'color':'#2f6fd6'},
 'props':{'driver_f':True,'hood':False,'hazard':False,'arrive':'van','arrive_at':round(arrive-.6,2),'people':['conducteur','cousin','mecano']},
 'caption':"Tag le cousin qui « s'y connaît » en voitures. En panne ? Appelle un pro, pas ton cousin : trouve un mécano près de chez toi sur Auto Service PRO.",
 'x':"Le cousin qui « s'y connaît » en voitures… En panne ? Appelle un pro, pas ton cousin.",'tags':['sketch','humour','panne','mecanicien'],'shots':shots}
json.dump(d,open('kit3d/exemples/cousin.json','w'),ensure_ascii=False,indent=1)
starts=[0]
for s in shots: starts.append(starts[-1]+s['dur'])
print(len(shots),'plans',round(starts[-1],1),'s', ' '.join(str(round(starts[i]+shots[i]['dur']*.65,2)) for i in range(len(shots))))
