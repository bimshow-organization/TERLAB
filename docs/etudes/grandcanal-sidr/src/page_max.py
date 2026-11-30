# ── A.16 scénario max : R+2 + combles (décisions du 04/11) — fragment inséré dans build_report_gc_v6.py par _patch_v6.py ──
def _mix(T, n): return ' · '.join('%s %d (%s %%)' % (k, T.get(k, 0), f1(100.0 * T.get(k, 0) / n)) for k in ('T1', 'T2', 'T3', 'T4'))
def _comb(forme, nom):
    b = next(x for x in MX['formes'][forme]['bats'] if x['name'] == nom); out = []
    for t in ('T1', 'T2', 'T3', 'T4'):
        ss = [s for tt, s in b['comb'] if tt == t]
        if ss: out.append('%d %s (%s m²)' % (len(ss), t, f1(sum(ss) / len(ss))))
    return ', '.join(out)
_L, _M, _P = BX['lucarnes'], BX['mansart'], BX['deux-pans']
_fl = lambda forme: next(x for x in MX['formes'][forme]['bats'] if x['name'] == 'Bât. B1')
_b3r2 = next(x for x in MX['formes']['lucarnes']['bats'] if x['name'] == 'Bât. B3')['r2']
_r2txt = ', '.join('%d %s' % (sum(1 for t, _ in _b3r2 if t == k), k) for k in ('T1', 'T2', 'T3', 'T4') if any(t == k for t, _ in _b3r2))
def _row(lab, a, b, c, cls=''): return '<tr class="%s"><td class=cat>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (cls, lab, a, b, c)
_req_plu = lambda n: int(math.ceil(n * plu['places']['parLogement']))
tab_max = ('<table class="cmp mx"><tr><th></th><th>Idéal R+2 (développé)</th><th>Max · deux pans + lucarnes</th><th>Max · mansart</th></tr>'
  + _row('Gabarit', 'R+2 (B1, B2) · R+1 (B3)', 'R+2 + combles (B1, B2, B3)', 'R+2 + combles (B1, B2, B3)')
  + _row('Toit', 'monopente · égout %s m, haut %s m (B1)' % (f1(hE['B1']), f1(hF['B1'])), 'deux pans %s° · égout %s m sur le mur · faîtage %s m · lucarnes' % (f1(_fl('lucarnes')['par']['pente']), f1(MX['E']), f1(MX['H'])),
         'brisis %d° jusqu’à %s m · terrasson %d° · faîtage %s m' % (_fl('mansart')['par']['brisis'], f2(_fl('mansart')['par']['cote_brisis']), _fl('mansart')['par']['terrasson'], f1(MX['H'])))
  + _row('Logements', '<b>%d</b>' % N, '<b>%d</b> (+%d)' % (_L['n'], _L['ajout']), '<b>%d</b> (+%d)' % (_M['n'], _M['ajout']), 'hl')
  + _row('Mixité', _mix(nT, N), _mix(_L['T'], _L['n']), _mix(_M['T'], _M['n']))
  + _row('Combles : profondeur à 1,80 m', '—', '%d %% (%s m sur %s)' % (round(100 * _fl('lucarnes')['fr']), f2(_fl('lucarnes')['w18']), f2(MX['bats'][0]['d'])), '%d %% (%s m sur %s)' % (round(100 * _fl('mansart')['fr']), f2(_fl('mansart')['w18']), f2(MX['bats'][0]['d'])))
  + _row('SHAB (estimée)', '%s m²' % sep(shab), '%s m² (+%s)' % (sep(shab + _L['shab_ajout']), sep(_L['shab_ajout'])), '%s m² (+%s)' % (sep(shab + _M['shab_ajout']), sep(_M['shab_ajout'])))
  + _row('Places requises (SIDR)', '%d' % need, '%d' % _L['req'], '%d' % _M['req'])
  + _row('Places posées (même rez)', '%d' % NPL, '%d' % NPL, '%d' % NPL)
  + _row('<b>Déficit (SIDR)</b>', '0', '<b class=ko>%d places</b>' % _L['deficit'], '<b class=ko>%d places</b>' % _M['deficit'], 'hl')
  + _row('Déficit (PLU, 1 place par logement aidé)', '0', '%d' % max(0, _req_plu(_L['n']) - NPL), '%d' % max(0, _req_plu(_M['n']) - NPL))
  + _row('Ascenseur', 'non (R+2)', 'obligatoire : 3 étages desservis (un par bâtiment au moins)', 'obligatoire : 3 étages desservis')
  + _row('Escalier', 'à l’air libre', 'encloisonné : plancher bas à %s m > 8 m (famille à confirmer)' % f2(MX['bats'][0]['z0']), 'encloisonné (idem)')
  + _row('Accessibilité', '0 logement sans escalier', 'tous les logements par l’ascenseur', 'tous les logements par l’ascenseur')
  + _row('Coursive des combles', '—', 'à l’air libre, %s m, une lucarne-porte par logement' % f2(MX['bats'][0]['c']), 'à l’air libre, %s m' % f2(MX['bats'][0]['c']))
  + _row('Varangue des combles', 'une à chaque niveau', '<b class=ko>aucune</b> (sous l’égout)', '%s m sous le brisis (insuffisant)' % f2(_fl('mansart')['wv']))
  + '</table>')
