#!/usr/bin/env python3
"""Generate editable OCC journey SVGs, theme variants and an accessible gallery.
Only Python standard library is required. All scenes are fictional vector art.
"""
from pathlib import Path
from html import escape
import json, textwrap
ART = Path(__file__).resolve().parent
ROOT = ART.parents[1]
DATA = json.loads((ART/'journeys.json').read_text())
W,H=1200,800
LIGHT=dict(bg='#f7f8f4',card='#ffffff',ink='#142f39',muted='#435e68',line='#b5c9c6',accent='#006c63',warn='#f7e9de',good='#e0f0e9',loss='#fff0ce',scene='#f2e5d9',sky='#dce9ed',building='#b4cbd1',window='#f7f8f4',floor='#d4c3b2',desk='#b78c69',paper='#ffffff',screen='#21434d',support='#112f3b',supporttext='#ffffff',supportaccent='#d6ed9a',iconbg='#f7f8f4')
DARK=dict(bg='#0f171a',card='#182327',ink='#edf5f2',muted='#b6c7c2',line='#526e72',accent='#8fe0d3',warn='#3d2b27',good='#203e36',loss='#382f1c',scene='#453630',sky='#243e48',building='#415d68',window='#afc4c9',floor='#574e45',desk='#8d735c',paper='#e6eae7',screen='#142f39',support='#203e36',supporttext='#edf5f2',supportaccent='#d6ed9a',iconbg='#253338')

def rect(x,y,w,h,cl=None,fill=None,stroke=None,sw=1.5,rx=0):
    a=f'class="{cl}" ' if cl else ''
    a+=f'fill="{fill}" ' if fill else ''
    a+=f'stroke="{stroke}" stroke-width="{sw}" ' if stroke else ''
    return f'<rect {a}x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}"/>'
def path(d,fill='none',stroke=None,sw=2,cl=None,extra=''):
    return f'<path {f"class={chr(34)}{cl}{chr(34)} " if cl else ""}d="{d}" fill="{fill}" {f"stroke={chr(34)}{stroke}{chr(34)} stroke-width={chr(34)}{sw}{chr(34)} " if stroke else ""}stroke-linecap="round" stroke-linejoin="round" {extra}/>'
def circle(x,y,r,fill,stroke=None,sw=2,cl=None):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {f"stroke={chr(34)}{stroke}{chr(34)} stroke-width={chr(34)}{sw}{chr(34)} " if stroke else ""}{f"class={chr(34)}{cl}{chr(34)}" if cl else ""}/>'
def line(x1,y1,x2,y2,stroke='#263e42',sw=2,cl=None,extra=''):
    return path(f'M{x1} {y1} L{x2} {y2}',stroke=stroke,sw=sw,cl=cl,extra=extra)
def txt(x,y,s,size=18,weight=500,cl='ink',anchor='start',fill=None):
    return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}" {f"fill={chr(34)}{fill}{chr(34)}" if fill else f"class={chr(34)}{cl}{chr(34)}"}>{escape(s)}</text>'
def wrapped(x,y,s,width=47,size=17,weight=450,cl='ink',step=24,anchor='start'):
    return ''.join(txt(x,y+i*step,t,size,weight,cl,anchor) for i,t in enumerate(textwrap.wrap(s,width=width,break_long_words=False,break_on_hyphens=False)))
def group(s,x=0,y=0,scale=1,more=''):
    return f'<g transform="translate({x} {y}) scale({scale})" {more}>{s}</g>'
