"""prévia: ver.py zumbi|afogado|deserto <saída.png> [pose]"""
import sys
from comum import *
q,sai,*r=sys.argv[1:]; M_=__import__(q); pose=(r or ['parado'])[0]; f=lambda m,y:foto(m,y,6,1400); Ls=[]
for v in 'abc':
    m=pronto(q+v,getattr(M_,v)(pose)); a,b=medidas(m[0]); print(q,v,'caixas',conta(m[0]),np.round((b-a)/16,2),m[0]['tam']); I_=[f(m,y) for y in(0,35,90,205)]; Ls.append((I_+[preta(I_[1])],[v.upper(),'3/4','lado','costas',''],int(max(np.ptp(np.where(k)[0]) for _,k in I_)+80)))
salva(sai,Ls)