tab_bat = ('<table class="cmp mx2"><tr><th>Bâtiment</th><th>Ajouté</th><th>Combles · deux pans + lucarnes</th><th>Combles · mansart</th></tr>'
  + ''.join('<tr><td class=cat>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (b['name'].replace('Bât. ', ''), ('R+2 (%s) + combles' % _r2txt) if b['ajout_r2'] else 'combles',
            _comb('lucarnes', b['name']), _comb('mansart', b['name'])) for b in MX['bats']) + '</table>')
a16m = ('<style>.amx{display:grid;grid-template-columns:1fr 128mm;gap:7mm;align-items:start}.amx .cmp{font-size:8.6pt;width:100%}.amx .cmp td,.amx .cmp th{padding:.8mm 1.4mm;line-height:1.22;vertical-align:top}'
  '.amx tr.hl td{background:#fbf3df}.amx h3{margin:2mm 0 1.5mm}.amx p,.amx li{font-size:9pt;line-height:1.3}.amx .coupe svg{width:100%;height:auto;border:1px solid #ddd}.amx .warn{font-size:9pt}.amx .mx2{margin-top:2mm}</style>'
  '<div class="amx"><div><div class="coupe">' + inline(os.path.join(OUT, 'coupes_max.svg')) + '</div>'
  '<p class=note>Coupes types de B1 à l’échelle. Gabarit Ub1 : 9 m à l’égout, 12 m au faîtage ; plancher des combles à %s m (3 × %s m), mur de surcroît de %s m. '
  'Côté accès, le toit s’arrête au nu du mur (décision du 04/11) : la coursive des combles reste à l’air libre et chaque logement a sa lucarne-porte. En jaune, la surface à plus de 1,80 m (SHAB) entre les lucarnes ; hachuré, la surface gagnée sous les lucarnes.</p>'
  % (f2(MX['bats'][0]['z0']), f2(MX['bats'][0]['hEtage']), f2(MX['E'] - MX['bats'][0]['z0'])) + tab_bat +
  '<p class=note>Le rez, l’implantation, les places et les R+1 / R+2 sont ceux du scénario idéal (A.5 à A.14). B3 reçoit un R+2 recopié sur son R+1, puis les combles. Les combles reprennent la trame du niveau courant ; chaque logement prend le type SIDR dont la cible est atteinte à 3 m² près (surface du niveau courant × part de la profondeur à plus de 1,80 m). '
  'Sans lucarne, un toit à deux pans ne laisse que %d %% de la profondeur à plus de 1,80 m (%d logements, dont %d T1).</p>@@VIG@@</div>'
  % (round(100 * _fl('deux-pans')['fr']), _P['n'], _P['T'].get('T1', 0)) +
  '')
_vig = (  '<h3>Points de vigilance propres au scénario max</h3><ul>'
  '<li><b>Lucarnes</b> : le PLU (Ub 2.1.1) ne définit ni l’égout ni les lucarnes. Des lucarnes ponctuelles (au plus la moitié de la façade) laissent l’égout au bas du pan ; une lucarne filante peut être lue comme une façade (égout à environ %s m, hors gabarit). Le niveau des combles peut aussi être lu comme un R+3 au regard de la limite communale de R+2, que le scénario max écarte par définition.</li>'
  '<li><b>Mesure de la hauteur</b> : depuis le point le plus bas du terrain naturel d’emprise (Ub 2.1.1), ou du plancher bas en zone d’aléa inondation. Sur une pente de %s %%, le bas de B1 (%s m de long) peut être 0,5 à 0,9 m sous le sol fini : le gabarit est à recaler bâtiment par bâtiment.</li>'
  '<li><b>Mansart</b> : brisis à %d° jusqu’à %s m ; un brisis aussi raide peut être lu comme un mur, avec l’égout en haut du brisis.</li>'
  '<li><b>Stationnement</b> : %d à %d places manquent au regard du programme SIDR (%d au regard du PLU seul) ; le déficit est chiffré sans être résolu (décision du 04/11).</li>'
  '<li><b>Varangue</b> : aucune sous les combles, alors que la règle du 30/10 en demande une à chaque niveau.</li>'
  '<li><b>Coût</b> : ascenseurs, escaliers encloisonnés et lucarnes ; coursive des combles non couverte.</li></ul>'
  % (f1(_fl('lucarnes')['z_luc']), f1(TP['slope']), f1(lens['B1']), _fl('mansart')['par']['brisis'], f2(_fl('mansart')['par']['cote_brisis']),
     _L['deficit'], _M['deficit'], max(0, _req_plu(_L['n']) - NPL)))

a16m = a16m.replace('@@VIG@@', _vig) + '<div><h3>Le scénario max face au scénario développé</h3>' + tab_max + '<div class="warn" style="margin-top:2.5mm"><b>Estimation, pas un projet dessiné</b> : le moteur de plans ne pose pas encore les combles. Les surfaces viennent d’un calcul de gabarit sur la géométrie réelle des bâtiments ; ni les plans des combles, ni les escaliers encloisonnés, ni les ascenseurs ne sont dessinés.</div>' + '</div></div>'
P.append(page('A.16', 'Scénario max — R+2 + combles (estimé)', a16m))