# Diverse fictional adults; skin tones and hair are independent of clinical roles.
# Glasses, hearing aids, cane and wheelchair are visible access details, not the cause of frustration.
P={
'maya':('#8b5038','#302e2b','wrap','#bd775c','', 'baby'),
'nina':('#f1c29c','#44362f','bun','#397d76','glasses',''),
'liam':('#efbb98','#a35d35','short','#507a9a','glasses','wheelchair'),
'amal':('#bf875c','#282b30','hijab','#456c86','', ''),
'zara':('#b87554','#2e2c32','curl','#b9814c','', ''),
'daniel':('#edc1a0','#49392d','wave','#36786f','glasses',''),
'omar':('#81513b','#272729','short','#aa8755','beard',''),
'celia':('#d69879','#403128','bob','#347e76','', ''),
'ines':('#edc1a2','#795342','wave','#687f9e','glasses',''),
'sam':('#84563d','#262b2c','curl','#39786f','', ''),
'alex':('#dca480','#51362f','crop','#846f9d','glasses',''),
'priya':('#9f6545','#28282a','braid','#39786f','', ''),
'grace':('#f0c8aa','#c5c7c4','older','#3d7a70','glasses','cane'),
'noah':('#f0c19d','#614238','short','#5f7e9a','hearing',''),
'ravi':('#b27a50','#3d3936','older','#b38a46','glasses','wheelchair'),
'emma':('#f0c1a2','#a96d37','bob','#467d76','', ''),
'morgan':('#edc5a1','#57443c','crop','#596e95','darkglasses','whitecane'),
'leila':('#ae744d','#282a2c','hijab','#855e92','', ''),
'mei':('#efbc94','#343235','bob','#427e77','hearing',''),
'child':('#edc09b','#71513e','curl','#d8a64b','', '')}
O='#273b40'
def figure(key,mood='neutral',staff=False,hand='open'):
    skin,hair,style,shirt,detail,aid=P[key]
    s=''; seated=aid=='wheelchair'
    # subtle ground shadow / support device
    s+=f'<ellipse cx="70" cy="223" rx="58" ry="6" class="shadow"/>'
    if seated:
        s+=path('M26 98 V178 H106 L121 216 H95 M27 176 L14 212 M107 179 V108 M101 108 H119',stroke='#334a52',sw=6)
        s+=circle(44,183,39,'#3d5056',O,2)+circle(44,183,32,'#c0cbd0','#56666a',2)
        for k in range(8):
            import math
            a=k*math.pi/4;s+=line(44,183,44+28*math.cos(a),183+28*math.sin(a),'#70868b',1.5)
        s+=circle(44,183,5,'#334a52')
        s+=circle(113,216,10,'#3b4e54',O,2)+circle(113,216,4,'#b7c6c8')
        s+=path('M54 142 L99 147 Q108 149 110 165 L117 204 H99 L88 174 H52 Z','#566c7f',O,2)
        s+=rect(98,201,24,13,fill='#34464e',stroke=O,rx=5)
    else:
        s+=path('M42 146 L97 146 L98 181 L91 216 H70 L68 179 L60 216 H39 L40 177 Z','#526878',O,2)
        s+=path('M39 214 H60 L65 224 H33 Q30 221 39 214 Z','#31434b',O,2)+path('M70 214 H91 L99 224 H69 Z','#31434b',O,2)
    if style in ('bob','braid','hijab'):
        s+=path('M41 54 Q30 23 52 13 Q76 0 100 25 Q110 42 104 82 L99 104 H41 Q33 84 41 54 Z',hair,O,2)
    if style=='bun':s+=circle(97,20,16,hair,O)
    if style=='older':s+=circle(47,21,12,hair,O)
    # torso and arms
    s+=path('M59 78 H82 L89 91 Q111 98 111 122 L100 157 Q70 168 37 153 L30 117 Q34 98 53 91 Z', '#e6eee9' if staff else shirt,O,2.2)
    s+=path('M60 76 L59 87 Q70 98 82 87 L81 75',skin,O,1.5)
    if staff:
        s+=path('M53 91 L67 109 L53 126 L45 97 M87 91 L73 109 L87 126 L96 98',stroke='#8bada7',sw=2)
        s+=rect(83,125,18,23,fill='#dceee7',stroke='#356e66',rx=3)
        s+=line(87,132,97,132,'#356e66',1.6)
        s+=path('M50 93 Q46 121 60 125 Q77 130 78 104 M49 93 L49 88 M78 104 L78 96',stroke='#46676b',sw=2.2)
        s+=circle(60,126,5,'#8ba4a5',O,1.2)
    # forearms vary between waiting and engagement
    s+=path('M32 105 Q18 120 22 147 L44 158 L54 144 L38 137 L46 116', '#e6eee9' if staff else shirt,O,2)
    s+=path('M43 146 Q50 142 57 146 L73 151 Q77 158 70 161 L51 158 Z',skin,O,1.5)
    if hand=='phone':
        s+=path('M105 107 Q117 116 119 135 L105 150 L91 138 L103 128 L97 117', '#e6eee9' if staff else shirt,O,2)
        s+=path('M101 132 Q97 126 92 130 L78 113 Q71 108 73 101 L81 97 L99 122 Q108 122 105 132Z',skin,O,1.4)
        s+=rect(73,91,18,31,fill='#203c49',stroke=O,rx=4)
        s+=rect(76,94,12,22,fill='#e0ede9',rx=2)
    elif mood=='worried' and not staff and aid not in ('cane','whitecane'):
        s+=path('M105 104 Q119 111 119 129 L106 140 L96 130 L105 121 L96 112',shirt,O,2)
        s+=path('M107 126 L116 105 L104 75 Q100 69 94 74 L91 82 L101 110 L96 128 Z',skin,O,1.5)
    else:
        s+=path('M105 104 Q121 111 119 132 L103 149 L91 136 L105 127 L96 113', '#e6eee9' if staff else shirt,O,2)
        s+=path('M100 136 L116 143 L133 135 Q140 137 137 143 L121 153 Q115 155 104 150 L94 145 Z',skin,O,1.5)
    # neck/head: slightly asymmetrical silhouette, ears and detailed hair
    s+=circle(40,54,8,skin,O,1.6)+circle(100,54,8,skin,O,1.6)
    s+=path('M42 34 Q42 17 70 15 Q98 16 99 38 L99 61 Q97 82 72 85 Q48 82 43 63 Z',skin,O,2)
    if style=='wrap':
        s+=path('M38 43 Q30 20 51 11 Q76 -1 99 19 L105 38 Q86 34 63 24 Q54 37 38 43 Z','#b57a45',O,2)
        s+=path('M41 30 Q65 12 91 24 M56 13 L68 31 M82 12 L91 26',stroke='#f3d398',sw=3)
    elif style=='hijab':
        s+=path('M38 60 Q25 32 43 14 Q72 -4 99 18 Q114 34 104 69 L112 91 L93 115 L82 88 Q101 67 98 44 Q93 23 71 23 Q48 25 43 47 L42 71 L56 91 L49 113 L30 94 Z', '#77719b' if key=='leila' else '#546d80',O,2)
    elif style=='curl':
        for cx,cy,r in [(44,30,13),(45,17,13),(62,12,15),(80,12,14),(95,20,13),(100,36,10)]:s+=circle(cx,cy,r,hair,O,1.3)
    elif style=='older':
        s+=path('M40 38 Q32 22 49 13 Q74 0 94 17 Q103 26 99 43 L91 31 Q76 19 65 29 Q56 38 40 38 Z',hair,O,2)
        s+=path('M49 24 Q65 9 83 20 M48 31 Q66 16 86 25',stroke='#f5f3e7',sw=2)
    else:
        s+=path('M39 42 Q29 17 49 9 Q70 -2 90 10 Q105 16 102 43 L94 36 Q91 23 79 22 Q65 30 51 27 L45 41Z',hair,O,2)
        if style=='braid':s+=path('M98 38 Q114 56 101 85 Q94 97 106 111 L115 104 Q104 91 112 79 Q120 57 105 38Z',hair,O,1.5)
    # face and expression
    s+=path('M68 52 L65 63 L72 65',stroke='#704d41',sw=1.5)
    s+=circle(56,52,2.4,O)+circle(83,52,2.4,O)
    if mood=='worried':
        s+=path('M49 47 L62 43 M77 43 L90 47 M62 73 Q70 67 79 73',stroke=O,sw=2)
    elif mood=='relieved':
        s+=path('M49 45 Q55 43 62 45 M77 45 Q83 43 90 45 M61 70 Q70 79 80 70',stroke=O,sw=1.8)
    else:s+=path('M49 45 H62 M77 45 H90 M63 72 H78',stroke=O,sw=1.8)
    if detail in ('glasses','darkglasses'):
        for cx in (44,75):s+=rect(cx,45,22,16,fill='#3b4c55' if detail=='darkglasses' else 'none',stroke=O,sw=2.2,rx=6)
        s+=line(66,50,75,50,O,2)+line(39,47,44,50,O,2)+line(97,50,102,46,O,2)
    if detail=='beard':s+=path('M46 64 Q48 83 71 86 Q91 82 96 64 Q84 70 79 73 Q70 79 62 73 Z',hair,O,1)
    if detail=='hearing':
        s+=path('M101 46 Q111 46 109 55 Q108 61 103 61',stroke='#e9cf88',sw=5)
        s+=path('M104 60 L101 55',stroke=O,sw=1.5)
    if aid in ('cane','whitecane'):
        if aid=='cane':s+=path('M25 152 Q13 146 13 155 L15 223',stroke='#57443a',sw=5)
        else:s+=path('M25 149 L5 217',stroke='#34464e',sw=5)+path('M25 152 L5 215',stroke='#f4f4ed',sw=3)+path('M9 202 L5 215',stroke='#a9473c',sw=3)
    if aid=='baby':
        s+=path('M34 151 Q44 125 64 132 Q81 143 89 158 Q67 179 39 171 Z','#7796a2',O,1.8)
        s+=circle(63,131,13,'#a4694b',O,1.8)+path('M52 126 Q57 111 68 119 L75 127',stroke='#2d3031',sw=4)
        s+=path('M48 151 L73 163 M53 143 L78 155',stroke='#d9e9e1',sw=2)
    return s

