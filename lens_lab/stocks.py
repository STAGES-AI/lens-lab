# Authored and designed by Dustin Hollywood, NAKID™ PICTURES, LLC and STAGES AI, LLC · © 2027
# SPDX-License-Identifier: GPL-3.0-or-later
"""Independent RGB interpretations. Names and ratings are reference facts, never measured transfer curves."""
import json
from pathlib import Path
SOURCES=json.loads(Path(__file__).with_name('sources.json').read_text(encoding='utf8'))
# Each row holds a name, rating or process, source key, then our contrast, saturation,
# warmth, tint, shoulder, black lift, grain, spread of highlight glow and channel response.
ROWS={
'Motion picture':[
('Kodak VISION3 50D · 5203','50 daylight','v50',1.03,1.03,.005,.001,.075,.001,.008,.008,'color'),
('Kodak VISION3 200T · 5213','200 tungsten','v200',1.01,1.00,-.012,.006,.085,.001,.015,.010,'color'),
('Kodak VISION3 250D · 5207','250 daylight','motion',1.00,.98,.009,.003,.077,.0016,.018,.012,'color'),
('Kodak VISION3 500T · 5219','500 tungsten','v500',.975,.96,-.023,.008,.093,.002,.025,.016,'color'),
('Eastman Double-X · 5222','250 D / 200 T','xx',1.11,0,0,0,.105,.0015,.032,.008,'pan'),
('Kodak Ektachrome · 5294','100 daylight','motion',1.145,1.18,-.009,.012,.165,.0005,.011,.009,'color'),
('Kodak Tri-X · 7266','200 D / 160 T','rx',1.205,0,0,0,.155,.0007,.034,.009,'pan'),
('Fomapan Cine 100','100 mono','foma',1.08,0,0,0,.09,.0012,.019,.009,'pan'),
('Fomapan Cine 400','400 mono','foma',1.035,0,0,0,.115,.0023,.041,.011,'pan')],
'Print':[
('Kodak VISION · 2383','Print positive','print',1.135,1.045,0,0,.155,0,0,0,'color'),
('Kodak VISION Premier · 2393','Print positive','premier',1.205,1.125,.003,.003,.158,0,0,0,'color')],
'CineStill':[
('CineStill 50D','50 daylight','cine',1.035,1.06,.013,-.004,.075,.001,.009,.044,'color'),
('CineStill 400D','400 daylight','cine',1.02,1.055,.034,.008,.097,.0018,.023,.09,'color'),
('CineStill 800T','800 tungsten','cine',1.01,.99,-.055,.016,.109,.002,.034,.148,'color'),
('CineStill BwXX','250 D / 200 T','cine',1.13,0,0,0,.117,.0015,.031,.01,'pan')],
'Kodak color':[
('Portra 160','160 daylight','portra',.972,.936,.021,.009,.083,.0021,.009,.006,'color'),
('Portra 400','400 daylight','portra',.995,.964,.025,.012,.093,.0024,.016,.009,'color'),
('Portra 800','800 daylight','portra',1.012,.98,.029,.015,.104,.0027,.028,.012,'color'),
('Ektar 100','100 daylight','portra',1.112,1.23,.014,.011,.104,.0006,.006,.004,'color'),
('Ektachrome E100','100 daylight','portra',1.158,1.135,-.016,.007,.167,.0004,.01,.006,'color'),
('Gold 200','200 daylight','consumer',1.056,1.115,.055,-.002,.114,.0021,.02,.011,'color'),
('UltraMax 400','400 daylight','consumer',1.086,1.155,.017,.013,.128,.0019,.03,.013,'color'),
('Kodacolor 100','100 daylight','consumer',1.049,1.075,.019,.006,.108,.0014,.012,.008,'color'),
('Kodacolor 200','200 daylight','consumer',1.042,1.08,.033,.005,.116,.0019,.019,.01,'color'),
('Ektacolor Pro 160','160 daylight','ektacolor',.987,.945,.017,.008,.089,.0017,.009,.005,'color'),
('Ektacolor Pro 400','400 daylight','ektacolor',1.003,.966,.021,.011,.094,.002,.017,.007,'color'),
('Ektacolor Pro 800','800 daylight','ektacolor',1.018,.985,.026,.013,.099,.0026,.027,.011,'color')],
'Kodak mono':[
('Tri-X 400','400 mono','tx',1.15,0,0,0,.127,.0009,.037,.008,'pan'),
('Tri-X 320','320 mono','bw',1.08,0,0,0,.113,.001,.028,.007,'pan'),
('T-Max 100','100 mono','bw',1.084,0,0,0,.094,.0005,.008,.003,'pan'),
('T-Max 400','400 mono','bw',1.099,0,0,0,.105,.0008,.019,.005,'pan'),
('T-Max P3200','EI 3200 mono','bw',1.06,0,0,0,.131,.0039,.058,.011,'pan')],
'Fujifilm':[
('Fujichrome Provia 100F','100 daylight','provia',1.112,1.101,-.013,.002,.144,.0009,.01,.005,'color'),
('Fujichrome Velvia 50','50 daylight','velvia',1.192,1.32,.002,.013,.153,.0003,.009,.004,'color'),
('Fujichrome Velvia 100','100 daylight','velvia100',1.163,1.287,-.008,.018,.156,.0004,.008,.005,'color'),
('Fujicolor Pro 400H','400 daylight','pro400',.975,.936,-.015,-.014,.098,.0023,.02,.009,'color'),
('Neopan Acros II','100 mono','acros',1.063,0,0,0,.094,.0006,.009,.003,'pan')],
'Ilford':[
('Pan F Plus','50 mono','ilford',1.154,0,0,0,.133,.0005,.009,.003,'pan'),
('FP4 Plus','125 mono','ilford',1.081,0,0,0,.117,.001,.018,.005,'pan'),
('HP5 Plus','400 mono','ilford',1.018,0,0,0,.105,.002,.031,.009,'pan'),
('Delta 100','100 mono','ilford',1.096,0,0,0,.099,.0007,.009,.004,'pan'),
('Delta 400','400 mono','ilford',1.071,0,0,0,.11,.0012,.019,.006,'pan'),
('Delta 3200','EI 3200 mono','ilford',1.006,0,0,0,.132,.0036,.062,.012,'pan'),
('XP2 Super','400 mono C-41','ilford',.989,0,0,0,.107,.0021,.014,.005,'pan'),
('Ortho Plus','80 D / 40 T','ortho',1.128,0,0,0,.14,.001,.013,.004,'ortho'),
('SFX 200','200 extended red','ilford',1.114,0,0,0,.125,.0011,.023,.01,'red')],
'Harman & Kentmere':[
('Harman Phoenix 200','200 color','phoenix',1.196,1.178,.06,.029,.155,.0025,.042,.135,'color'),
('Harman Phoenix II','200 color','phoenix2',1.108,1.093,.043,.023,.13,.0021,.029,.074,'color'),
('Harman Red 125','125 redscale','red',1.136,1.015,.09,.02,.149,.0027,.038,.085,'redscale'),
('Kentmere Pan 100','100 mono','kent100',1.068,0,0,0,.114,.0013,.021,.006,'pan'),
('Kentmere Pan 200','200 mono','kent200',1.132,0,0,0,.106,.0008,.024,.007,'pan'),
('Kentmere Pan 400','400 mono','kent400',1.025,0,0,0,.106,.0024,.036,.008,'pan')],
'Foma & ORWO':[
('Fomapan 100 Classic','100 mono','foma',1.135,0,0,0,.129,.0012,.022,.008,'pan'),
('Fomapan 200 Creative','200 mono','foma',1.074,0,0,0,.121,.0016,.023,.009,'pan'),
('Fomapan 400 Action','400 mono','foma',1.092,0,0,0,.13,.0021,.043,.012,'pan'),
('Retropan 320 Soft','320 mono','foma',.923,0,0,0,.146,.0041,.039,.021,'pan'),
('Wolfen NC400','400 color','nc400',1.024,.902,-.014,.004,.127,.0033,.029,.014,'color'),
('Wolfen NC500','400 color','nc500',1.078,.802,-.03,-.019,.135,.0041,.044,.013,'color'),
('Wolfen UN54','100 mono','un54',1.083,0,0,0,.101,.0014,.021,.006,'pan'),
('Wolfen NP100','100 mono','np100',1.096,0,0,0,.11,.001,.016,.008,'pan')],
'Lomography':[
('Color Negative 100','100 color','lomo',1.07,1.14,.027,.006,.113,.0014,.015,.009,'color'),
('Color Negative 400','400 color','lomo',1.086,1.121,.032,.014,.127,.0023,.029,.012,'color'),
('Color Negative 800','800 color','lomo',1.063,1.073,.04,.011,.135,.0031,.044,.018,'color'),
("LomoChrome Color ’92",'400 color','chrome',.972,.918,-.031,.01,.136,.006,.041,.021,'color'),
("’92 Sun-kissed",'400 color','chrome',.987,.973,.069,.011,.142,.005,.038,.025,'color'),
('Metropolis','EI 100–400','chrome',1.186,.65,.009,-.027,.146,.0032,.033,.017,'color'),
('LomoChrome Purple','EI 100–400','purple',1.128,1.077,.013,.038,.14,.002,.036,.019,'purple'),
('LomoChrome Turquoise','EI 100–400','turquoise',1.117,1.058,-.035,-.016,.144,.0022,.037,.019,'cyan'),
('Redscale XR','EI 50–200','xr',1.097,1.031,.085,.011,.147,.0025,.029,.048,'redscale'),
('Fantôme Kino','8 mono','kino8',1.405,0,0,0,.19,0,.015,.003,'pan'),
('Babylon Kino','13 mono','kino',1.012,0,0,0,.13,.0013,.011,.004,'pan'),
('Potsdam Kino','100 mono','kino100',1.076,0,0,0,.123,.0016,.024,.007,'pan'),
('Berlin Kino','400 mono','kino',1.116,0,0,0,.134,.0023,.038,.011,'pan')],
'Process studies':[
('Eterna study','Digital study','colorfx',.958,.786,-.008,-.007,.132,.004,.003,0,'color'),
('Eterna bypass study','Digital study','colorfx',1.238,.53,-.022,-.01,.119,.0008,.008,0,'color'),
('Classic Chrome study','Digital study','colorfx',1.107,.747,-.015,-.009,.114,.0023,.006,0,'color'),
('Classic negative study','Digital study','colorfx',1.158,.894,.012,-.019,.139,.0021,.009,0,'color'),
('Nostalgic negative study','Digital study','colorfx',.981,.99,.059,.012,.119,.0049,.006,0,'color'),
('Pro Neg Hi study','Digital study','colorfx',1.063,.964,.014,.005,.114,.0014,.003,0,'color'),
('Pro Neg Std study','Digital study','colorfx',.954,.917,.019,.004,.108,.0022,.003,0,'color'),
('Sepia study','Digital study','colorfx',1.071,0,.158,.004,.134,.0031,.011,0,'pan')]
}
# Scene-linear Rec.709. Cross-channel responses are visual studies and cannot recover spectral data.
MATRICES={
'color':((1,0,0),(0,1,0),(0,0,1)),
'pan':((.25,.64,.11),)*3,
'ortho':((.025,.685,.29),)*3,
'red':((.54,.41,.05),)*3,
'redscale':((.80,.43,.12),(.16,.26,.10),(.045,.065,.075)),
'purple':((.37,.54,.09),(.53,.08,.39),(.085,.81,.105)),
'cyan':((.055,.41,.535),(.49,.42,.09),(.815,.16,.025))}
FIELDS=('Contrast','Saturation','Warmth','Tint','Shoulder','Lift','Grain','Halation')
STOCKS={str(i):row for i,row in enumerate(row for family in ROWS.values() for row in family)}
CATEGORIES=[(k,k,k) for k in ROWS]
ITEMS={k:[(i,v[0],v[1]+' • RGB approximation',int(i)) for i,v in STOCKS.items() if v in group] for k,group in ROWS.items()}

def response(rgb,settings,kind):
    value=[sum(a*b for a,b in zip(rgb,r)) for r in MATRICES[kind]]
    y=sum(v*w for v,w in zip(value,(.2126,.7152,.0722)))
    warm,tint=settings['Warmth'],settings['Tint']
    sat,contrast,k=settings['Saturation'],settings['Contrast'],settings['Shoulder']
    out=[]
    for old,v,factor in zip(rgb,value,(1+warm,1-tint,1-warm)):
        p=.18*pow(max(0,(y+(v-y)*sat)*factor*2**settings['Exposure']/.18),contrast)
        q=p*(1+.18*k)/(1+p*k)+settings['Lift']
        out.append(old+settings['Mix']*(q-old))
    return out
