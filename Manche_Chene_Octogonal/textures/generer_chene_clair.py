# Chene clair (brut) calcule EN VOLUME pour Manche_Chene_Octogonal : cernes, pores et rayons sont des fonctions de (x,y,z),
# puis "deroules" sur les pans et projetes sur les deux bouts -> continuite d'une face a l'autre.
# Orientation relevee sur les photos du manche brut : cernes ~ horizontaux (perpendiculaires a Z), rayons ~ verticaux.
# Usage : python3 -I generer_chene_clair.py dossier_sortie
import sys,os,numpy as np,cv2
out=sys.argv[1]; R=np.random.default_rng(7)
Hm,Wm,kh,kc,L=27.,21.5,.38,.51,140.; FY,FZ=20/21.5,25.5/27
LX=150.                       # l'image "fil" couvre 150 mm le long de X
def bruit(H,W,sy,sx,s):
    r=np.random.default_rng(s).standard_normal((H,W)).astype(np.float32)
    ky=np.fft.fftfreq(H)[:,None]*2*np.pi; kx=np.fft.rfftfreq(W)[None]*2*np.pi
    g=np.fft.irfft2(np.fft.rfft2(r)*np.exp(-.5*((ky*sy)**2+(kx*sx)**2)),s=(H,W)).astype(np.float32); return (g-g.mean())/g.std()
gx=np.linspace(-20,170,1901)
def b1(sig,s):
    r=np.random.default_rng(s).standard_normal(1901); k=np.exp(-.5*(np.arange(-600,601)/(sig*10))**2); g=np.convolve(np.pad(r,600,'reflect'),k,'valid'); return (g-g.mean())/g.std()
W1,W2,W3=b1(22,1),b1(16,2),b1(5,3)
def bois(x,y,z):
    """coordonnees bois : c = travers les cernes, t = travers les rayons"""
    a=np.deg2rad(9); t=y*np.cos(a)+z*np.sin(a); c=z*np.cos(a)-y*np.sin(a)
    c=c+t*t/160+.011*(x-70)+.45*np.interp(x,gx,W1)+.10*np.interp(x,gx,W3)
    t=t+.085*(x-70)+.55*np.interp(x,gx,W2)+.07*np.interp(x,gx,W3)+.35*np.sin(c/5.)
    return c.astype(np.float32),t.astype(np.float32)
bords=np.cumsum(np.r_[-24,R.uniform(1.7,3.1,24)])
def cerne(c):
    i=np.clip(np.searchsorted(bords,c)-1,0,len(bords)-2); return (c-bords[i])/(bords[i+1]-bords[i]),i
ry=np.cumsum(np.r_[-30,R.uniform(1.5,3.0,30)]); rw=R.uniform(.09,.19,31)
def rayons(t,x,gain=1.,seuil=0.):
    m=np.zeros(t.shape,np.float32)
    for i,(p,w) in enumerate(zip(ry,rw)):
        pres=np.clip(np.interp(x,gx,b1(4.5,100+i))*1.1-.1+seuil,0,1)      # un rayon est fini le long du fil, effile aux pointes
        d=np.abs(t-p); m=np.maximum(m,np.clip((w*gain*pres/2-d)/.05+.5,0,1)*np.clip(pres*3,0,1))
    return m.astype(np.float32)
lis=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
CL,FO,PO,RA=map(np.float32,((222,203,170),(184,158,122),(138,106,70),(240,226,198)))
def teinte(f,i,fib,zone):
    tard=lis(.22,.45,f)*(1-.35*lis(.8,1.,f)); var=np.float32(R2)[i]
    k=np.clip(.16+.42*tard*var+.15*fib+.12*zone,0,1)[...,None]; return CL*(1-k)+FO*k