# Symbol library. Visuals communicate the task, labels remain live SVG text.
def symbol(name):
    if name in ('clock','waiting'):return circle(20,20,16,'none',cl='icon')+path('M20 10 V21 L28 25',cl='icon')
    if name in ('document','summary','forms','fax','discharge','error','corrected','plan','result','lab','review','handover','referral','acknowledged','meaning','mapped','share','explain','paper','tally','aggregate'):
        base=path('M9 4 H25 L33 12 V36 H9 Z',cl='icon')+path('M25 4 V12 H33 M14 19 H28 M14 25 H25',cl='icon')
        if name in ('corrected','review','handover','referral','acknowledged','plan','mapped','share','explain','summary','aggregate'):return base+path('M20 31 L24 35 L33 26',cl='icon')
        if name in ('error','meaning','discharge','fax','result','lab'):return base+path('M31 21 V29 M31 33 V34',cl='icon')
        return base+path('M14 31 H24',cl='icon')
    if name in ('offline','saved','sync'):
        if name=='offline':return path('M4 13 Q20 0 36 13 M10 20 Q20 11 30 20 M16 27 Q20 23 24 27 M20 33 V34 M5 5 L35 35',cl='icon')
        return path('M7 18 A13 13 0 0 1 30 10 L35 14 M35 4 V14 H25 M33 22 A13 13 0 0 1 10 30 L5 26 M5 36 V26 H15',cl='icon')
    if name=='locked':return rect(10,17,21,17,cl='icon',rx=4)+path('M14 17 V11 Q14 3 21 3 Q28 3 28 11 V17 M21 23 V28',cl='icon')
    if name=='meds':return path('M14 5 H26 V11 H14 Z M12 11 H28 V35 H12 Z M12 19 H28 M16 26 H24 M20 22 V30',cl='icon')
    if name=='link':return path('M17 11 L22 6 Q27 1 34 8 Q39 14 33 20 L28 25 M23 29 L18 34 Q12 39 6 33 Q1 27 7 21 L12 16 M10 30 L30 10',cl='icon')
    if name=='shield':return path('M20 3 L35 9 V20 Q35 31 20 37 Q5 31 5 20 V9 Z M12 20 L18 26 L28 15',cl='icon')
    if name=='person':return circle(20,10,6,'none',cl='icon')+path('M7 35 V28 Q7 18 20 18 Q33 18 33 28 V35',cl='icon')
    if name=='speech':return path('M5 6 H35 V27 H18 L10 35 V27 H5 Z M11 13 H29 M11 20 H25',cl='icon')
    if name=='chart':return path('M5 4 V35 H36 M11 30 V22 H17 V30 M20 30 V14 H26 V30 M29 30 V7 H35 V30',cl='icon')
    return path('M9 5 H31 V35 H9 Z M14 13 H26 M14 20 H26 M14 27 H23',cl='icon')

