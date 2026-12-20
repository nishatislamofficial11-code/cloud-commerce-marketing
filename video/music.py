import numpy as np, wave, sys
SR=44100; D=15.0; N=int(SR*D); t=np.arange(N)/SR
L=np.zeros(N); R=np.zeros(N)
rng=np.random.default_rng(7)
def f(n): return 440*2**((n-69)/12)
def lp(x,a):
    y=np.empty_like(x); s=0.0
    for i in range(len(x)): s+=a*(x[i]-s); y[i]=s
    return y
def env(n,a,r):
    e=np.ones(n); ai=int(a*SR); ri=int(r*SR)
    e[:ai]=np.linspace(0,1,ai); e[-ri:]*=np.linspace(1,0,ri); return e
def add(sig,start,pan=0.0,g=1.0):
    i=int(start*SR); n=min(len(sig),N-i)
    L[i:i+n]+=sig[:n]*g*(1-pan)/1; R[i:i+n]+=sig[:n]*g*(1+pan)/1
# pad chords
chords=[[48,55,60,64,71],[45,52,57,60,67],[41,48,53,57,64],[43,50,55,59,62]]
seg=D/4
for k,ch in enumerate(chords):
    n=int((seg+1.0)*SR); tt=np.arange(n)/SR; s=np.zeros(n)
    for j,m in enumerate(ch):
        for det in (-0.12,0.12):
            ph=2*np.pi*f(m+det)*tt
            s+= (np.sin(ph)+0.3*np.sin(2*ph)+0.12*np.sin(3*ph))*(0.6 if j==0 else 0.35)
    s*=env(n,1.2,1.4)*(0.5+0.5*np.sin(2*np.pi*0.25*tt+k))**0.3
    add(s*0.05,k*seg-0.3 if k else 0,pan=0.15*(-1)**k)
# sub bass
for k,ch in enumerate(chords):
    n=int(seg*SR); tt=np.arange(n)/SR
    add(np.sin(2*np.pi*f(ch[0]-12)*tt)*env(n,0.3,0.6)*0.10,k*seg)
# whoosh
def whoosh(start,dur,g):
    n=int(dur*SR); x=rng.standard_normal(n)
    a=np.linspace(0.02,0.25,n)
    y=np.empty(n); s=0
    for i in range(n): s+=a[i]*(x[i]-s); y[i]=s
    e=np.sin(np.pi*np.linspace(0,1,n))**2
    add(y*e*g,start,pan=-0.3); add(y[::-1]*e*g*0.6,start,pan=0.3)
whoosh(0.1,2.2,0.5); whoosh(3.0,1.8,0.6); whoosh(11.8,1.3,0.7)
# bell
def bell(start,m,g=0.18,pan=0.0,dec=1.6):
    n=int(2.5*SR); tt=np.arange(n)/SR
    s=sum(a*np.sin(2*np.pi*f(m)*r*tt)*np.exp(-tt*dec*r**0.5) for r,a in [(1,1),(2.0,.4),(3.01,.2),(4.2,.1)])
    s*=np.minimum(1,tt*400); add(s*g,start,pan)
bell(1.3,76,0.12); bell(4.4,79,0.14,0.2)
# typing ticks
Q=29
for i in range(Q):
    st=5.2+2.1*i/Q+rng.uniform(-0.01,0.01); n=int(0.03*SR); tt=np.arange(n)/SR
    s=rng.standard_normal(n)*np.exp(-tt*300)*0.08; add(s,st,pan=rng.uniform(-.2,.2))
# send pop
n=int(0.25*SR); tt=np.arange(n)/SR
add(np.sin(2*np.pi*(500+900*tt)*tt)*np.exp(-tt*18)*0.2,7.6)
# answer chimes + cards
for i,m in enumerate([72,76,79,84]): bell(9.7+i*0.18,m,0.13,pan=-0.3+0.2*i,dec=2.2)
bell(8.5,67,0.1)
# logo impact
n=int(2.0*SR); tt=np.arange(n)/SR
add(np.sin(2*np.pi*(55-15*tt)*tt)*np.exp(-tt*3)*0.35,12.9)
for m in (60,64,67,72): bell(12.95,m,0.09,dec=1.0)
# master
mx=np.stack([L,R],1)
fade=np.ones(N); fi=int(1.2*SR); fade[-fi:]=np.linspace(1,0,fi); fade[:int(.05*SR)]=np.linspace(0,1,int(.05*SR))
mx*=fade[:,None]; mx/=np.max(np.abs(mx))*1.12
mx=np.tanh(mx*1.3)/np.tanh(1.3)*0.89
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mx*32767).astype('<i2').tobytes()); w.close()
