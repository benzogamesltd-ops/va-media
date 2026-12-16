# 2026-12-16 Mafia Online quiz reel (EN): "Christmas party. One of them is the MAFIA." Run here: python3 gen.py -> reel.html
D=24.0;kf=[];n=[0]
def p(t):return max(0,min(100,t/D*100))
def win(a,b,fade=.5,move=True):
    n[0]+=1;k=f"w{n[0]}";tr="translateY(30px)" if move else "none"
    first=a<=0
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:{1 if first else 0};transform:{'none' if first else tr}}}{p(a+fade):.3f}%,{p(b-.5):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:{1 if b>=D else 0};transform:none}}}}")
    return f"animation:{k} {D}s linear both"
def kb(a,b,s0,s1,x=0):
    n[0]+=1;k=f"k{n[0]}";kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{transform:scale({s0})}}{p(b):.3f}%,100%{{transform:scale({s1}) translateX({x}px)}}}}");return f"animation:{k} {D}s linear both"
def pop(a,b):
    n[0]+=1;k=f"p{n[0]}"
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:0;transform:scale(.4)}}{p(a+.35):.3f}%{{opacity:1;transform:scale(1.15)}}{p(a+.55):.3f}%,{p(b-.5):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:0;transform:none}}}}")
    return f"animation:{k} {D}s linear both"
H=[];A=H.append
BOX='<span class="box">'
def img(src,a,b,s0,s1,x=0,flt=""):
    A(f'<div class="sc" style="{win(a,b,.5,False)}"><div class="im" style="background-image:url({src});{flt}{kb(a,b,s0,s1,x)}"></div><div class="vig"></div></div>')
def t(a,b,top,html,cls="t"):A(f'<div class="{cls}" style="top:{top}px;{win(a,b)}">{html}</div>')
# S1 hook 0-4.6 (frame 0 = cover: hook + photo + logo + site)
img("s1.jpg",0,4.9,1.03,1.12)
A(f'<img class="blogo" src="logo.png" style="{win(0,4.6,.01,False)}">')
t(0,4.6,960,'<span class="pill red">CHRISTMAS PARTY 🎄</span><br>'+BOX+'One of them<br>is the <b class="gold">MAFIA</b> 🕵️</span>')
A(f'<div class="site" style="{win(0,4.6,.01,False)}">🎮 benzogames.com</div>')
# S2 4.6-9.2 lights out, empty chair
img("s2b.jpg",4.4,9.5,1.12,1.02,-20,"filter:brightness(1.3) saturate(1.05);")
t(4.8,9.2,230,BOX+'The lights went out 🕯️<br>Now one chair<br>is <b class="gold">empty</b> 😱</span>',"t sm")
# S3 9.2-14.4 quiz A/B/C
img("s3.jpg",9.0,14.7,1.0,1.04)
t(9.4,14.4,150,BOX+'Who is <b class="gold">lying</b>? 🤔</span>',"t sm")
for L,x,a in (("A",185,9.9),("B",540,10.3),("C",900,10.7)):
    A(f'<div class="abc" style="left:{x-70}px;top:1010px;{pop(a,14.4)}">{L}</div>')
t(11.2,14.4,1430,BOX+'Comment <b class="gold">A, B or C</b> ↓</span>',"t sm")
# S4 14.4-19.4 play with friends
img("s4.jpg",14.2,19.7,1.02,1.1,15)
t(14.6,19.4,1390,BOX+'Find out tonight:<br>play <b class="gold">Mafia Online</b><br>with friends 🎮</span>',"t sm")
# S5 end 19.4-24
A(f'''<div class="end" style="{win(19.2,24.0,.5,False)}"><img class="elogo" src="logo.png"><div class="e1">MAFIA<br><span>ONLINE</span></div>
<div class="e2">Free in your browser · No download<br>Friends or bots · EN · DE · RU</div>
<div class="e3">Who's the mafia? Comment ↓</div><div class="url">benzogames.com</div></div>''')
css=open('style.css').read()+'''
.box{background:rgba(158,11,34,.82)}
.blogo{position:absolute;left:400px;top:70px;width:280px;height:280px;object-fit:contain;filter:drop-shadow(0 6px 18px rgba(0,0,0,.5));z-index:30}
.site{position:absolute;left:260px;right:260px;top:1690px;text-align:center;background:#fff;color:#C8102E;font:900 50px Montserrat;border-radius:60px;padding:18px 0;box-shadow:0 0 0 5px #C8102E,0 12px 30px rgba(0,0,0,.35);z-index:30}
.abc{position:absolute;width:140px;height:140px;border-radius:50%;background:#C8102E;color:#fff;font:900 92px/140px Montserrat;text-align:center;box-shadow:0 0 0 7px #fff,0 12px 30px rgba(0,0,0,.4)}
.end{background:radial-gradient(900px 700px at 50% 25%,#FFFFFF,transparent 70%),linear-gradient(170deg,#FFFFFF,#F3F3F3)}
.elogo{position:absolute;left:340px;top:170px;width:400px;height:400px;object-fit:contain}
.e1{top:620px;font-size:150px;color:#2A0A10}.e1 span{color:#C8102E}
.e2{top:980px;font:700 48px/1.4 Inter,Arial;color:#5A1420}
.e3{left:70px;right:70px;top:1200px;font-size:50px;padding:22px 0}
.url{left:150px;right:150px;top:1430px;font-size:78px;padding:26px 0;box-shadow:0 0 0 6px #E5C46B}
'''
snow='<div class="snow" id="sn"></div><script>const s=document.getElementById("sn");for(let i=0;i<50;i++){const e=document.createElement("i");const z=5+(i*7)%10;e.style.cssText=`left:${(i*67)%1080}px;width:${z}px;height:${z}px;animation-duration:${10+(i*13)%8}s;animation-delay:-${(i*31)%16}s;opacity:${.55+(i%5)/10}`;s.appendChild(e)}</script>'
open('reel.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{"".join(kf)}</style></head><body>{"".join(H)}<div class="frame"></div>{snow}</body></html>')
