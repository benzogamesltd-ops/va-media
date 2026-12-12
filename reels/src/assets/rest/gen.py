# 2026-12-12 restaurant AI agent reel (EN). Run in this folder: python3 gen.py -> reel.html
D=24.0;kf=[];n=[0]
def p(t):return max(0,min(100,t/D*100))
def win(a,b,fade=.5,move=True):
    n[0]+=1;k=f"w{n[0]}";tr="translateY(30px)" if move else "none"
    first=a<=0
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:{1 if first else 0};transform:{'none' if first else tr}}}{p(a+fade):.3f}%,{p(b-.5):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:{1 if b>=D else 0};transform:none}}}}")
    return f"animation:{k} {D}s linear both"
def kb(a,b,s0,s1,x=0):
    n[0]+=1;k=f"k{n[0]}";kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{transform:scale({s0})}}{p(b):.3f}%,100%{{transform:scale({s1}) translateX({x}px)}}}}");return f"animation:{k} {D}s linear both"
H=[];A=H.append
def img(src,a,b,s0,s1,x=0):
    A(f'<div class="sc" style="{win(a,b,.5,False)}"><div class="im" style="background-image:url({src});{kb(a,b,s0,s1,x)}"></div><div class="vig"></div></div>')
def t(a,b,top,html,cls="t"):A(f'<div class="{cls}" style="top:{top}px;{win(a,b)}">{html}</div>')
# S1 hook 0-5.0
img("s1.jpg",0,5.3,1.04,1.14)
t(0,5.0,600,'<span class="pill red">DECEMBER</span><br><span style="display:inline-block;background:rgba(150,10,30,.72);border-radius:40px;padding:18px 26px 22px;box-shadow:0 10px 40px rgba(0,0,0,.3)"><span style="white-space:nowrap;font-size:92px">Every table booked.</span><br>The phone<br><b class="gold">won\'t stop</b> 📞</span>')
# S2 5.0-9.8
img("s2.jpg",4.8,10.0,1.12,1.02,-20)
t(5.0,9.8,1300,'<span style="display:inline-block;background:rgba(150,10,30,.72);border-radius:40px;padding:18px 26px 22px;box-shadow:0 10px 40px rgba(0,0,0,.3)">She\'s cooking.<br>Every missed call<br>= an <b class="gold">empty table</b> 💸</span>',"t sm")
# S3 chat 9.8-16.6
A(f'<div class="sc chat" style="{win(9.6,16.8,.5,False)}"></div>')
t(9.8,16.6,170,'So she got<br>an <b class="gold">AI agent</b> 🤖')
bub=[("bq",11.0,640,"Table for 12, Dec 20? 🎄"),("br",12.0,770,"🤖 Booked for 19:00 ✅"),("bq",13.3,960,"Vegetarian menu?"),("br",14.2,1090,"🤖 Sent! Here it is 🥗"),("bq",15.0,1280,"¿Mesa para 4 mañana?"),("br",15.5,1410,"🤖 ¡Sí! Reservada ✅")]
for c,a,top,s in bub:A(f'<div class="{c}" style="top:{top}px;{win(a,16.6,.4)}">{s}</div>')
# S4 16.6-20.6
img("s3.jpg",16.4,20.8,1.02,1.12,15)
t(16.6,20.6,1420,'<span style="display:inline-block;background:rgba(150,10,30,.72);border-radius:40px;padding:18px 26px 22px;box-shadow:0 10px 40px rgba(0,0,0,.3)"><b class="gold">Full house.</b> 🥂<br>Zero missed calls</span>',"t sm")
# S5 end 20.6-24
A(f'<div class="end" style="{win(20.4,24.0,.5,False)}"><div class="e1">Never miss<br>a booking<br><span>again</span> 🎄</div><div class="e2">AI agent for restaurants:<br>calls, chats & bookings 24/7</div><div class="e3">from 490 € + VAT</div><div class="logo">VA</div><div class="brand">VA Corporation</div><div class="url">va-corporation.github.io</div></div>')
css=open('style.css').read()
snow='<div class="snow" id="sn"></div><script>const s=document.getElementById("sn");for(let i=0;i<50;i++){const e=document.createElement("i");const z=5+(i*7)%10;e.style.cssText=`left:${(i*67)%1080}px;width:${z}px;height:${z}px;animation-duration:${10+(i*13)%8}s;animation-delay:-${(i*31)%16}s;opacity:${.55+(i%5)/10}`;s.appendChild(e)}</script>'
open('reel.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{"".join(kf)}</style></head><body>{"".join(H)}<div class="frame"></div>{snow}</body></html>')
