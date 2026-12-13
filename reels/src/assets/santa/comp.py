import cv2, numpy as np, math, random, os
W,H,FPS,DUR=1080,1920,30,20.0
A,B,C,END=[cv2.imread(f) for f in ['A.jpg','B.jpg','C.jpg','end.png']]
def rgba(p):
    im=cv2.imread(p,cv2.IMREAD_UNCHANGED);return im[...,:3].astype(np.float32),(im[...,3:]/255.).astype(np.float32)
TX={k:rgba(f'txt_{k}.png') for k in ['hook','bang','cool']}
def zoom(img,s,cx,cy,dx=0,dy=0):
    M=np.float32([[s,0,(1-s)*cx+dx],[0,s,(1-s)*cy+dy]])
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def ease(x):x=max(0,min(1,x));return x*x*(3-2*x)
def lerp(a,b,t):return a+(b-a)*t
random.seed(7)
parts=[]
def spawn(n,t):
    for _ in range(n):
        ang=random.uniform(-math.pi*0.95,-math.pi*0.05);sp=random.uniform(300,1300)
        parts.append(dict(x=random.uniform(250,830),y=random.uniform(450,750),vx=math.cos(ang)*sp,vy=math.sin(ang)*sp,t0=t,life=random.uniform(1.2,3.0),r=random.uniform(2,6),deb=random.random()<0.25))
out='/tmp/frsanta';os.makedirs(out,exist_ok=True)
for f in range(int(DUR*FPS)):
    t=f/FPS
    bob=math.sin(t*2*math.pi*1.6)*5
    if t<4.2:
        fr=zoom(A,lerp(1.0,1.10,ease(t/4.2)),540,900,0,bob)
    elif t<11.2:
        k=ease((t-4.2)/6.8);shake=18*math.exp(-(t-4.2)*1.6)
        dx=shake*math.sin(t*61);dy=shake*math.cos(t*47)
        fr=zoom(B,lerp(1.04,1.20,k),540,1000,dx,dy+bob)
        # flicker glow
        g=0.06*math.sin(t*23)+0.06*math.sin(t*37)
        fr=cv2.addWeighted(fr,1.0,np.full_like(fr,(0,90,255)),max(0,g),0)
        if t>10.6:
            a=ease((t-10.6)/0.6);c=zoom(C,lerp(1.0,1.02,a),540,900,0,bob);fr=cv2.addWeighted(fr,1-a,c,a,0)
    elif t<16.6:
        fr=zoom(C,lerp(1.02,1.10,ease((t-11.2)/5.4)),540,900,0,bob*0.6)
        g=0.05*math.sin(t*19)+0.04*math.sin(t*31);fr=cv2.addWeighted(fr,1.0,np.full_like(fr,(0,90,255)),max(0,g),0)
        if t>16.0:
            a=ease((t-16.0)/0.6);fr=cv2.addWeighted(fr,1-a,zoom(END,1.0,540,960),a,0)
    else:
        fr=zoom(END,lerp(1.0,1.03,(t-16.6)/3.4),540,960)
    # particles
    if 4.1<=t<=15.5:
        spawn(40 if t<4.6 else 4,t)
    if t<17:
        ov=np.zeros_like(fr)
        for p_ in parts:
            age=t-p_['t0']
            if age<0 or age>p_['life']:continue
            x=p_['x']+p_['vx']*age;y=p_['y']+p_['vy']*age+450*age*age
            a=1-age/p_['life']
            if p_['deb']:
                cv2.rectangle(ov,(int(x),int(y)),(int(x+p_['r']*3),int(y+p_['r']*2)),(30,40,60),-1,cv2.LINE_AA)
            else:
                x2=x-p_['vx']*0.02;y2=y-(p_['vy']+900*age)*0.02
                cv2.line(ov,(int(x),int(y)),(int(x2),int(y2)),(80,200*a+40,255),max(1,int(p_['r']*a)),cv2.LINE_AA)
        fr=cv2.add(fr,ov) if True else fr
        parts=[p_ for p_ in parts if t-p_['t0']<=p_['life']]
    # flash
    if 4.0<=t<=4.7:
        a=math.exp(-((t-4.12)/0.18)**2)*0.92;fr=cv2.addWeighted(fr,1-a,np.full_like(fr,(220,240,255)),a,0)
    # texts
    for k,a0,b0 in [('hook',0,4.1),('bang',4.7,10.5),('cool',11.4,16.0)]:
        if a0<=t<=b0:
            al=1.0 if (k=='hook' and t<b0-0.25) else min(1,(t-a0)/0.3,(b0-t)/0.25)
            rgb,am=TX[k];yo=1300 if k=='cool' else 20;h=rgb.shape[0]
            roi=fr[yo:yo+h].astype(np.float32);m=am*al
            fr[yo:yo+h]=(roi*(1-m)+rgb*m).astype(np.uint8)
    cv2.imwrite(f'{out}/f{f:04d}.jpg',fr,[cv2.IMWRITE_JPEG_QUALITY,93])
print('done')
