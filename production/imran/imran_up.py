"""Real-ESRGAN x4 (anime 6B) upscaling, then resize to 1920x1080."""
import sys, glob, os, torch, torch.nn as nn, torch.nn.functional as F, numpy as np
from PIL import Image
class RDB(nn.Module):
    def __init__(s, nf=64, gc=32):
        super().__init__()
        s.conv1=nn.Conv2d(nf,gc,3,1,1); s.conv2=nn.Conv2d(nf+gc,gc,3,1,1); s.conv3=nn.Conv2d(nf+2*gc,gc,3,1,1)
        s.conv4=nn.Conv2d(nf+3*gc,gc,3,1,1); s.conv5=nn.Conv2d(nf+4*gc,nf,3,1,1); s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        x1=s.l(s.conv1(x)); x2=s.l(s.conv2(torch.cat((x,x1),1))); x3=s.l(s.conv3(torch.cat((x,x1,x2),1)))
        x4=s.l(s.conv4(torch.cat((x,x1,x2,x3),1))); x5=s.conv5(torch.cat((x,x1,x2,x3,x4),1)); return x5*0.2+x
class RRDB(nn.Module):
    def __init__(s,nf=64,gc=32):
        super().__init__(); s.rdb1=RDB(nf,gc); s.rdb2=RDB(nf,gc); s.rdb3=RDB(nf,gc)
    def forward(s,x): return s.rdb3(s.rdb2(s.rdb1(x)))*0.2+x
class RRDBNet(nn.Module):
    def __init__(s,nb=6,nf=64):
        super().__init__(); s.conv_first=nn.Conv2d(3,nf,3,1,1); s.body=nn.Sequential(*[RRDB(nf) for _ in range(nb)])
        s.conv_body=nn.Conv2d(nf,nf,3,1,1); s.conv_up1=nn.Conv2d(nf,nf,3,1,1); s.conv_up2=nn.Conv2d(nf,nf,3,1,1)
        s.conv_hr=nn.Conv2d(nf,nf,3,1,1); s.conv_last=nn.Conv2d(nf,3,3,1,1); s.l=nn.LeakyReLU(0.2,True)
    def forward(s,x):
        f=s.conv_first(x); f=f+s.conv_body(s.body(f))
        f=s.l(s.conv_up1(F.interpolate(f,scale_factor=2,mode='nearest'))); f=s.l(s.conv_up2(F.interpolate(f,scale_factor=2,mode='nearest')))
        return s.conv_last(s.l(s.conv_hr(f)))
torch.set_num_threads(4)
m=RRDBNet(); sd=torch.load(sys.argv[1],map_location='cpu'); m.load_state_dict(sd.get('params_ema',sd.get('params',sd))); m.eval()
os.makedirs(sys.argv[3],exist_ok=True)
for p in sorted(glob.glob(sys.argv[2]+'/*.png')):
    out=os.path.join(sys.argv[3],os.path.basename(p))
    if os.path.exists(out): continue
    im=np.asarray(Image.open(p).convert('RGB'),np.float32)/255
    x=torch.from_numpy(im).permute(2,0,1)[None]
    with torch.no_grad():
        tiles=[]; H,W=x.shape[2:]; T=180; pad=10; y=torch.zeros(1,3,H*4,W*4)
        for i in range(0,H,T):
            for j in range(0,W,T):
                i0,j0=max(0,i-pad),max(0,j-pad); i1,j1=min(H,i+T+pad),min(W,j+T+pad)
                o=m(x[:,:,i0:i1,j0:j1])
                y[:,:,i*4:min(H,i+T)*4,j*4:min(W,j+T)*4]=o[:,:,(i-i0)*4:(i-i0+min(T,H-i))*4,(j-j0)*4:(j-j0+min(T,W-j))*4]
    r=(y[0].clamp(0,1).permute(1,2,0).numpy()*255).round().astype(np.uint8)
    Image.fromarray(r).resize((1920,1080),Image.LANCZOS).save(out)
    print('up',out,flush=True)
