"""prévia: ver2.py axolote|morcego <saída.png> [pose] [escala]"""
import sys
from comum import *
import axolote,axolote_bc,morcego,morcego_bc
q,sai,*r=sys.argv[1:]; pose=r[:1]; E=float(r[1]) if len(r)>1 else 6; axolote.usa('rosa'); f=lambda m,y:foto(m,y,E,1400); Ls=[]
for v in 'bc':
    m=pronto(q+v,getattr({'axolote':axolote_bc,'morcego':morcego_bc}[q],'modelo_'+v)(*(pose if q=='morcego' else [])))
    a,b=medidas(m[0]); print(q,v,'caixas',conta(m[0]),np.round((b-a)/16,2)); Ls.append(([f(m,y) for y in(0,35,90,205)]+[preta(f(m,0))],[v.upper(),'3/4','lado','costas',''],int(max(np.ptp(np.where(f(m,y)[1])[0]) for y in(0,35,90,205))+80)))
salva(sai,Ls)
