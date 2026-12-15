# Bande-son de 21 s : tic-tac, rythme, souffles aux transitions, note finale. Usage : audio.py sortie.wav graine
import numpy as np, wave, sys
sr=44100; D=21.0; n=int(sr*D); out=np.zeros(n); seed=int(sys.argv[2]) if len(sys.argv)>2 else 7
rng=np.random.default_rng(seed)
def add(sig,at):
    i=int(at*sr); j=min(n,i+len(sig)); out[i:j]+=sig[:j-i]
def env(L,a=.005,r=.1):
    x=np.arange(int(L*sr))/sr; return x,np.minimum(1,x/a)*np.exp(-x/r)
for k in range(13):
    x,e=env(.06,.001,.012); add(np.sin(2*np.pi*(2400 if k%2 else 1800)*x)*e*.35,k*.5)
x=np.arange(int(6.5*sr))/sr; add((np.sin(2*np.pi*55*x)+.5*np.sin(2*np.pi*82.4*x))*np.minimum(1,x/1.5)*np.minimum(1,(6.5-x)/.3)*.18,0)
roots=[[55,55,65.4,73.4],[49,49,58.3,65.4],[61.7,61.7,73.4,82.4],[55,65.4,49,58.3]][seed%4]
b=60/(116+seed%3*6)
for i in range(int(11/b)):
    tt=6.5+i*b
    x,e=env(.35,.002,.12); add(np.sin(2*np.pi*(50+90*np.exp(-x*30))*x)*e*.9,tt)
    x,e=env(.05,.001,.015); add(rng.standard_normal(len(x))*e*.18,tt+b/2)
    if i%2==1:
        x,e=env(.2,.001,.06); add(rng.standard_normal(len(x))*e*.35,tt)
    f=roots[(i//4)%4]; x,e=env(b*.9,.01,.25); add((np.sin(2*np.pi*f*x)+.3*np.sin(2*np.pi*2*f*x))*e*.35,tt)
for c in [3.5,6.5,10.5,14.5,17.5]:
    L=.5; x=np.arange(int(L*sr))/sr; add(np.convolve(rng.standard_normal(len(x)),np.ones(8)/8,'same')*np.sin(np.pi*x/L)**2*.35,c-.3)
for i in range(8):
    x,e=env(.12,.002,.04); add(np.sin(2*np.pi*(700+i*90)*x)*e*.3,10.9+i*.22)
L=1.6; x=np.arange(int(L*sr))/sr; ph=2*np.pi*np.cumsum(80+140*x/L)/sr; add((np.sign(np.sin(ph))*.15+np.sin(ph)*.1)*np.sin(np.pi*x/L),15.8)
for k,f in enumerate([523.3,659.3,784,1046.5]):
    x,e=env(2.5,.005,.8); add((np.sin(2*np.pi*f*x)+.2*np.sin(2*np.pi*2*f*x))*e*.22,17.55+k*.12)
out[-int(.6*sr):]*=np.linspace(1,0,int(.6*sr)); out=out/np.max(np.abs(out))*.89
s=(out*32767).astype(np.int16); w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(np.column_stack([s,s]).ravel().tobytes()); w.close()
