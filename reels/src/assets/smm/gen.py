# 2026-12-13 AI SMM agent reel (EN). Run in this folder: python3 gen.py -> reel.html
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
BOX='<span style="display:inline-block;background:rgba(150,10,30,.74);border-radius:40px;padding:18px 30px 22px;box-shadow:0 10px 40px rgba(0,0,0,.3)">'
def img(src,a,b,s0,s1,x=0):
    A(f'<div class="sc" style="{win(a,b,.5,False)}"><div class="im" style="background-image:url({src});{kb(a,b,s0,s1,x)}"></div><div class="vig"></div></div>')
def t(a,b,top,html,cls="t"):A(f'<div class="{cls}" style="top:{top}px;{win(a,b)}">{html}</div>')
# S1 hook 0-5.0
img("s1.jpg",0,5.3,1.04,1.14)
t(0,5.0,870,'<span class="pill red">DECEMBER RUSH</span><br>'+BOX+'Busiest month.<br>Instagram:<br><b class="gold">silent</b> 😶</span>')
# S2 5.0-9.8
img("s2.jpg",4.8,10.0,1.12,1.02,-20)
t(5.0,9.8,1330,BOX+'Her last post?<br><b class="gold">3 weeks ago</b> 😬</span>',"t sm")
# S3 SMM agent 9.8-16.2
A(f'<div class="sc chat" style="{win(9.6,16.4,.5,False)}"></div>')
t(9.8,16.2,190,'So she got<br>an <b class="gold">AI SMM agent</b> 🤖')
cards=[(10.9,640,"🎬 A fresh reel every day"),(11.9,800,"🖼️ Banners + captions"),(12.9,960,"📲 Posted to Instagram<br>& Facebook"),(14.0,1180,"✅ On brand. No effort.")]
for a,top,s in cards:A(f'<div class="card" style="top:{top}px;{win(a,16.2,.4)}">{s}</div>')
# S4 16.2-20.4
img("s3.jpg",16.0,20.6,1.02,1.12,15)
t(16.2,20.4,1330,BOX+'She wraps gifts.<br>Her feed <b class="gold">runs itself</b> ✨</span>',"t sm")
# S5 end 20.4-24
A(f'<div class="end" style="{win(20.2,24.0,.5,False)}"><div class="e1">Stay visible<br>this <span>Christmas</span> 🎄</div><div class="e2">AI SMM agent: reels, banners<br>& captions every month</div><div class="e3">from 299 €/month + VAT</div><div class="logo">VA</div><div class="brand">VA Corporation</div><div class="url">va-corporation.github.io</div></div>')
css=open('style.css').read()+'.card{position:absolute;left:110px;right:110px;background:#fff;color:#9E0B22;border-radius:34px;padding:26px 34px;font:800 48px/1.2 Inter,Arial;text-align:center;box-shadow:0 14px 34px rgba(0,0,0,.3);border:4px solid #E5C46B}.e1{top:250px}.e2{top:640px}.e3{left:150px;right:150px;top:850px;font-size:54px;padding:20px 0}'
snow='<div class="snow" id="sn"></div><script>const s=document.getElementById("sn");for(let i=0;i<50;i++){const e=document.createElement("i");const z=5+(i*7)%10;e.style.cssText=`left:${(i*67)%1080}px;width:${z}px;height:${z}px;animation-duration:${10+(i*13)%8}s;animation-delay:-${(i*31)%16}s;opacity:${.55+(i%5)/10}`;s.appendChild(e)}</script>'
open('reel.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{"".join(kf)}</style></head><body>{"".join(H)}<div class="frame"></div>{snow}</body></html>')
