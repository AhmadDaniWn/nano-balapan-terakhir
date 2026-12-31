import json,wave,numpy as np
S=json.load(open('cerita.json',encoding='utf-8'))['adegan']; sr=48000; st=np.cumsum([0]+[s['durasi'] for s in S]); total=float(st[-1])
n=int(total*sr)+sr; A=np.zeros(n); r=np.random.default_rng(9)
def put(t,x,g=1):
    i=int(t*sr); m=min(len(x),n-i)
    if m>0 and i>=0: A[i:i+m]+=g*x[:m]
def env(d,a=.3):
    x=np.arange(int(d*sr))/sr; return x,np.clip(np.minimum(x/a,(d-x)/a),0,1)
def noise(d,k,g,a=.4):
    x,e=env(d,a); c=np.cumsum(r.standard_normal(len(x)+k)); return (c[k:]-c[:-k])/k*e*g
def tone(f,d,dec,g):
    x=np.arange(int(d*sr))/sr; return np.sin(2*np.pi*f*x)*np.exp(-x*dec)*np.minimum(1,x*200)*g
def mesin(a,d,f0,f1,g):
    x,e=env(d,.25); f=f0+(f1-f0)*x/d; p=2*np.pi*np.cumsum(f)/sr
    put(a,(np.sin(p)+.6*np.sin(2*p)+.4*np.sin(3*p)+.25*np.sin(.5*p))*(1+.35*np.sin(p/4))*e*g)
for i,s in enumerate(S):
    a,d=float(st[i]),s['durasi']; loc=s['lokasi']; w=s['waktu']
    put(a,noise(d,120,.3 if w!='ruang' else .12))
    if w=='pagi':
        for _ in range(int(d*.9)):
            t=a+r.uniform(0,d)
            for j in range(3): put(t+j*.1,tone(r.uniform(2400,3600),.08,20,.035))
    if i==2: mesin(a,5,95,45,.08)
    if i in (9,10,11): mesin(a,d,48,48 if i<11 else 75,.06)
    if i in (12,13): mesin(a,d,70,140,.09); mesin(a,d,88,160,.05)
    if i==14: mesin(a,2,110,70,.07)
    if i==17: mesin(a,3,55,35,.05)
    if s.get('sirine') is not None:
        x,e=env(d,.6); f=750+320*np.sin(2*np.pi*.7*(x+a)); put(a,np.sin(2*np.pi*np.cumsum(f)/sr)*e,.05 if i==14 else .09 if i<18 else .02)
    if s.get('ponsel'):
        for k in range(5):
            for j,f in enumerate((880,1108,1318)): put(a+.3+k*1.1+j*.1,tone(f,.35,9,.14))
    if i in (16,):
        put(a+.3,noise(.2,20,.8,.01))
        for k in range(7): put(a+1.4+k*.55,noise(.11,8,.35,.01))
    if 'Beat'!='' and 4<=i<9:
        t=a
        while t<a+d-.2: put(t,tone(60,.18,18,.3)); put(t+.3,noise(.05,3,.12,.004)); t+=.6
def pad(t0,t1,chords,g,step=2.4):
    t=t0;i=0
    while t<t1-.5:
        for k,f in enumerate(chords[i%len(chords)]): put(t+k*.3,tone(f,2.6,1.4,g)+tone(f*2,2.6,3,g*.3))
        t+=step;i+=1
am=[(220,262,330),(175,220,262),(262,330,392),(196,247,294)]
pad(st[21],st[22],am,.07); pad(st[22],st[29],am,.05); pad(st[29],total,[(262,330,392),(196,247,392),(220,262,440),(175,262,349)],.09)
A=A[:int(total*sr)]; A*=.9/max(.9,np.abs(A).max())
o=wave.open('audio.wav','w'); o.setnchannels(1); o.setsampwidth(2); o.setframerate(sr); o.writeframes((A*32767).astype(np.int16).tobytes())
