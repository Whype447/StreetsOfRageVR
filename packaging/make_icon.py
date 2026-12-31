"""Draws the icon. usage: make_icon.py <folder with RussoOne-Regular.ttf and Anton-Regular.ttf, from github.com/google/fonts>
Needs google-chrome and Pillow. Writes icon.ico, icon-1024.png and icon/ next to this file."""
import os,tempfile
FONTS=__import__("sys").argv[1]; HERE=os.path.dirname(os.path.abspath(__file__)); TMP=tempfile.mkdtemp()
import base64,sys,subprocess
def font(f): return base64.b64encode(open(f'{FONTS}/{f}.ttf','rb').read()).decode()
INK='#120a1e'
def headset(cx,cy,w,h,tilt=0,strap=None):
    x,y=cx-w/2,cy-h/2
    return f'''<g transform="rotate({tilt} {cx} {cy})">
 {strap or ''}
 <rect x="{x-7}" y="{y-7}" width="{w+14}" height="{h+14}" rx="{h*.42}" fill="{INK}"/>
 <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{h*.36}" fill="url(#shell)"/>
 <rect x="{x+w*.055}" y="{y+h*.13}" width="{w*.89}" height="{h*.68}" rx="{h*.27}" fill="#0b1030"/>
 <rect x="{x+w*.055}" y="{y+h*.13}" width="{w*.89}" height="{h*.68}" rx="{h*.27}" fill="url(#visor)"/>
 <path d="M{x+w*.13} {y+h*.28} Q{x+w*.3} {y+h*.2} {x+w*.52} {y+h*.22} L{x+w*.36} {y+h*.5} Q{x+w*.2} {y+h*.5} {x+w*.12} {y+h*.56}Z" fill="#fff" opacity=".5"/>
 <circle cx="{x+w*.86}" cy="{y+h*.62}" r="{h*.06}" fill="#fff"/><circle cx="{x+w*.77}" cy="{y+h*.66}" r="{h*.04}" fill="#fff" opacity=".8"/>
</g>'''
def P(d,f,sw=7,extra=''): return f'<path d="{d}" fill="{f}" stroke="{INK}" stroke-width="{sw}" stroke-linejoin="round" {extra}/>'
def S(d,f,o=1): return f'<path d="{d}" fill="{f}" opacity="{o}"/>'
def fist(x,y,s,skin,dark,glove=None,flip=1):
    g=glove or skin
    return f'''<g transform="translate({x} {y}) scale({s*flip} {s})">
 {P("M-52 40 Q-66 -8 -48 -40 Q-20 -64 30 -56 Q60 -46 58 -6 Q58 34 40 52 Q-10 66 -52 40Z",g,8)}
 {S("M-46 38 Q-10 58 38 48 Q54 30 54 0 Q40 26 6 30 Q-30 32 -52 14Z",dark,.9)}
 <path d="M-22 -54 Q-28 -30 -20 -8 M6 -58 Q0 -32 8 -8 M33 -54 Q30 -30 36 -10" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>
 {P("M-50 0 Q-20 -16 22 -6 Q34 6 20 18 Q-16 22 -46 22Z",skin,7)}
</g>'''
# ---------------- the three, drawn around x=0, chin about y=100
def axel():
    sk,sd,sl='#f3b27c','#c4713f','#ffd9ab'
    return f'''
 {P("M-190 460 L-190 330 Q-185 190 -92 160 L92 160 Q185 190 190 330 L190 460Z",'#f4f4fa')}
 {S("M-186 456 L-186 326 Q-182 200 -96 166 Q-130 230 -112 328 L-112 456Z",'#a9b0d0')}{S("M40 200 Q120 210 184 260 L186 456 L20 456Z",'#c9cfe6',.8)}
 {P("M-62 92 L-66 170 Q0 236 66 170 L62 92Z",sd)}
 {P("M-104 -100 L-104 -40 Q-108 60 -66 104 Q-30 134 0 136 Q30 134 66 104 Q108 60 104 -40 L104 -100Z",sk)}
 {S("M-100 0 Q-100 62 -62 100 Q-30 128 0 131 Q-44 96 -56 40 Q-80 30 -100 0Z",sd,.75)}
 {S("M58 40 Q78 40 92 20 Q86 66 58 94 Q50 70 58 40Z",sl,.7)}
 <path d="M-34 88 Q0 78 38 84 Q34 104 2 106 Q-26 106 -34 88Z" fill="#fff" stroke="{INK}" stroke-width="6"/><path d="M-32 94 L36 92 M-10 84 L-10 104 M12 83 L12 104" stroke="{INK}" stroke-width="3.5"/>
 {P("M-118 -26 Q-150 -84 -128 -112 Q-138 -140 -112 -158 Q-108 -196 -66 -196 Q-40 -232 8 -214 Q48 -232 76 -200 Q116 -196 120 -156 Q146 -136 130 -106 Q148 -76 116 -26 Q100 -72 0 -76 Q-100 -72 -118 -26Z",'#ffc72e')}
 {S("M-112 -40 Q-136 -84 -118 -110 Q-126 -138 -102 -152 Q-84 -120 -92 -84 Q-108 -66 -112 -40Z",'#d47a12')}
 {S("M-60 -186 Q-36 -220 6 -204 Q44 -220 70 -192 Q30 -196 10 -170 Q-20 -196 -60 -186Z",'#fff0a0')}
 <path d="M-66 -188 Q-50 -150 -62 -112 M10 -206 Q16 -160 2 -116 M76 -194 Q62 -150 72 -112" fill="none" stroke="#b8640c" stroke-width="7" stroke-linecap="round"/>
 {P("M-116 -84 Q0 -124 116 -84 L114 -46 Q0 -88 -114 -46Z",'#e3202c')}{S("M20 -106 Q80 -102 110 -84 L108 -66 Q70 -84 20 -88Z",'#ff7a6a',.8)}
 {headset(0,2,232,92)}'''
