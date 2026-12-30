"""prévia: ver.py <saída.png> [pose] [letras]"""
import sys
from comum import *
import golem
sai,*r=sys.argv[1:]; pose=(r or ['parado'])[0]; Ls=[]
for v in (r[1] if len(r)>1 else 'efg'):
    m=pronto('ferro_'+v,getattr(golem,v)(pose)); a,b=medidas(m[0]); print(v,'caixas',conta(m[0]),'l,a,p',np.round((b-a)/16,2),'baixo',round(b[1],1),m[0]['tam']); I_=[foto(m,y,5,1400) for y in(0,35,90,205)]; Ls.append((I_+[preta(I_[1])],[v.upper(),'3/4','lado','costas',''],int(max(np.ptp(np.where(k)[0]) for _,k in I_)+80)))
salva(sai,Ls)