def paper(x,y,angle=0,accent=False):
    s=rect(0,0,52,68,cl='sheet',rx=3)+path('M37 0 V13 H52',stroke='#8ca4a8',sw=1.2)
    for q in range(4):s+=line(8,19+q*9,42 if q<3 else 31,19+q*9,'#9aa9a8',2)
    if accent:s+=path('M29 44 L35 50 L46 38',stroke='#006c63',sw=3)
    return f'<g transform="translate({x} {y}) rotate({angle} 26 34)">{s}</g>'
def device(x,y,name,mode='tablet'):
    w,h=(98,66) if mode=='tablet' else (40,74)
    s=rect(0,0,w,h,fill='#25454f',stroke='#172d35',sw=2,rx=7)+rect(5,5,w-10,h-12,fill='#f0f4ef',rx=4)
    s+=f'<g class="device-symbol" transform="translate({(w-30)/2} {(h-36)/2}) scale(.75)">{symbol(name)}</g>'
    s+=circle(w/2,h-4,1.8,'#c1d1cd')
    return group(s,x,y)
def bottle(x,y,h=51):
    return group(rect(0,8,26,h-8,fill='#c9843b',stroke=O,rx=5)+rect(-2,0,30,11,fill='#f5f4ec',stroke=O,rx=3)+rect(2,23,22,17,fill='#f5f4ec',rx=2)+line(7,29,19,29,'#8a9894',1.5),x,y)