def adam():
    sk,sd,sl='#9a5a32','#5f3018','#c98250'
    return f'''
 {P("M-196 330 Q-190 186 -96 160 L96 160 Q190 186 196 330Z",sk)}
 {S("M-192 326 Q-186 200 -100 168 Q-140 230 -128 326Z",sd)}{S("M130 190 Q172 210 184 262 Q160 230 124 214Z",sl)}
 {P("M-104 164 L-58 160 Q0 250 58 160 L104 164 Q128 240 122 330 L-122 330 Q-128 240 -104 164Z",'#ffd21f')}{S("M-100 170 L-84 168 Q-70 250 -76 326 L-118 326 Q-122 240 -100 170Z",'#d98a10')}
 {P("M-64 92 L-70 164 Q0 236 70 164 L64 92Z",sd)}
 {P("M-104 -110 L-104 -50 Q-108 58 -68 104 Q-32 138 0 138 Q32 138 68 104 Q108 58 104 -50 L104 -110Z",sk)}
 {S("M-100 0 Q-100 62 -64 100 Q-30 132 0 133 Q-44 96 -56 40 Q-80 30 -100 0Z",sd,.8)}{S("M58 40 Q78 40 92 20 Q86 66 58 94 Q50 70 58 40Z",sl,.7)}
 <path d="M-30 90 Q2 98 36 86" fill="none" stroke="{INK}" stroke-width="8" stroke-linecap="round"/><path d="M-14 108 Q4 113 20 106" fill="none" stroke="{sd}" stroke-width="6" stroke-linecap="round"/>
 {P("M-108 -20 Q-118 -80 -110 -120 L-82 -112 Q-88 -84 -84 -70 L-90 -20Z",'#3c2a34')}{P("M108 -20 Q118 -80 110 -120 L82 -112 Q88 -84 84 -70 L90 -20Z",'#3c2a34')}
 {P("M-112 -100 Q-118 -150 -104 -186 Q-60 -200 -10 -198 Q60 -204 106 -184 Q118 -150 112 -100 Q84 -92 78 -74 Q0 -92 -78 -74 Q-84 -92 -112 -100Z",'#241820')}
 {S("M-84 -180 Q0 -194 92 -174 Q102 -150 100 -120 Q70 -160 -84 -180Z",'#6a4a5c')}
 {headset(0,2,232,92)}'''