R2=R.uniform(.55,1.15,len(bords))
def sauve(n,a): cv2.imwrite(os.path.join(out,n),np.clip(a,0,255).astype(np.uint8)[...,::-1]); print(n,a.shape,a.reshape(-1,3).mean(0).round())
# ---------- pans (deroule du contour, fil vertical dans l'image)
h,e,b,a=Hm/2,Wm/2,Hm*kc/2,Wm*kh/2
P=np.array([(0,-h),(a,-h),(e,-b),(e,b),(a,h),(-a,h),(-e,b),(-e,-b),(-a,-h),(0,-h)]); cum=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; per=cum[-1]
H,W=4096,2048; s=(np.arange(W)+.5)/W*per; x=((H-np.arange(H)-.5)/H*LX)[:,None]
ys,zs=np.interp(s,cum,P[:,0]),np.interp(s,cum,P[:,1]); k=x/L
c,t=bois(x*np.ones((1,W)),ys[None]*(1+(FY-1)*k),zs[None]*(1+(FZ-1)*k)); f,i=cerne(c)
px,py=W/per,H/LX
fib=bruit(H,W,4*py,.06*px,11)*.7+bruit(H,W,14*py,.3*px,12)*.8; img=teinte(f,i,fib,bruit(H,W,30*py,5*px,13))
m=np.zeros((H,W),np.uint8)
n=int(3.4*per*LX); X,Y=R.random(n)*W,R.random(n)*H; F=f[Y.astype(int),X.astype(int)]; U=R.random(n)
for xx,yy,ff,u in zip(X,Y,F,U):
    gros=ff<.24
    if not gros and u>.16: continue
    if gros and u>.60: continue
    l=R.uniform(.8,4.5)*py if gros else R.uniform(.5,2.0)*py; w=(R.uniform(.09,.20) if gros else R.uniform(.05,.09))*px; g=int(R.uniform(70,230) if gros else R.uniform(40,100))
    for dx in (0,-W,W):
        if -9<xx+dx<W+9: cv2.fillConvexPoly(m,np.int32(np.array([[xx+dx-w*.3,yy-l/2],[xx+dx+w*.4,yy-l*.35],[xx+dx+w/2,yy],[xx+dx+w*.3,yy+l*.4],[xx+dx,yy+l/2],[xx+dx-w/2,yy]])*16),g,cv2.LINE_AA,4)
q=(cv2.GaussianBlur(m,(0,0),.8)/255.*.78).astype(np.float32)[...,None]; img=img*(1-q)+PO*q
bord=np.clip(np.roll(m,-2,1).astype(np.float32)-m,0,255)/255*.35; img+= bord[...,None]*(np.float32((250,236,206))-img)   # levre claire du pore
r=rayons(t,x*np.ones((1,W)),1.5)*.72; img=img*(1-r[...,None])+RA*r[...,None]
# petits rayons : tirets clairs tres fins
fr=lis(1.7,2.6,bruit(H,W,.35*py,.05*px,21))*.35; img=img*(1-fr[...,None])+RA*fr[...,None]
sauve('chene_clair_pans.png',img)
# ---------- bouts (projection y,z ; 30 x 30 mm)
def bout(nom,x0,s0):
    N=1536; p=N/30; v=(np.arange(N)+.5)/p-15; yy,zz=np.meshgrid(v,-v); c,t=bois(np.full((N,N),x0),yy,zz); f,i=cerne(c)
    g=bruit(N,N,.05*p,.05*p,s0); im=teinte(f,i,g*.8,bruit(N,N,4*p,4*p,s0+1))
    # flammes radiales du bois final
    X=((t+18)*p*.95).astype(np.float32)%N; Y=((c+20)*p*.95).astype(np.float32)%N
    fl=cv2.remap(bruit(N,N,.9*p,.10*p,s0+2),X,Y,cv2.INTER_LINEAR); fl=lis(-.1,.9,fl)*lis(.2,.4,f); im=im*(1-.75*fl[...,None])+np.float32((146,116,80))*.75*fl[...,None]
    m=np.zeros((N,N),np.uint8); n=int(26*900); A=R.random((n,3))
    for ax,ay,u in A:
        X0,Y0=ax*N,ay*N; ff=f[int(Y0),int(X0)]
        if ff<.22 and u<.45: cv2.circle(m,(int(X0*16),int(Y0*16)),int(R.uniform(.05,.115)*p*16),int(R.uniform(140,240)),-1,cv2.LINE_AA,4)
        elif u<.10: cv2.circle(m,(int(X0*16),int(Y0*16)),int(.035*p*16),120,-1,cv2.LINE_AA,4)
    q=(m/255.*.85).astype(np.float32)[...,None]; im=im*(1-q)+np.float32((112,82,50))*q
    r=rayons(t,np.full((N,N),x0),1.,1.)[...,None]*.85; im=im*(1-r)+RA*r
    d=np.abs(((t*4.2)%1)-.5); fin=np.clip((.06-d)/.05,0,1)*.30; im=im*(1-fin[...,None])+RA*fin[...,None]
    sauve(nom,im*.95)
bout('chene_clair_bout_talon.png',0.,31); bout('chene_clair_bout_lame.png',140.,41)