def backdrop(setting, rural=False):
    # Interior window + city blocks (the same ordinary city in both panels).
    s=rect(0,0,438,260,cl='scene-base',rx=13)+rect(18,17,402,147,cl='sky',rx=7)
    if rural:
        s+=path('M18 126 Q100 44 176 115 Q242 38 320 108 Q380 56 420 115 V164 H18Z',cl='building')
        s+=path('M18 139 Q94 89 173 135 Q255 76 335 132 Q377 101 420 137 V164 H18Z',fill='#799d8c',stroke='#61857a',sw=1.5)
        s+=rect(286,108,66,54,fill='#c3aa8c',stroke='#786d63',rx=2)+path('M276 109 L319 78 L363 109Z','#996c52','#786d63',2)+rect(314,130,14,32,fill='#6d7777')
    else:
        for x,y,w,h in [(24,60,52,104),(84,31,48,133),(139,75,63,89),(209,40,63,124),(282,68,51,96),(344,28,60,136)]:
            s+=rect(x,y,w,h,cl='building',rx=2)
            for a in range(2):
                for b in range(2):s+=rect(x+10+a*20,y+13+b*22,9,11,cl='window',rx=1)
    if setting=='lab':
        s+=rect(30,112,74,49,fill='#e5e9e4',stroke='#7c989a',rx=5)+rect(41,124,52,25,fill='#557b82',rx=3)
        s+=rect(345,115,57,47,fill='#e5e9e4',stroke='#7c989a',rx=4)+rect(353,124,40,19,fill='#557b82',rx=3)
    if setting in ('reception','desk','reporting'):
        s+=rect(20,125,398,39,cl='card-shape',rx=4)
    if setting in ('home','homevisit'):
        s+=rect(28,101,52,63,fill='#9f8267',rx=4)+rect(36,107,36,49,fill='#e3e9df',rx=2)+path('M42 145 L51 127 L64 145Z','#91a89b')
    s+=rect(17,16,404,149,fill='none',stroke='#83a0a4',sw=4,rx=7)+line(219,16,219,165,'#83a0a4',3)
    s+=rect(0,169,438,91,cl='floor')
    if setting in ('clinic','lab','discharge','waiting','reception','desk'):
        s+=rect(19,174,400,24,cl='card-shape',rx=6)+rect(28,198,14,53,cl='linefill',rx=3)+rect(396,198,14,53,cl='linefill',rx=3)
    else:
        s+=rect(18,176,400,63,cl='scene-furniture',rx=16)
    return s