def blaze():
    sk,sd,sl='#f6bd90','#cf7f55','#ffe0c2'
    return f'''
 {P("M-128 -40 Q-168 60 -150 180 Q-160 250 -120 290 L130 290 Q172 240 152 170 Q168 60 128 -40Z",'#5a2413')}
 {S("M-120 0 Q-150 90 -132 180 Q-140 240 -112 280 L-80 280 Q-110 130 -96 20Z",'#33110a')}{S("M124 20 Q150 90 134 170 Q144 230 122 270 Q118 150 108 40Z",'#a04a22')}
 {P("M-168 330 Q-162 204 -78 168 L78 168 Q162 204 168 330Z",'#e01e2e')}{S("M-164 326 Q-160 214 -82 174 Q-112 236 -100 326Z",'#8e0f24')}{S("M96 190 Q146 214 158 280 Q130 236 88 214Z",'#ff7468')}
 {P("M-50 164 L0 268 L50 164Z",sk)}
 {P("M-44 90 L-50 168 Q0 220 50 168 L44 90Z",sd)}
 {P("M-94 -110 L-94 -50 Q-98 48 -52 98 Q-22 128 0 130 Q22 128 52 98 Q98 48 94 -50 L94 -110Z",sk)}
 {S("M-90 0 Q-88 56 -50 94 Q-22 122 0 125 Q-38 88 -48 40 Q-74 30 -90 0Z",sd,.65)}{S("M54 40 Q70 40 82 20 Q76 60 50 86 Q44 66 54 40Z",sl,.8)}
 <path d="M-24 84 Q-8 76 0 81 Q8 76 26 82 Q12 102 0 102 Q-14 101 -24 84Z" fill="#d4183c" stroke="{INK}" stroke-width="5"/><path d="M-22 86 Q0 90 24 84" stroke="{INK}" stroke-width="4" fill="none"/>
 {P("M-120 30 Q-152 -90 -104 -164 Q-60 -216 4 -212 Q74 -214 108 -160 Q150 -90 120 30 Q112 -40 84 -72 Q0 -96 -84 -72 Q-112 -40 -120 30Z",'#7a3318')}
 {S("M-30 -196 Q30 -210 74 -176 Q104 -146 112 -90 Q80 -160 -30 -196Z",'#d07838')}<path d="M-20 -204 Q-60 -160 -76 -104 M10 -206 Q40 -160 58 -106" fill="none" stroke="#45180b" stroke-width="7" stroke-linecap="round"/>
 {P("M-118 -84 Q0 -126 118 -84 L118 -50 Q0 -92 -118 -50Z",'#e3202c')}
 {headset(0,2,218,88)}'''
DEFS=f'''<defs>
<style>@font-face{{font-family:A;src:url(data:font/ttf;base64,{font('RussoOne-Regular')})}}@font-face{{font-family:B;src:url(data:font/ttf;base64,{font('Anton-Regular')})}}</style>
<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#160a3c"/><stop offset=".38" stop-color="#5a1470"/><stop offset=".62" stop-color="#e0355a"/><stop offset=".8" stop-color="#ff9a3c"/><stop offset="1" stop-color="#ffd65a"/></linearGradient>
<linearGradient id="shell" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#d6daea"/><stop offset="1" stop-color="#8088a8"/></linearGradient>
<linearGradient id="visor" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#27e0ff"/><stop offset=".45" stop-color="#1b55d8"/><stop offset=".75" stop-color="#3a1590"/><stop offset="1" stop-color="#ff3fa4"/></linearGradient>
<linearGradient id="fire" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff7a8"/><stop offset=".42" stop-color="#ffc21c"/><stop offset=".62" stop-color="#ff7a12"/><stop offset="1" stop-color="#d5101f"/></linearGradient>
<linearGradient id="ice" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".45" stop-color="#7ff2ff"/><stop offset=".55" stop-color="#1d9cff"/><stop offset="1" stop-color="#2a2fd0"/></linearGradient>
<linearGradient id="dark" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#120a2e" stop-opacity="0"/><stop offset=".45" stop-color="#120a2e" stop-opacity=".92"/><stop offset="1" stop-color="#0a0520"/></linearGradient>
<clipPath id="r"><rect x="16" y="16" width="992" height="992" rx="150"/></clipPath></defs>'''
import random
def city(seed,base,lo,hi,col,win):
    r=random.Random(seed); x=0; o=''
    while x<1024:
        w=r.randint(60,120); h=r.randint(lo,hi); o+=f'<rect x="{x}" y="{base-h}" width="{w}" height="{h+500}" fill="{col}"/>'
        for a in range(x+12,x+w-14,24):
            for b in range(base-h+16,base+100,34):
                if r.random()<.45: o+=f'<rect x="{a}" y="{b}" width="11" height="16" fill="{r.choice(win)}"/>'
        x+=w+r.randint(0,8)
    return o
