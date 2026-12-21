# Textures PROCEDURALES bois de fer / amboine rouge + bois de bout, et recalage de teinte du faisan (image fournie par Vincent).
# Fibres VERTICALES. Tuiles periodiques. Teintes calees sur les photos du manche. Usage : python3 -I script.py faisan_source.png sortie/
import sys,os,numpy as np,cv2
src,out=sys.argv[1],sys.argv[2]
def bruit(H,W,sy,sx,s):
    r=np.random.default_rng(s).standard_normal((H,W)).astype(np.float32)
    ky=np.fft.fftfreq(H)[:,None]*2*np.pi; kx=np.fft.rfftfreq(W)[None]*2*np.pi
    g=np.fft.irfft2(np.fft.rfft2(r)*np.exp(-.5*((ky*sy)**2+(kx*sx)**2)),s=(H,W)).astype(np.float32)
    return (g-g.mean())/g.std()
def pores(H,W,pm,dens,lmin,lmax,wmin,wmax,s,groupe=None):
    """dens = pores/mm2 ; tirets fuseles le long du fil (vertical), avec repli aux bords"""
    r=np.random.default_rng(s); m=np.zeros((H,W),np.uint8); n=int(dens*H*W/pm**2)
    for _ in range(n):
        x,y=r.random()*W,r.random()*H
        if groupe is not None and r.random()>groupe[int(y),int(x)]: continue
        l=r.uniform(lmin,lmax)**1.0*pm; w=r.uniform(wmin,wmax)*pm; c=int(r.uniform(120,255))
        for dy in (0,-H,H):
            if y+dy+l<0 or y+dy-l>H: continue
            for dx in (0,-W,W):
                if -9<x+dx<W+9:
                    t=np.int32(np.array([[x+dx,y+dy-l/2],[x+dx+w/2,y+dy],[x+dx,y+dy+l/2],[x+dx-w/2,y+dy]])*16)
                    cv2.fillConvexPoly(m,t,c,cv2.LINE_AA,4)
    return m.astype(np.float32)/255
def onde(H,W,pm,ampl,ly,lx,s):
    """deplacement lateral ondule (mm) : ondulations le long du fil, coherentes sur lx mm en travers"""
    d=bruit(H,W,ly*pm,lx*pm,s)*.75+bruit(H,W,ly*pm*3,lx*pm*3,s+1)*1.3
    return (d*ampl*pm).astype(np.float32)
def deplace(a,d):
    H,W=a.shape[:2]; X,Y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(H,dtype=np.float32))
    return cv2.remap(a,X+d,Y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def mel(cols,t):
    """degrade multi-points ; cols=[(t,(r,g,b)),...]"""
    xs=[c[0] for c in cols]; return np.stack([np.interp(t,xs,[c[1][i] for c in cols]) for i in range(3)],-1).astype(np.float32)
def sauve(n,a): cv2.imwrite(os.path.join(out,n),np.clip(a,0,255).astype(np.uint8)[...,::-1]); print(n,a.shape,a.reshape(-1,3).mean(0).round())
# --- bois de fer : tuile 90 x 180 mm, 22,76 px/mm
H,W,pm=4096,2048,2048/90
d=onde(H,W,pm,.28,1.5,2.2,3)
zone=bruit(H,W,45*pm,5*pm,11); fib=bruit(H,W,3*pm,.05*pm,12); fib2=bruit(H,W,12*pm,.35*pm,13)
t=.5+.17*zone+.055*fib+.10*fib2
P=pores(H,W,pm,.42,1.0,5.5,.10,.24,5); P2=pores(H,W,pm,.9,.4,1.6,.05,.11,6)
t,P,P2=[deplace(x,d) for x in (t,P,P2)]
moire=cv2.GaussianBlur(np.gradient(d,axis=0),(0,0),.5*pm); moire/=moire.std()
col=mel([(0,(130,74,22)),(.35,(172,110,38)),(.65,(200,136,50)),(1,(224,166,72))],np.clip(t+.06*moire,0,1))
k=np.clip(.80*P+.4*P2,0,.85)[...,None]; col=col*(1-k)+np.float32((82,40,18))*k
sauve('bois_de_fer_fil_tuile.png',col)
# --- amboine rouge : 90 x 90 mm
H=W=2048; d=onde(H,W,pm,.12,2,2,21)
t=.55+.12*bruit(H,W,30*pm,2*pm,22)+.07*bruit(H,W,3*pm,.05*pm,23)+.10*bruit(H,W,10*pm,.3*pm,24)
P=pores(H,W,pm,1.0,.6,3.2,.10,.24,25); t,P=deplace(t,d),deplace(P,d)
col=mel([(0,(188,62,8)),(.5,(236,100,18)),(1,(252,136,44))],np.clip(t,0,1)); k=(.75*P)[...,None]
sauve('amboine_rouge_fil_tuile.png',col*(1-k)+np.float32((120,24,10))*k)
# --- bois de bout : 45 x 45 mm
def bout(nom,cols,pc,s):
    H=W=1024; p=1024/45; t=.5+.09*bruit(H,W,.5*p,14*p,s)+.06*bruit(H,W,.05*p,.05*p,s+1)+.08*bruit(H,W,6*p,6*p,s+2)
    m=np.zeros((H,W),np.uint8); r=np.random.default_rng(s+3)
    for _ in range(int(2.2*45*45)): cv2.circle(m,(int(r.random()*W*16),int(r.random()*H*16)),int(r.uniform(.05,.12)*p*16),int(r.uniform(90,230)),-1,cv2.LINE_AA,4)
    k=(m/255*.7)[...,None]; c=mel(cols,np.clip(t,0,1)); sauve(nom,c*(1-k)+np.float32(pc)*k)
bout('bois_de_fer_bout_tuile.png',[(0,(84,42,16)),(1,(146,86,40))],(50,22,8),41)
bout('bois_de_faisan_bout_tuile.png',[(0,(70,48,20)),(1,(138,104,48))],(38,24,10),51)
# --- faisan : moyenne Lab recalee sur la mitre (photos 3ee3db54 / b319ef41)
a=cv2.cvtColor(cv2.imread(src).astype(np.float32)/255,cv2.COLOR_BGR2Lab)
cible=cv2.cvtColor(np.float32([[[174,141,74]]])/255,cv2.COLOR_RGB2Lab)[0,0]; print('Lab',a.reshape(-1,3).mean(0),'->',cible)
m=np.clip((a[...,0:1]-25)/35,0,1)   # les veines sombres gardent leur brun d'origine
a+=(cible-a.reshape(-1,3).mean(0))*np.float32([.7,1.15,1.0])*m
sauve('bois_de_faisan_fil_recale.png',cv2.cvtColor(a,cv2.COLOR_Lab2RGB)*255)