def scene(d,after=False):
    k=d['after' if after else 'before'];person=d['person'];helper=d['helper'];setting=d['setting'];
    # Clip to the rounded scene frame so the illustrations remain self-contained.
    s=backdrop(setting, rural=d['id'] in ('clinic-connectivity','connection-drops'))
    solitary=not after and setting in ('home','waiting')
    px=98 if not solitary else 147
    # two people, or parent + child in waiting journey; full-body visible.
    if d['id']=='waiting-for-referral':
        px=73
        s+=group(figure('child','neutral' if after else 'worried'),140,78,.67)
    if d['id']=='public-health-reporting':
        s+=group(figure(person,'relieved' if after else 'worried',staff=True),62,22,1.0)
        if after:s+=group(figure(helper,'neutral',staff=False),274,24,.98)
        else:s+=group(figure(helper,'neutral',staff=True),275,25,.96)
    else:
        if not solitary:s+=group(figure(helper,'relieved' if after else 'neutral',staff=setting!='home' or after),275,21,.99)
        hand='phone' if k in ('waiting','locked','result','fax') else 'open'
        s+=group(figure(person,'relieved' if after else 'worried',hand=hand),px-55,22,1.0)
    # Foreground work surface. Keep mobility aids visible on left.
    # Props chosen per story; dark-mode safe high contrast on devices and paper.
    if k in ('offline','saved','sync'):
        s+=device(177,148,k)+paper(170,186,8,after)
    elif k=='locked':s+=device(194,148,'locked')+paper(178,181,-8)
    elif k in ('forms','paper'):
        s+=paper(172,146,-9)+paper(219,151,12)+device(220,184,'offline') if k=='paper' else paper(171,146,-9)+paper(219,151,12)
    elif k=='meds':
        s+=paper(38,174,-10)+paper(233,175,9)+paper(285,166,12)+bottle(304,192)+bottle(337,181,57)+device(246,111,'locked','phone')
    elif k=='plan':s+=paper(180,165,-5,True)+bottle(233,194,45)+device(172,112,'plan')
    elif k in ('lab','result'):
        s+=paper(207,151,12)+device(175,112,'result','phone')
        if k=='lab':
            for i,col in enumerate(['#9f5247','#c18547','#689b9b']):s+=rect(210+i*22,211,13,33,fill='#eceee6',stroke=O,rx=5)+rect(211+i*22,231,11,12,fill=col,rx=3)+rect(208+i*22,205,17,8,fill=col,stroke=O,rx=2)
    elif k in ('fax','waiting','discharge','error','meaning','tally'):
        s+=paper(175,153,-12)+paper(224,161,11)
        if k=='tally':s+=paper(163,198,6)+paper(247,197,-8)+device(176,111,'chart')
        elif k=='waiting':s+=device(252,121,'waiting','phone')
        else:s+=device(184,107,k)
    elif k=='aggregate':s+=device(179,116,'chart')+paper(199,189,-5,True)
    elif k in ('summary','share','handover','referral','acknowledged','review','corrected','mapped','explain'):
        s+=device(176,118,k)+paper(208,180,9,True)
    else:s+=paper(195,155,0,after)
    # Explicit state labels independent of colour.
    labels={'offline':'Connection unavailable','saved':'Saved locally','sync':'Pending sync','locked':'Access blocked','summary':'Accessible summary','fax':'Receipt unknown','referral':'Receipt tracked','lab':'Context missing','review':'Review assigned','tally':'Manual counting','aggregate':'Approved aggregate','error':'Error disputed','corrected':'Review recorded','discharge':'Details missing','handover':'Handover reviewed','forms':'Repeated intake','share':'Assisted or optional sharing','meds':'Conflicting lists','plan':'Reconciled list','waiting':'Waiting for confirmation','acknowledged':'Responsible service named','result':'Not yet explained','explain':'Explanation and contact','paper':'Re-entry required','meaning':'Meaning uncertain','mapped':'Reviewed mapping'}
    label=labels[k]
    bw=max(154,len(label)*7.5+20)
    s+=rect(219-bw/2,8,bw,27,cl='state',rx=13)+txt(219,27,label,13,700,'ink','middle')
    return s

def css(p):
    return '\n'.join([
        f'.bg{{fill:{p["bg"]};stroke:{p["line"]}}}.card{{fill:{p["card"]};stroke:{p["line"]}}}.ink{{fill:{p["ink"]}}}.muted{{fill:{p["muted"]}}}.accent{{fill:{p["accent"]}}}',
        f'.warn{{fill:{p["warn"]};stroke:{p["line"]}}}.good{{fill:{p["good"]};stroke:{p["line"]}}}.loss{{fill:{p["loss"]};stroke:{p["line"]}}}.icon-bg{{fill:{p["iconbg"]};stroke:{p["line"]}}}',
        f'.icon{{fill:none;stroke:{p["accent"]};stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round}}.device-symbol .icon{{stroke:#244c52}}.connector{{fill:none;stroke:{p["accent"]};stroke-width:3}}',
        f'.scene-base{{fill:{p["scene"]}}}.sky{{fill:{p["sky"]}}}.building{{fill:{p["building"]}}}.window{{fill:{p["window"]}}}.floor{{fill:{p["floor"]}}}.scene-furniture{{fill:{p["desk"]}}}.card-shape{{fill:{p["desk"]}}}.linefill{{fill:{p["line"]}}}.sheet{{fill:{p["paper"]};stroke:#82949a;stroke-width:1.5}}.shadow{{fill:#29414a;opacity:.13}}.state{{fill:{p["card"]};stroke:{p["line"]};stroke-width:1.2}}',
        f'.support{{fill:{p["support"]};stroke:{p["line"]}}}.supporttext{{fill:{p["supporttext"]}}}.supportaccent{{fill:{p["supportaccent"]}}}.rule{{stroke:{p["line"]}}}'
    ])
