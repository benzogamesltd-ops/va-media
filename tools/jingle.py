#!/usr/bin/env python3
"""Light festive pop arrangement of "Jingle Bells" (J. Pierpont, 1857 — public domain melody), numpy only.
  python3 tools/jingle.py OUT.wav [--bpm 160] [--key 0] [--seed 1]
16 bars = 24 s at 160 bpm. Music-box + pluck lead, sleigh bells, soft kick/clap, Rhodes chords, warm bass.
"""
import argparse, numpy as np, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from producer import SR, hz, env, place, kick, clap, jingle, celesta, pluck, keys, sub, pad, reverb, chorus, duck_curve, glue, fft_filter
import wave
E,F,G,C5,D,A=64,65,67,72,62,69
c4=60
# (midi, beats)
MEL=[(E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(c4,1.5),(D,.5),(E,4),
     (F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(E,1),(D,1),(D,1),(E,1),(D,2),(G,2),
     (E,1),(E,1),(E,2),(E,1),(E,1),(E,2),(E,1),(G,1),(c4,1.5),(D,.5),(E,4),
     (F,1),(F,1),(F,1.5),(F,.5),(F,1),(E,1),(E,1),(E,.5),(E,.5),(G,1),(G,1),(F,1),(D,1),(c4,4)]
CH=[0,0,0,0,5,0,2,7,0,0,0,0,5,0,7,0]  # bar roots rel C: C C C C F C D G | C C C C F C G C
def main():
    ap=argparse.ArgumentParser();ap.add_argument("out");ap.add_argument("--bpm",type=float,default=160);ap.add_argument("--key",type=int,default=0);ap.add_argument("--seed",type=int,default=1)
    a=ap.parse_args();rng=np.random.default_rng(a.seed);b=60/a.bpm;k=a.key
    assert abs(sum(d for _,d in MEL)-64)<1e-9
    n=int(64*b*SR)+SR;L=np.zeros((n,2));R=np.zeros((n,2));D=np.zeros((n,2))
    t=0
    for m,d in MEL:
        place(L,celesta(m+12+k,d*b*0.95),t,pan=0.12,gain=0.42)
        place(L,pluck(m+k,d*b*0.9,bright=0.8),t,pan=-0.12,gain=0.30)
        t+=d*b
    kicks=[]
    for bar in range(16):
        r=48+CH[bar]+k; root=r+ (0 if CH[bar]<7 else -12)
        q=[0,4,7] if CH[bar]!=2 else [0,4,7,12-2]
        for beat in range(4):
            tt=(bar*4+beat)*b
            if bar>=1 or beat>=2:
                if beat in(0,2): place(D,kick(rng,0.8),tt,gain=0.55);kicks.append(tt)
                if beat in(1,3): place(D,clap(rng),tt,gain=0.22)
            place(D,jingle(rng,1.0 if beat%2 else 0.7),tt+b/2,pan=0.3,gain=0.30)
            if bar>=2: place(D,jingle(rng,0.5),tt,pan=-0.3,gain=0.18)
            place(R,keys(root+12+q[0],b*0.45)+keys(root+12+q[1],b*0.45)+keys(root+12+q[2],b*0.45),tt+b/2,gain=0.10)
        place(R,sub(root-12,b*3.8),bar*4*b,gain=0.42)
        place(R,pad([root+12+x for x in q[:3]],b*4,rng),bar*4*b,gain=0.08)
    x=L+R*duck_curve(n,kicks,depth=0.45)[:,None]+D
    x=x+reverb(x,rng,size=1.4,mix=0.18)
    x=glue(x,thr=0.45,ratio=2.5)
    x=x[:int(64*b*SR)]
    f=int(0.6*SR);x[-f:]*=np.linspace(1,0,f)[:,None];x[:int(.01*SR)]*=np.linspace(0,1,int(.01*SR))[:,None]
    x*=0.2/np.sqrt((x**2).mean());x=np.tanh(x*1.0);x*=min(1,0.89/np.max(np.abs(x)))
    with wave.open(a.out,"wb") as w:
        w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype("<i2").tobytes())
    print(f"jingle bells pop bpm={a.bpm} key={k} dur={64*b:.1f}s")
if __name__=="__main__":main()