BACK=f'''<rect width="1024" height="1024" fill="url(#sky)"/><circle cx="512" cy="330" r="250" fill="#ff9d4a" opacity="1"/>{city(3,430,120,330,'#43105e',['#ff9a5a','#d6407a'])}{city(8,560,80,290,'#200a3e',['#ffd86a','#35e0ff','#ff5aa8'])}'''
def text(t,x,y,size,fill,fam,w,out=26,ls=0,length=None):
    L=f'textLength="{length}" lengthAdjust="spacingAndGlyphs"' if length else ''
    a=f'x="{x}" y="{y}" font-family="{fam}" font-size="{size}" text-anchor="middle" letter-spacing="{ls}" {L}'
    return f'<text {a} fill="{INK}" stroke="{INK}" stroke-width="{out}" stroke-linejoin="round" transform="translate(6 10)">{t}</text><text {a} fill="none" stroke="#fff" stroke-width="{out*.42}" stroke-linejoin="round">{t}</text><text {a} fill="{fill}">{t}</text>'
def big():
    return f'''{BACK}
 <g transform="translate(222 372) scale(.98) rotate(-4)">{adam()}</g>
 <g transform="translate(802 384) scale(.98) rotate(4)">{blaze()}</g>
 <g transform="translate(512 350) scale(1.22)">{axel()}</g>
 {fist(92,610,1.12,'#9a5a32','#5f3018')}{fist(934,612,1.0,'#f6bd90','#cf7f55',flip=-1)}
 <rect y="560" width="1024" height="464" fill="url(#dark)"/>
 <g transform="skewX(-9) translate(125 0)">
 {text('STREETS OF',500,800,150,'url(#fire)','A',0,30,length=850)}
 {text('RAGE',372,964,178,'url(#fire)','A',0,32,length=520)}
 {text('VR',808,964,178,'url(#ice)','A',0,32,length=270)}</g>'''
def mid():      # 48 and 64: the three, and VR
    return f'''{BACK}
 <g transform="translate(222 350) scale(1.04) rotate(-4)">{adam()}</g>
 <g transform="translate(802 362) scale(1.04) rotate(4)">{blaze()}</g>
 <g transform="translate(512 330) scale(1.32)">{axel()}</g>
 <rect y="500" width="1024" height="524" fill="url(#dark)"/>
 <g transform="skewX(-9) translate(140 0)">{text('VR',512,950,430,'url(#ice)','A',0,56,length=700)}</g>'''
def small():    # 16 to 40: Axel only, and VR
    return f'''<rect width="1024" height="1024" fill="url(#sky)"/>
 <g transform="translate(512 420) scale(2.05)">{axel()}</g>
 <rect y="560" width="1024" height="464" fill="url(#dark)"/>
 <g transform="skewX(-9) translate(140 0)">{text('VR',512,966,460,'url(#fire)','A',0,70,length=760)}</g>'''
for n,f in (('big',big),('mid',mid),('small',small)):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" width="1024" height="1024">{DEFS}<g clip-path="url(#r)">{f()}</g><rect x="16" y="16" width="992" height="992" rx="150" fill="none" stroke="{INK}" stroke-width="32"/><rect x="30" y="30" width="964" height="964" rx="138" fill="none" stroke="#ffc21c" stroke-width="10"/></svg>'
    open(f'{TMP}/{n}.html','w').write(f'<body style="margin:0;background:transparent">{svg}')
    subprocess.run(['google-chrome','--headless','--no-sandbox','--disable-gpu','--default-background-color=00000000','--virtual-time-budget=2000','--window-size=1024,1024',f'--screenshot={TMP}/{n}.png',f'file://{TMP}/{n}.html'],capture_output=True,timeout=50)
from PIL import Image
im={n:Image.open(f'{TMP}/{n}.png').convert('RGBA') for n in('big','mid','small')}
sh=Image.new('RGBA',(1024+20+300,1024),(60,90,120,255)); sh.paste(im['big'],(0,0),im['big']); y=0
for s in (256,128,96,64,48,40,32,24,16):
    q=im['big' if s>=96 else 'mid' if s>=48 else 'small'].resize((s,s),Image.LANCZOS); sh.paste(q,(1044,y),q); y+=s+12
sh.save(f'{TMP}/sheet.png')

import os; o=HERE+'/icon'; os.makedirs(o,exist_ok=True)
pic=lambda n: im['big' if n>=96 else 'mid' if n>=48 else 'small'].resize((n,n),Image.LANCZOS)
for n in (32,48,128,256): pic(n).save(f'{o}/{n}.png')
im['big'].save(HERE+'/icon-1024.png')
sizes=[256,128,96,64,48,40,32,24,20,16]; pic(256).save(HERE+'/icon.ico',sizes=[(n,n) for n in sizes],append_images=[pic(n) for n in sizes[1:]])
i=Image.open(HERE+'/icon.ico'); print(sorted(i.info['sizes']))
