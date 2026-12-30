"""prévia: ver.py <saída.png> [pose] [versões]"""
import sys
from comum import *
import esqueleto as M_
sai,pose,vs=(sys.argv[1:]+['parado','abc'])[:3] if len(sys.argv)>3 else (sys.argv[1],(sys.argv[2:]+['parado'])[0],'abc'); Ls=[]
for v in vs:
    m=pronto('esq_'+v+pose,getattr(M_,v)(pose)); a,b=medidas(m[0]); print(v,conta(m[0]),np.round((b-a)/16,2),m[0]['tam'],a,b); I_=[foto(m,y,6,1500) for y in(0,35,90,205)]; Ls.append((I_+[preta(I_[1])],[v.upper(),'3/4','lado','costas',''],int(max(np.ptp(np.where(k)[0]) for _,k in I_)+80)))
salva(sai,Ls)
