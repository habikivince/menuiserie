# Chene clair du manche octogonal (memes teintes, pores, maillures, bois de bout), generalise a des planches entieres
# pour le banc Ishitani : debit sur quartier / faux-quartier, une image par piece (aucune repetition), echelle reelle.
# Fibres VERTICALES dans l'image (haut de l'image = x maximal). Usage : python3 -I generer_chene_clair_banc.py sortie/
import sys,os,numpy as np,cv2
out=sys.argv[1]
CL,FO,PO,RA=map(np.float32,((222,203,170),(184,158,122),(138,106,70),(240,226,198)))
lis=lambda a,b,v:(lambda u:u*u*(3-2*u))(np.clip((v-a)/(b-a),0,1))
def bruit(H,W,sy,sx,s):
    r=np.random.default_rng(s).standard_normal((H,W)).astype(np.float32)
    ky=np.fft.fftfreq(H)[:,None]*2*np.pi; kx=np.fft.rfftfreq(W)[None]*2*np.pi
    g=np.fft.irfft2(np.fft.rfft2(r)*np.exp(-.5*((ky*sy)**2+(kx*sx)**2)),s=(H,W)).astype(np.float32); return (g-g.mean())/g.std()
def courbe(x,sig,s):
    """bruit lisse 1D (ecart-type 1), echelle sig mm, evalue en x (mm)"""
    g=np.arange(x.min()-5*sig,x.max()+5*sig,sig/8.); r=np.random.default_rng(s).standard_normal(len(g)+80)
    k=np.exp(-.5*(np.arange(-40,41)/8.)**2); v=np.convolve(r,k,'valid'); v=(v-v.mean())/v.std(); return np.interp(x,g,v).astype(np.float32)
def teinte(f,var,fib,zone):
    tard=lis(.22,.45,f)*(1-.35*lis(.8,1.,f)); k=np.clip(.16+.42*tard*var+.15*fib+.12*zone,0,1)[...,None]; return CL*(1-k)+FO*k
def cernes(c,s):
    R=np.random.default_rng(s); b=np.r_[-400,-400+np.cumsum(R.uniform(1.7,3.1,500))]
    i=np.clip(np.searchsorted(b,c)-1,0,len(b)-2); return (c-b[i])/(b[i+1]-b[i]),R.uniform(.55,1.15,len(b)).astype(np.float32)[i]
def planche(L,W,pm,angle,s):
    """face d'une planche L (fil) x W mm ; angle = inclinaison des cernes sur la face (90 = quartier pur, 60 = faux-quartier)"""
    R=np.random.default_rng(s); H,Wp=int(L*pm),int(W*pm)
    x=((H-np.arange(H)-.5)/pm).astype(np.float32); a=((np.arange(Wp)+.5)/pm).astype(np.float32)[None]
    X=x[:,None]; sa,ca=np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))
    c=a*sa+(.011*R.choice([-1,1])*X+.45*courbe(x,22,s+1)[:,None]+.10*courbe(x,5,s+2)[:,None])
    t=a*ca+(.085*R.choice([-1,1])*X+.55*courbe(x,16,s+3)[:,None]+.07*courbe(x,5,s+4)[:,None])+.35*np.sin(c/5.)
    f,var=cernes(c,s+5)
    py=pm; img=teinte(f,var,bruit(H,Wp,4*py,.06*pm,s+6)*.7+bruit(H,Wp,14*py,.3*pm,s+7)*.8,bruit(H,Wp,30*py,5*pm,s+8))
    # pores (memes regles que le manche)
    m=np.zeros((H,Wp),np.uint8); n=int(3.4*L*W); Xp,Yp,U=R.random(n)*Wp,R.random(n)*H,R.random(n)
    F=f[Yp.astype(int),Xp.astype(int)]; gros=F<.24; keep=np.where(gros,U<.60,U<.16)
    for xx,yy,g in zip(Xp[keep],Yp[keep],gros[keep]):
        l=R.uniform(.8,4.5)*py if g else R.uniform(.5,2.0)*py; w=(R.uniform(.09,.20) if g else R.uniform(.05,.09))*pm; v=int(R.uniform(70,230) if g else R.uniform(40,100))
        cv2.fillConvexPoly(m,np.int32(np.array([[xx-w*.3,yy-l/2],[xx+w*.4,yy-l*.35],[xx+w/2,yy],[xx+w*.3,yy+l*.4],[xx,yy+l/2],[xx-w/2,yy]])*16),v,cv2.LINE_AA,4)
    q=(cv2.GaussianBlur(m,(0,0),.8*pm/27)/255.*.78).astype(np.float32)[...,None]; img=img*(1-q)+PO*q
    # maillures : rayons de position fixe en t, longueur finie le long du fil (vectorise)
    ry=np.r_[-400,-400+np.cumsum(R.uniform(1.5,3.0,600))]; rw=R.uniform(.09,.19,len(ry)).astype(np.float32)
    i=np.clip(np.searchsorted(ry,t),1,len(ry)-1)
    G=np.arange(len(ry)); pres=np.zeros(t.shape,np.float32); d=np.full(t.shape,9.,np.float32); wl=np.zeros(t.shape,np.float32)
    xs=np.linspace(x.min(),x.max(),max(64,int(L/1.5)))
    lo,hi=max(int(i.min())-1,0),int(i.max())+1
    tab=np.zeros((len(ry),len(xs)),np.float32); tab[lo:hi]=np.stack([courbe(xs,4.5,1000+s*700+kk) for kk in range(lo,hi)])
    k=np.searchsorted(xs,x)[:,None].clip(0,len(xs)-1)
    for j in (i-1,i):
        p=tab[j,k]*1.1-.1; p=np.clip(p,0,1); dj=np.abs(t-ry[j])
        sel=dj<d; d=np.where(sel,dj,d); pres=np.where(sel,p,pres); wl=np.where(sel,rw[j],wl)
    r=np.clip((wl*1.5*pres/2-d)/.05+.5,0,1)*np.clip(pres*3,0,1)*.72
    img=img*(1-r[...,None])+RA*r[...,None]
    fr=lis(1.7,2.6,bruit(H,Wp,.35*py,.05*pm,s+9))*.35; img=img*(1-fr[...,None])+RA*fr[...,None]
    return img
