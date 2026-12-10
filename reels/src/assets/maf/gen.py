import sys
L=sys.argv[1]
T={'de':dict(
 h1='<span style="font-size:82px">Einer deiner Freunde<br>ist die <b class="gold">MAFIA</b> 🕵️</span>',h1b='Findest du heraus, wer?',
 h2='<b class="gold">12 Rollen</b><br>Don · Arzt · Kommissar<br>Wahnsinniger · Schöne…',
 h3='🌙 Die Stadt schläft ein…<br>die Mafia wählt ein Opfer',
 h4='☀️ Tag: diskutieren,<br>abstimmen, <b class="gold">Mafia finden</b>',h4b='Mit Freunden oder Bots · DE·EN·RU',
 e1='MAFIA<br><span>ONLINE</span>',e2='Kostenlos im Browser<br>Ohne Download',e3='Wer ist die Mafia<br>unter deinen Freunden? 👇'),
 'en':dict(
 h1='One of your friends<br>is the <b class="gold">MAFIA</b> 🕵️',h1b='Can you find out who?',
 h2='<b class="gold">12 roles</b><br>Don · Doctor · Detective<br>Maniac · Beauty…',
 h3='🌙 The city falls asleep…<br>the mafia picks a victim',
 h4='☀️ Day: discuss,<br>vote, <b class="gold">find the mafia</b>',h4b='With friends or bots · RU · EN · DE',
 e1='MAFIA<br><span>ONLINE</span>',e2='Free in your browser<br>No download',e3='Who is the mafia<br>among your friends? 👇'),
 'ru':dict(
 h1='Один из твоих друзей —<br><b class="gold">МАФИЯ</b> 🕵️',h1b='Сможешь вычислить?',
 h2='<b class="gold">12 ролей</b><br>Дон · Доктор · Комиссар<br>Маньяк · Красотка…',
 h3='🌙 Город засыпает…<br>мафия выбирает жертву',
 h4='☀️ День: спорьте,<br>голосуйте, <b class="gold">ищите мафию</b>',h4b='С друзьями или с ботами · RU·EN·DE',
 e1='МАФИЯ<br><span>ОНЛАЙН</span>',e2='Бесплатно в браузере<br>Без скачивания',e3='Кто мафия<br>среди твоих друзей? 👇')}[L]
D=24.0;kf=[];n=[0]
def p(t):return max(0,min(100,t/D*100))
def win(a,b,fade=.5,move=True):
    n[0]+=1;k=f"w{n[0]}";tr="translateY(30px)" if move else "none"
    kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{opacity:{1 if a<=0 else 0};transform:{'none' if a<=0 else tr}}}{p(a+fade):.3f}%,{p(b-.5):.3f}%{{opacity:1;transform:none}}{p(b):.3f}%,100%{{opacity:0;transform:none}}}}")
    return f"animation:{k} {D}s linear both"
def kb(a,b,s0,s1):
    n[0]+=1;k=f"k{n[0]}";kf.append(f"@keyframes {k}{{0%,{p(a):.3f}%{{transform:scale({s0})}}{p(b):.3f}%,100%{{transform:scale({s1})}}}}");return f"animation:{k} {D}s linear both"
H=[];a=H.append
def bg(img,a_,b_,dark=.35):
    a(f'<div class="sc" style="{win(a_,b_,.6,False)}"><div class="im" style="background-image:url({img});{kb(a_,b_,1.15,1.3)}"></div><div class="sh" style="background:rgba(10,8,30,{dark})"></div></div>')
def txt(a_,b_,top,html,cls="t"):a(f'<div class="{cls}" style="top:{top}px;{win(a_,b_)}">{html}</div>')
# S1 night bg + don card
bg("bg_night.jpg",0,5.2,.25)
a(f'<div class="card c0" style="{win(0,5.0,.01,False)}"><img src="role_don.jpg"></div>')
txt(0,5.0,215,T['h1']);txt(0,5.0,1560,T['h1b'],"t sm")
# S2 role fan
bg("bg_night.jpg",4.8,10,.45)
roles=['role_doctor','role_cop','role_don','role_beauty','role_maniac']
for i,r in enumerate(roles):
    rot=(i-2)*9;x=60+i*165;y=760+abs(i-2)*40
    a(f'<div class="fan" style="left:{x}px;top:{y}px;--r:{rot}deg;z-index:{10-abs(i-2)};{win(5.0+i*.25,9.8,.4)}"><img src="{r}.jpg"></div>')
txt(5.0,9.8,250,T['h2'])
# S3 night phone
bg("bg_night.jpg",9.6,15,.5)
a(f'<div class="phone" style="{win(9.8,14.8,.5)}"><img src="night_{L}.png"></div>')
txt(9.8,14.8,220,T['h3'],"t sm")
# S4 day phone
bg("bg_day.jpg",14.6,19.8,.35)
a(f'<div class="phone" style="{win(14.8,19.6,.5)}"><img src="day_{L}.png"></div>')
txt(14.8,19.6,220,T['h4'],"t sm");txt(15.6,19.6,1700,T['h4b'],"t xs")
# end
a(f'<div class="end" style="{win(19.5,24,.6,False)}"><img class="lg" src="logo-512.png"><div class="e1">{T["e1"]}</div><div class="e2">{T["e2"]}</div><div class="url">benzogames.com</div><div class="e3">{T["e3"]}</div><div class="by">by VA Corporation</div></div>')
a(f'<img class="bz" src="benzo.png" style="{win(0,19.6,.01,False)}">')
css=open('style.css').read()
open(f'reel_{L}.html','w').write(f'<!DOCTYPE html><html><head><meta charset="utf-8"><style>{css}{"".join(kf)}</style></head><body>{"".join(H)}<div class="frame"></div></body></html>')