FC='''@media (forced-colors: active){.bg,.card,.warn,.good,.loss,.icon-bg,.state,.support{fill:Canvas;stroke:CanvasText}.ink,.muted,.accent,.supporttext,.supportaccent{fill:CanvasText}.icon,.connector,.rule{stroke:CanvasText}.scene-base,.sky,.building,.window,.floor,.scene-furniture,.card-shape,.linefill,.sheet{fill:Canvas;stroke:CanvasText}.device-symbol .icon{stroke:#244c52}}'''
def render(d,i,theme):
    title=d['title']; desc=d['alt']+' '+ 'Today: '+' '.join(d['friction'])+' Proposed: '+' '.join(d['better'])+' Fallback: '+d['fallback']+' Evidence: '+d['evidence']
    st=css(DARK if theme=='dark' else LIGHT)
    if theme=='system':st+='\n@media (prefers-color-scheme: dark){'+css(DARK)+'}'
    ident='occ-journey-'+d['id'];
    out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-labelledby="{ident}-title" aria-describedby="{ident}-desc" lang="en" xml:lang="en">',f'<title id="{ident}-title">{escape(title)}</title><desc id="{ident}-desc">{escape(desc)}</desc>',f'<style>{st}\n{FC}</style>',f'<defs><clipPath id="{ident}-scene"><rect width="438" height="260" rx="13"/></clipPath><marker id="{ident}-arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="8" markerHeight="8" orient="auto"><path class="accent" d="M0 0 L10 5 L0 10 Z"/></marker></defs>', '<g font-family="system-ui,-apple-system,BlinkMacSystemFont,Segoe UI,sans-serif" aria-hidden="true">']
    out.append(rect(1,1,1198,798,cl='bg',rx=24))
    out.append(txt(34,37,f'{i:02d} / PATIENT JOURNEYS',15,800,'accent'))
    out.append(txt(34,83,title,34 if len(title)<48 else 30,760))
    out.append(txt(34,113,'Fictional scenario · A proposed improvement, not a validated deployment.',18,450,'muted'))
    for x,heading,after in [(26,'Today',False),(720,'Better-coordinated care',True)]:
        out.append(rect(x,139,454,510,cl='card',rx=17));out.append(txt(x+16,178,heading,26,740))
        out.append(group(scene(d,after),x+8,198,1,more=f'clip-path="url(#{ident}-scene)"'))
        out.append(rect(x+12,472,430,164,cl='good' if after else 'warn',rx=12))
        out.append(txt(x+27,499,'Proposed experience' if after else 'Where friction occurs',16,750,'ink'))
        lines=d['better'] if after else d['friction']
        yy=528
        for t in lines:
            wrap=textwrap.wrap(t,43,break_long_words=False,break_on_hyphens=False)
            out.append(circle(x+27,yy-6,3,'none',cl='accent'))
            for j,ll in enumerate(wrap):out.append(txt(x+40,yy+j*21,ll,16.5,500))
            yy+=21*len(wrap)+8
    out.append(rect(501,139,198,510,cl='card',rx=17));out.append(txt(600,177,'What is lost',23,750,'ink','middle'))
    for j,l in enumerate(d['losses']):
        y=198+j*143
        out.append(rect(516,y,168,131,cl='loss',rx=12));out.append(group(symbol('clock' if l in ('Time','Staff time') else 'shield' if l in ('Safety','Trust','Accountability','Accuracy','Confidence','Certainty') else 'link' if l in ('Continuity','Follow-up') else 'speech' if l in ('Understanding','Meaning','Context','Agency','Dignity','Peace of mind') else 'document'),580,y+21,1))
        out.append(wrapped(600,y+87,l,15,18,700,'ink',20,'middle'))
    out.append(path('M481 390 H498',cl='connector',extra=f'marker-end="url(#{ident}-arr)"')+path('M700 390 H717',cl='connector',extra=f'marker-end="url(#{ident}-arr)"'))
    out.append(rect(26,670,1148,77,cl='support',rx=15));out.append(txt(48,695,'What supports the proposed experience',15,800,'supportaccent'));out.append(txt(48,725,d['support'],20 if len(d['support'])<90 else 17,600,'supporttext'))
    out.append(line(34,765,1166,765,cl='rule',sw=1.5));out.append(txt(34,786,'OCC / DISCUSSION DRAFT',13,750,'accent'));out.append(txt(1166,786,'Conceptual illustration · See the journey for evidence and fallback.',13,450,'muted','end'))
    out.append('</g></svg>')
    return '\n'.join(out)+'\n',desc

