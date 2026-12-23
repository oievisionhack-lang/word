"""サムネイル（1280x720）。使い方: thumb.py 出力.jpg"""
import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from compose import *
s=get('h_cu');im=s.B.copy()
z=.64;M=np.array([[z,0,W*.365],[0,z,H*.365]],np.float32)
im=cv2.warpAffine(im,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
g=np.linspace(0,1,W,dtype=np.float32)[None,:,None];top=np.linspace(0,1,H,dtype=np.float32)[:,None,None]
dark=np.minimum(ss(.35,.47,g),ss(.34,.50,top));im=im*(.04+1.05*dark)+(1-dark)*np.array([.022,.030,.070],np.float32)
im=np.ascontiguousarray(finish(im,1.0,'night'),np.float32)
blit(im,txt('51.5',520,(255,255,255),(255,226,150),(150,24,10),22,glow=None),50,270,anc=(0,.5))
blit(im,txt('万円〜',270,(255,255,255),(255,226,150),(150,24,10),20),905,330,anc=(0,.5))
blit(im,txt('…だった',118,(255,255,255),None,(12,15,30),16),70,640,anc=(0,.5))
blit(im,txt('はずの夜',118,(255,255,255),None,(12,15,30),16),70,790,anc=(0,.5))
cv2.imwrite(sys.argv[1],cv2.resize(out(im),(1280,720),interpolation=cv2.INTER_AREA)[...,::-1],[1,94])