def bout(N,mm,angle,s):
    R=np.random.default_rng(s); p=N/mm; v=(np.arange(N)+.5)/p; A,E=np.meshgrid(v,v)
    sa,ca=np.sin(np.deg2rad(angle)),np.cos(np.deg2rad(angle))
    c=A*sa-E*ca+E*E/400; t=A*ca+E*sa+.35*np.sin(c/5.)
    f,var=cernes(c,s); im=teinte(f,var,bruit(N,N,.05*p,.05*p,s+1)*.8,bruit(N,N,4*p,4*p,s+2))
    X=((t+500)*p*.95).astype(np.float32)%N; Y=((c+500)*p*.95).astype(np.float32)%N
    fl=cv2.remap(bruit(N,N,.9*p,.10*p,s+3),X,Y,cv2.INTER_LINEAR); fl=lis(-.1,.9,fl)*lis(.2,.4,f); im=im*(1-.75*fl[...,None])+np.float32((146,116,80))*.75*fl[...,None]
    m=np.zeros((N,N),np.uint8)
    for ax,ay,u in R.random((int(26*mm*mm),3)):
        X0,Y0=ax*N,ay*N; ff=f[int(Y0),int(X0)]
        if ff<.22 and u<.45: cv2.circle(m,(int(X0*16),int(Y0*16)),int(R.uniform(.05,.115)*p*16),int(R.uniform(140,240)),-1,cv2.LINE_AA,4)
        elif u<.10: cv2.circle(m,(int(X0*16),int(Y0*16)),int(.035*p*16),120,-1,cv2.LINE_AA,4)
    q=(m/255.*.85).astype(np.float32)[...,None]; im=im*(1-q)+np.float32((112,82,50))*q
    ry=np.r_[-400,-400+np.cumsum(R.uniform(1.5,3.0,600))]; i=np.clip(np.searchsorted(ry,t),1,len(ry)-1)
    d=np.minimum(np.abs(t-ry[i-1]),np.abs(t-ry[i])); r=np.clip((.07-d)/.05+.5,0,1)*.85; im=im*(1-r[...,None])+RA*r[...,None]
    dd=np.abs(((t*4.2)%1)-.5); fin=np.clip((.06-dd)/.05,0,1)*.30; im=im*(1-fin[...,None])+RA*fin[...,None]
    return im*.95
def sauve(n,a): cv2.imwrite(os.path.join(out,n),np.clip(a,0,255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93]); print(n,a.shape[:2],a.reshape(-1,3).mean(0).round(),flush=True)
if __name__=='__main__':
    # assise B01 : 2 planches collees de 165 mm, 1440 mm de long (dessus et dessous, chants compris)
    sauve('B01_assise_fil.jpg',np.hstack([planche(1440,165,6,78,11),planche(1440,165,6,66,12)]))
    for n,s in (('B02',21),('B03',31)): sauve(n+'_pied_fil.jpg',np.hstack([planche(450,165,8,82,s),planche(450,165,8,70,s+1)]))
    sauve('B04_traverse_fil.jpg',planche(1400,110,6,75,41))
    for n,s,ang in (('B01',51,78),('B02',61,82),('B03',71,70),('B04',81,75)): sauve(n+'_bout.jpg',bout(1200,110,ang,s))
