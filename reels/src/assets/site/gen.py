# 2026-12-15 Website (landing page) for a candle shop — Before -> After reel (EN). Run here: python3 gen.py -> reel.html
D=24.0;kf=[];n=[0]
def p(t):return max(0,min(100,t/D*100))
def win(a,b,fade=.5,move=True):
    n[0]+=1;k=f"w{n[0]}";tr="translateY(30px)" if move else "none";first=a<=0
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:{1 if first else 0};transform:{'none' if first else tr}}}{p(a+fade):.3f}%,{p(b-.5):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:{1 if b>=D else 0};transform:none}}}}")
    return f"animation:{k} {D}s linear both"
def kb(a,b,s0,s1,x=0):
    n[0]+=1;k=f"k{n[0]}";kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{transform:scale({s0})}}{p(b):.3f}%,100%{{transform:scale({s1}) translateX({x}px)}}}}");return f"animation:{k} {D}s linear both"
def pop(a,b):
    n[0]+=1;k=f"p{n[0]}"
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:0;transform:scale(.6) translateY(40px)}}{p(a+.35):.3f}%{{opacity:1;transform:scale(1.04)}}{p(a+.5):.3f}%,{p(b-.4):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:0;transform:none}}}}")
    return f"animation:{k} {D}s linear both"
H=[];A=H.append
BOX='<span class="box">'
def img(src,a,b,s0,s1,x=0):
    A(f'<div class="sc" style="{win(a,b,.5,False)}"><div class="im" style="background-image:url({src});{kb(a,b,s0,s1,x)}"></div><div class="vig"></div></div>')
def t(a,b,top,html,cls="t"):A(f'<div class="{cls}" style="top:{top}px;{win(a,b)}">{html}</div>')
# S1 hook 0-4.8
img("s1.jpg",0,5.0,1.04,1.13)
t(0,4.8,800,'<span class="pill red">CANDLE SHOP</span><br>'+BOX+'Her website was<br>stuck in <b class="gold">2009</b> 😬</span>')
# S2 BEFORE 4.8-9.6 (old site mock-up)
A(f'<div class="sc studio" style="{win(4.6,9.8,.5,False)}"></div>')
t(4.8,9.6,150,'<span class="pill red">BEFORE</span><br><span class="dk">Slow. Broken on phones.<br><b class="rd">Zero orders</b> 😬</span>',"t sm")
A(f'<div class="phone old" style="{win(5.0,9.6,.5)}"><div class="o1">Welcome to my<br>homepage!!!</div><div class="o2">🚧 UNDER CONSTRUCTION 🚧</div><div class="o3">▢ image not found</div><div class="o4">Click <u>here</u> for products<br>Call us for prices</div><div class="o5">visitors: 000017</div><div class="err">⏳ Loading… 12 s</div></div>')
# S3 AFTER 9.6-15.2 (new landing page builds itself; music hit at 9.6)
A(f'<div class="sc studio2" style="{win(9.4,15.4,.5,False)}"></div>')
t(9.6,15.2,200,'<span class="pill red">AFTER</span><br><span class="dk">A new<br><b class="rd">landing page</b> ✨</span>',"t sm")
A(f'<div class="phone new" style="{win(9.8,15.2,.4)}">'
  f'<div class="nh" style="{pop(10.3,15.2)}"><div class="nhi"></div><div class="nht">Handmade candles<br><small>Christmas gift sets 🎁</small></div></div>'
  f'<div class="nb" style="{pop(11.2,15.2)}">Order now →</div>'
  f'<div class="nc" style="{pop(12.0,15.2)}"><span>🕯️ Gift sets</span><span>🚚 Delivery</span></div>'
  f'<div class="nd" style="{pop(12.8,15.2)}">⚡ Fast · 📱 Mobile · 🔎 Google-ready</div>'
  '</div>')
# S4 happy 15.2-19.8
img("s2.jpg",15.0,20.0,1.02,1.12,15)
t(15.2,19.8,1380,BOX+'Now orders come in.<br><b class="gold">Even at night</b> 🎄</span>',"t sm")
# S5 end 19.8-24
A(f'<div class="end" style="{win(19.6,24.0,.5,False)}"><div class="e1">A website<br>that <span>sells</span> ✨</div><div class="e2">Landing page: fast, mobile,<br>ready for Google</div><div class="e3">from 390 € + VAT</div><div class="logo">VA</div><div class="brand">VA Corporation</div><div class="url">va-corporation.github.io</div></div>')
css=open('style.css').read()
snow='<div class="snow" id="sn"></div><script>const s=document.getElementById("sn");for(let i=0;i<50;i++){const e=document.createElement("i");const z=5+(i*7)%10;e.style.cssText=`left:${(i*67)%1080}px;width:${z}px;height:${z}px;animation-duration:${10+(i*13)%8}s;animation-delay:-${(i*31)%16}s;opacity:${.55+(i%5)/10}`;s.appendChild(e)}</script>'
open('reel.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{"".join(kf)}</style></head><body>{"".join(H)}<div class="frame"></div>{snow}</body></html>')