def main():
    manifest=[]
    for i,d in enumerate(DATA,1):
        slug=f'journey-{i:02d}-{d["id"]}';paths={}
        for theme in ('system','light','dark'):
            filename=f'{slug}.svg' if theme=='system' else f'{slug}-{theme}.svg'
            rel=Path('assets/journeys')/filename if theme=='system' else Path('assets/theme')/filename
            (ROOT/rel).parent.mkdir(parents=True,exist_ok=True)
            svg,desc=render(d,i,theme);(ROOT/rel).write_text(svg);paths[theme]=str(rel)
        manifest.append(dict(id=d['id'],title=d['title'],group=d['group'],width=W,height=H,src=paths['system'],theme_default=paths['system'],theme_light=paths['light'],theme_dark=paths['dark'],alt=d['alt'],caption='Illustrative comparison: '+ ' '.join(d['better'])+' This is a proposed experience, not a validated deployment.',description=desc,friction=d['friction'],losses=d['losses'],proposed=d['better'],fallback=d['fallback'],evidence_status=d['evidence'],support=d['support']))
    (ROOT/'data/journey-illustrations.json').write_text(json.dumps({'schema_version':'1.0','status':'conceptual','items':manifest},indent=2,ensure_ascii=False)+'\n')
    gallery=['<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>OCC patient journey illustrations</title><style>:root{color-scheme:light dark}body{font:1rem/1.6 system-ui,sans-serif;margin:auto;max-width:1100px;padding:1.5rem}img{display:block;width:100%;height:auto}figure{margin:1rem 0}article{margin:3rem 0;border-block-start:1px solid;padding-block-start:1.5rem}a:focus-visible,summary:focus-visible{outline:3px solid;outline-offset:3px}details{margin-block:1rem}nav ul{columns:2;padding-left:1.5rem}@media(max-width:620px){nav ul{columns:1}}h1,h2{line-height:1.2}</style><body><a href="#main">Skip to main content</a><main id="main" tabindex="-1"><h1>OCC patient journey illustrations</h1><p>Fourteen fictional, conceptual comparisons. No clinical deployment or patient outcome is claimed. Images follow the system theme; explicit light and dark files are provided.</p><nav aria-label="Journey index"><ul>']
    for m in manifest:gallery.append(f'<li><a href="#{m["id"]}">{escape(m["title"])}</a></li>')
    gallery.append('</ul></nav>')
    for m in manifest:
        gallery.append(f'<article id="{m["id"]}"><h2>{escape(m["title"])}</h2><figure><img src="../../{m["src"]}" alt="{escape(m["alt"],quote=True)}" width="{W}" height="{H}" loading="lazy"><figcaption>{escape(m["caption"])} <a href="{m["theme_light"]}">Light SVG</a> · <a href="{m["theme_dark"]}">Dark SVG</a></figcaption></figure><details><summary>Detailed text description</summary><p>{escape(m["description"])}</p></details><p><strong>Evidence:</strong> {escape(m["evidence_status"])}</p><p><a href="#main">Back to journey index</a></p></article>')
    gallery.append('</main></body></html>');(ART/'gallery.html').write_text('\n'.join(gallery)+'\n')
if __name__=='__main__':main()
