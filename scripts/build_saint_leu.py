#!/usr/bin/env python3
"""Fabrique l'appli de Saint-Leu (saint-leu/index.html) à partir de celle de Saint-Paul (index.html).
Données séparées : clés de stockage « ssl. » au lieu de « ssp. »."""
import os
s = open('index.html', encoding='utf-8').read()
def R(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:60])
    s = s.replace(a, b)
R('<title>Seeing Saint-Paul</title>', '<title>Seeing Saint-Leu</title>')
R('<h1 id="ttl">Seeing à Saint-Paul</h1>', '<h1 id="ttl">Seeing à Saint-Leu</h1>')
R('hidden>Saint-Paul</button>', 'hidden>Saint-Leu</button>')
R('« Saint-Paul » revient', '« Saint-Leu » revient')
R("const DEF={lat:-21.0097,lon:55.2700,alt:311,name:'Saint-Paul'};",
  "const DEF={lat:-21.17472,lon:55.29639,alt:null,name:'Saint-Leu'};")
R("la prévision pour Saint-Paul, car", "la prévision pour Saint-Leu, car")
R("async function load(){\n",
  "async function load(){\n  if(cfg.alt==null){try{const j=await (await fetch(`https://api.open-meteo.com/v1/elevation?latitude=${cfg.lat}&longitude=${cfg.lon}`)).json();cfg.alt=Math.max(0,Math.round(j.elevation[0]));LS.set('ssp.cfg',cfg)}catch(e){cfg.alt=0}}\n")
R("path:'journal/saint-paul.json'", "path:'journal/saint-leu.json'")
R("'data/sondages.json']", "'../data/sondages.json']")
R("Cette nuit a été observée à Saint-Leu : note-la dans l'appli de Saint-Leu, pas ici. Elle sert ici de repère sur ce que donnent les modèles par une très bonne nuit.", "Ta meilleure nuit à Saint-Leu. Saisis ton seeing observé ce soir-là dans le journal (date 11/12/2024) : il comptera dans la correction.")
n = s.count("'ssp.")
s = s.replace("'ssp.", "'ssl.")
os.makedirs('saint-leu', exist_ok=True)
open('saint-leu/index.html', 'w', encoding='utf-8').write(s)
print('saint-leu/index.html généré,', n, 'clés de stockage renommées')
