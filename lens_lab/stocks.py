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
('Sepia study','Digital study','colorfx',1.071,0,.158,.004,.134,.0031,.011,0,'pan')],
# IDs are assigned in insertion order. Keep legacy groups in place when expanding.
'Eastman archive':[
('Eastman Tri-X · 5233','320 D / 250 T','kh',1.208,0,0,0,.124,.0027,.047,.015,'pan'),
('Kodak Plus-X Reversal · 7276','50 D / 40 T','kh',1.285,0,0,0,.156,.0005,.017,.009,'pan'),
('Eastman XT-Pan · 5220','25 D / 20 T','kh',1.169,0,0,0,.095,.0004,.008,.002,'pan'),
('Eastman 4-X · 5224','500 D / 400 T','kh',1.128,0,0,0,.098,.0044,.063,.017,'pan'),
('Eastman Color · 5251','50 tungsten','kh',1.041,.825,.039,.012,.143,.0048,.024,.023,'color'),
('Eastman Color · 5254','100 tungsten','kh',1.114,.956,.056,.018,.119,.0028,.032,.026,'color'),
('Eastman Color II · 5247','100 T / 64 D','kh',1.142,1.048,.031,.006,.113,.0016,.021,.016,'color'),
('Eastman Primetime · 5600','640 tungsten','kh',.916,.894,-.039,-.014,.101,.0062,.045,.024,'color')],
'EXR archive':[
('Eastman EXR 50D · 5245','50 daylight','kh',1.112,1.101,.019,.007,.096,.0008,.007,.006,'color'),
('Eastman EXR 100T · 5248','100 tungsten','kh',1.082,1.039,-.008,.004,.087,.0012,.012,.011,'color'),
('Eastman EXR 200T · 5293','200 tungsten','kh',1.061,1.018,-.016,.007,.104,.0017,.015,.012,'color'),
('Eastman EXR Ultra Latitude · 5287','200 tungsten','kh',.925,.896,-.011,.001,.139,.0045,.022,.009,'color'),
('Eastman EXR 500T · 5296','500 tungsten','kh',1.094,1.044,-.038,.017,.115,.0027,.037,.019,'color'),
('Eastman EXR 500T · 5298','500 tungsten','kh',1.053,.995,-.027,.009,.094,.0021,.031,.021,'color')],
'VISION archive':[
('Kodak VISION 200T · 5274','200 tungsten','kh',1.046,1.074,-.015,.006,.099,.001,.018,.01,'color'),
('Kodak VISION 250D · 5246','250 daylight','kh',1.084,1.086,.013,-.003,.091,.0017,.021,.013,'color'),
('Kodak VISION 320T · 5277','320 tungsten','kh',.943,.909,-.017,.012,.094,.0038,.027,.018,'color'),
('Kodak VISION 500T · 5279','500 tungsten','kh',1.077,1.091,-.042,.009,.086,.0018,.036,.024,'color'),
('Kodak VISION 800T · 5289','800 tungsten','kh',1.021,.933,-.057,.016,.111,.0049,.054,.031,'color')],
'VISION2 archive':[
('Kodak VISION2 50D · 5201','50 daylight','kh',1.045,1.06,.012,.003,.079,.0007,.009,.007,'color'),
('Kodak VISION2 100T · 5212','100 tungsten','kh',1.039,1.003,-.01,.004,.082,.0009,.012,.009,'color'),
('Kodak VISION2 200T · 5217','200 tungsten','kh',1.023,1.011,-.022,.008,.087,.0014,.018,.012,'color'),
('Kodak VISION2 500T · 5218','500 tungsten','kh',1.012,1.025,-.031,.01,.095,.0021,.028,.019,'color'),
('VISION2 Expression · 5229','500 tungsten','kh',.901,.794,.003,.012,.119,.0053,.025,.016,'color')],
'Kodak reversal archive':[
('Ektachrome Commercial · 7252','25 tungsten','kh',.933,.893,-.025,.005,.125,.0047,.012,.012,'color'),
('Ektachrome EF · 7241','160 daylight','kh',1.288,1.224,.036,-.005,.189,.0009,.037,.024,'color'),
('Ektachrome EF · 7242','125 tungsten','kh',1.259,1.179,-.05,.023,.171,.0007,.034,.022,'color'),
('Ektachrome Video News · 7239','160 daylight','kh',1.188,1.083,.018,-.021,.153,.0024,.041,.017,'color'),
('Kodachrome 40 · 7270','40 Type A','kh',1.312,1.208,.067,.009,.184,.0004,.026,.014,'color'),
('Ektachrome 100D · 5285','100 daylight','kh',1.177,1.192,.011,.002,.159,.0006,.015,.01,'color')],
'Fujichrome archive':[
('Fujichrome Astia 100F','100 daylight','fslide',1.026,.921,.009,.008,.131,.0014,.008,.006,'color'),
('Fujichrome Provia 400F','400 daylight','fslide',1.153,1.15,-.009,.012,.158,.0011,.028,.012,'color'),
('Fujichrome 64T Type II','64 tungsten','fslide',1.103,1.007,-.049,.006,.122,.001,.011,.008,'color'),
('Fujichrome Sensia 100','100 daylight','fslide',1.132,1.113,.012,-.002,.147,.0012,.016,.009,'color'),
('Fujichrome Sensia 200','200 daylight','fslide',1.128,1.141,.019,.007,.152,.0017,.023,.011,'color'),
('Fujichrome Sensia 400','400 daylight','fslide',1.09,1.096,.008,-.009,.16,.0022,.035,.014,'color')],
'Fujicolor negatives':[
('Fujicolor PRO 160S','160 daylight','fneg',.944,.91,-.004,.009,.085,.0027,.012,.01,'color'),
('Fujicolor PRO 160C','160 daylight','fneg',1.091,1.127,-.012,.013,.094,.0013,.014,.011,'color'),
('Fujicolor PRO 800Z','800 daylight','fneg',1.064,1.092,-.008,.006,.107,.0034,.034,.018,'color'),
('Fujicolor NPL 160','160 tungsten','fneg',.96,.936,-.046,.007,.089,.0021,.015,.008,'color'),
('Fujicolor Superia 100','100 daylight','fneg',1.07,1.126,.007,-.016,.119,.0013,.016,.011,'color'),
('Fujicolor C200','200 color','fc200',1.032,1.085,.017,-.022,.137,.0026,.024,.014,'color'),
('Fujicolor Superia X-TRA 400','400 color','fx400',1.102,1.171,-.009,-.019,.13,.0017,.032,.015,'color')],
'Rollei':[
('Rollei RPX 25','25 mono','rr25',1.17,0,0,0,.113,.0008,.008,.004,'pan'),
('Rollei RPX 100','100 mono','rr100',1.046,0,0,0,.117,.0016,.017,.007,'pan'),
('Rollei RPX 400','400 mono','rr400',1.083,0,0,0,.116,.0027,.037,.012,'pan'),
('Rollei Retro 80S','80 mono','rr80s',1.201,0,0,0,.145,.0006,.014,.005,'red'),
('Rollei Retro 400S','400 mono','rr400s',1.161,0,0,0,.132,.0016,.029,.012,'red'),
('Rollei Superpan 200','200 extended red','rs200',1.081,0,0,0,.097,.0011,.02,.003,'red'),
('Rollei Infrared','200–400 extended red','rinf',1.313,0,0,0,.166,.0012,.025,.023,'red'),
('Rollei Ortho 25 Plus','25 ortho','ro25',1.451,0,0,0,.19,0,.006,.002,'ortho'),
('Rollei Blackbird','64 mono','rblack',1.38,0,0,0,.181,.0003,.009,.007,'pan'),
('Rollei Crossbird','200 C-41','rcross',1.263,1.284,-.061,-.083,.175,.0013,.032,.018,'color'),
('Rollei Redbird','400 redscale','rred',1.214,1.158,.119,-.013,.176,.0033,.045,.058,'redscale')],
'Film Washi':[
('Washi F · X-ray','100 ortho','w135',1.286,0,0,0,.157,.0034,.038,.116,'ortho'),
('Washi Z · Aerial','400 extended red','w135',1.191,0,0,0,.134,.0024,.034,.014,'red'),
('Washi X · Maskless','100 color','w135',1.142,1.268,.087,.014,.131,.0035,.028,.036,'color'),
('Washi S · Sound','50 mono','w135',1.33,0,0,0,.098,.0004,.009,.001,'pan'),
('Washi A · Leader','12 ortho','w135',1.662,0,0,0,.222,.0001,.007,.003,'ortho'),
('Washi D · Aerial','500 mono','w135',1.261,0,0,0,.128,.0008,.031,.012,'pan')],
'European monochrome':[
('Ferrania P30','80 mono','fp30',1.267,0,0,0,.116,.0002,.013,.009,'pan'),
('Fomapan R 100','100 reversal','fr100',1.281,0,0,0,.169,.0008,.015,.007,'pan'),
('Foma Ortho 400','400 ortho','fo400',1.162,0,0,0,.14,.0021,.035,.013,'ortho'),
('ADOX CMS 20 II','20 in Adotech','acms',1.242,0,0,0,.135,.0002,.003,.002,'pan'),
('ADOX HR-50','50 extended red','ahr',1.154,0,0,0,.112,.0009,.011,.004,'red'),
('ADOX Silvermax','B&W negative','asm',.912,0,0,0,.089,.0011,.012,.002,'pan')]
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
