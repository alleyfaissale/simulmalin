# Génère les pages du site à partir de modèles. Lancer : python3 src/build.py
import json, math, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "SimulMalin"
DOMAIN = "https://simulmalin.fr"  # À remplacer par le vrai domaine
AD = '<div class="ad-slot" aria-hidden="true">Publicité</div>'

def fr(n,d=0): return f"{n:,.{d}f}".replace(",","\u202f").replace(".",",")

import sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guides import guides as _guides
# Titres et liens des guides (sans les chiffres), utilisés dans les menus et les pages outils
GUIDES_META = [(g["slug"], g["title"], g["desc"], g["tool"]) for g in _guides(lambda *a, **k: "", lambda *a: 1, lambda *a: 1, lambda *a, **k: (0, 1, 1), lambda *a: (0, 0, 0, 0, 1), 4005, 1)]
# ---------- SIMULATEURS À INTÉGRER (iframe) ----------
# Chaque calculateur a une version légère embed-<slug>.html (noindex) que d'autres sites peuvent intégrer.
# Le code proposé place le lien vers SimulMalin HORS de l'iframe, pour qu'il compte comme un vrai lien.
EMBED = ["salaire-brut-net","impot-sur-le-revenu","indemnite-licenciement","frais-de-notaire","credit-immobilier","capacite-emprunt","calcul-tva","calcul-pourcentage","jours-entre-deux-dates","jours-ouvres","allocation-chomage","heures-supplementaires"]
def cards(body):
    out=[];i=0
    while True:
        i=body.find('<div class="card',i)
        if i<0: return out
        j=i;depth=0
        while True:
            o=body.find('<div',j);c=body.find('</div>',j)
            if o!=-1 and o<c: depth+=1;j=o+4
            else:
                depth-=1;j=c+6
                if depth==0: break
        out.append(body[i:j]);i=j
EMBED_H = {"salaire-brut-net":740,"impot-sur-le-revenu":920,"indemnite-licenciement":540,"frais-de-notaire":740,"credit-immobilier":1240,"capacite-emprunt":780,"calcul-tva":590,"calcul-pourcentage":1360,"jours-entre-deux-dates":790,"jours-ouvres":1020,"allocation-chomage":850,"heures-supplementaires":1000}  # hauteur mesurée à 760 px de large
def embed_code(slug, name):
    return (f'<iframe src="{DOMAIN}/embed-{slug}.html" title="{name} – SimulMalin" width="100%" height="{EMBED_H.get(slug,760)}" loading="lazy" style="border:0;max-width:760px;display:block"></iframe>\n'
            f'<p style="font-size:13px;margin:4px 0 0">Simulateur gratuit proposé par <a href="{DOMAIN}/{slug}.html">SimulMalin : {name.lower()}</a></p>')
def embed_box(slug, name):
    code=embed_code(slug,name).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
    return (f'<h2>Intégrer ce simulateur sur votre site</h2><p>Vous avez un blog, un site d\'agence ou un intranet ? Copiez ce code pour afficher gratuitement le simulateur « {name} » sur votre page. '
            f'Il reste à jour automatiquement, sans publicité dans le cadre. Voir tous les <a href="integrer-simulateurs.html">simulateurs à intégrer</a>.</p>'
            f'<textarea class="embed" readonly rows="4" aria-label="Code à copier pour intégrer le simulateur" onclick="this.select()">{code}</textarea>')
def write_embed(slug, name, body, script):
    cs=cards(body)
    if 'id="tab"' in body:  # tableau d'amortissement du crédit, hors de la carte principale
        i=body.find("<h2>Tableau d'amortissement");j=body.find("</table></div>",i)+len("</table></div>")
        cs.append('<div class="card">'+body[i:j].replace("<h2>","<h2 style=\"margin-top:0\">",1).replace('<div class="tablewrap">','<div class="tablewrap" style="max-height:300px;overflow:auto">',1)+'</div>')
    html=f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex">
<title>{name} – SimulMalin</title><link rel="canonical" href="{DOMAIN}/{slug}.html"><link rel="stylesheet" href="fonts.css"><link rel="stylesheet" href="style.css"><base target="_blank">
</head><body class="embed-body"><main class="wrap">{"".join(cs)}<p class="embed-by">Simulateur <a href="{slug}.html">SimulMalin</a> · résultats indicatifs</p></main>
<script>const eur=n=>n.toLocaleString('fr-FR',{{style:'currency',currency:'EUR',maximumFractionDigits:0}}).replace(/\\u202f/g,'\\u00a0');const eur2=n=>n.toLocaleString('fr-FR',{{style:'currency',currency:'EUR'}}).replace(/\\u202f/g,'\\u00a0');</script>
<script src="ui.js"></script>
{script}
<script>(function(){{function h(){{parent.postMessage({{simulmalin:1,h:document.documentElement.scrollHeight}},'*')}}addEventListener('load',h);addEventListener('input',function(){{setTimeout(h,50)}});addEventListener('change',h)}})()</script></body></html>"""
    open(os.path.join(ROOT, f"embed-{slug}.html"), "w", encoding="utf-8").write(html)

UPD = {"calendrier-2027":"décembre 2026","allocation-chomage":"décembre 2026","heures-supplementaires":"décembre 2026"}
PAGES = []
def page(slug, title, desc, body, faq=None, script=""):
    if slug not in ("index","mentions-legales","confidentialite","contact","a-propos"):
        PAGES.append({"u": slug + ".html", "t": re.split(r" : | – ", title)[0].strip(), "d": (desc if len(desc)<=110 else desc[:110].rsplit(" ",1)[0]+"…")})
    ld = []
    if faq:
        ld.append({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
            {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in faq]})
    ld_html = "".join(f'<script type="application/ld+json">{json.dumps(x,ensure_ascii=False)}</script>' for x in ld)
    faq_html = ""
    if faq:
        faq_html = "<h2>Questions fréquentes</h2>" + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q,a in faq)
    tool = slug in ICONS
    crumb = f'<nav class="crumb"><a href="index.html">Accueil</a> › <span>{title.split(":")[0].split("–")[0].strip()}</span> <em class="upd">Mis à jour : {UPD.get(slug,"novembre 2026")}</em></nav>' if tool else ""
    tname = next((t[2] for _,l in TOOLS for t in l if t[0]==slug), "") if tool else ""
    rel = (embed_box(slug, tname) if slug in EMBED else "") + ((f'<p class="sources">Sources : {SOURCES[slug]}. Barèmes vérifiés en {UPD.get(slug,"novembre 2026")}.</p>' if slug in SOURCES else "") + related(slug)) if tool else ""
    if slug in ("salaire-brut-net","frais-de-notaire","credit-immobilier","capacite-emprunt","indemnite-licenciement","calcul-tva","jours-entre-deux-dates","impot-sur-le-revenu","jours-ouvres","allocation-chomage","heures-supplementaires"):
        body = body.replace('<div class="card">', '<div class="card calc">', 1)
    url = f"{DOMAIN}/{'' if slug=='index' else slug+'.html'}"
    html = f"""<!doctype html>
<html lang="fr"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{url}">
<meta property="og:title" content="{title}"><meta property="og:description" content="{desc}"><meta property="og:type" content="website">
<link rel="preload" href="fonts/inter-normal-400-latin.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="fonts.css"><link rel="stylesheet" href="style.css"><link rel="icon" href="favicon.svg" type="image/svg+xml"><meta name="theme-color" content="#1d5c45">{ld_html}
<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-5054730715284709" crossorigin="anonymous"></script>
</head><body>
<header><div class="wrap"><a class="logo" href="index.html"><img src="favicon.svg" alt="" width="28" height="28">Simul<span>Malin</span></a>
<form class="search" role="search" onsubmit="return false"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg><input id="q" type="search" placeholder="Rechercher un calcul…" aria-label="Rechercher un calcul" autocomplete="off"><div id="sr" role="listbox"></div></form>
<nav><a href="salaire-brut-net.html">Salaire</a><a href="frais-de-notaire.html">Notaire</a><a href="credit-immobilier.html">Crédit</a><a href="guides.html">Guides</a><a href="index.html#outils">Tous les outils</a></nav></div></header>
<main class="wrap">{crumb}{body}{faq_html}{rel}{AD if slug not in ('mentions-legales','confidentialite','a-propos','contact') else ''}</main>
<footer><div class="wrap"><div class="fcols">{FOOT}<div><h3>SimulMalin</h3><a href="guides.html">Guides pratiques</a><a href="integrer-simulateurs.html">Simulateurs à intégrer</a><a href="a-propos.html">À propos</a><a href="contact.html">Contact</a><a href="mentions-legales.html">Mentions légales</a><a href="confidentialite.html">Confidentialité et cookies</a></div></div>
<p class="fine">© 2026 {SITE}. Les résultats sont des estimations indicatives et ne remplacent pas l'avis d'un professionnel. Barèmes vérifiés en novembre 2026.</p></div></footer>
<script>const eur=n=>n.toLocaleString('fr-FR',{{style:'currency',currency:'EUR',maximumFractionDigits:0}}).replace(/\u202f/g,'\u00a0');const eur2=n=>n.toLocaleString('fr-FR',{{style:'currency',currency:'EUR'}}).replace(/\u202f/g,'\u00a0');</script>
<script src="search.js" defer></script><script src="ui.js"></script>
{script}</body></html>"""
    open(os.path.join(ROOT, slug + ".html"), "w", encoding="utf-8").write(html)
    if slug in EMBED: write_embed(slug, tname, body, script)
    return url

TOOLS = [
 ("Emploi et salaire", [
  ("salaire-brut-net","💶","Salaire brut → net","Convertissez votre salaire mensuel, annuel ou horaire.","#e8f0fe"),
  ("impot-sur-le-revenu","🧮","Impôt sur le revenu","Montant 2026, parts, décote, taux moyen et marginal.","#e8eaf6"),
  ("indemnite-licenciement","📄","Indemnité de licenciement","Minimum légal, aussi valable en rupture conventionnelle.","#fdecea"),
  ("allocation-chomage","📉","Allocation chômage (ARE)","Montant net par mois et durée d'indemnisation.","#e0f2f1"),
  ("heures-supplementaires","⏱️","Heures supplémentaires","Majoration, gain net et part exonérée d'impôt.","#fff8e1")]),
 ("Immobilier", [
  ("frais-de-notaire","🏠","Frais de notaire","Estimez les frais d'achat dans l'ancien ou le neuf.","#e6f4ea"),
  ("credit-immobilier","🏦","Crédit immobilier","Mensualités, coût total et tableau d'amortissement.","#fef7e0"),
  ("capacite-emprunt","💰","Capacité d'emprunt","Combien pouvez-vous emprunter selon vos revenus ?","#e8f5e9")]),
 ("Outils du quotidien", [
  ("calcul-tva","🧾","Calcul de TVA","Passez du HT au TTC et inversement.","#f3e8fd"),
  ("calcul-pourcentage","📊","Pourcentages","Remise, augmentation, taux d'évolution.","#e0f7fa"),
  ("jours-entre-deux-dates","📅","Jours entre deux dates","Jours calendaires et jours ouvrés.","#fce8f3"),
  ("jours-ouvres","🗓️","Jours ouvrés et fériés","Jours ouvrés et ouvrables, jours fériés déduits.","#fff3e0"),
  ("calendrier-2027","🗓️","Calendrier 2027","Fériés, vacances scolaires, semaines, à imprimer.","#ede7f6")]),
]
ICONS = {
 "salaire-brut-net":('<rect x="3" y="6" width="18" height="13" rx="2"/><path d="M3 10h18M16 15h2"/>',"#1f6feb","#e8f0fe"),
 "impot-sur-le-revenu":('<path d="M6 3h9l4 4v14H6z"/><path d="M15 3v4h4M9.5 17l5-6"/><circle cx="10" cy="11.5" r="1"/><circle cx="14" cy="16.5" r="1"/>',"#3949ab","#e8eaf6"),
 "indemnite-licenciement":('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5M9 13h6M9 17h6"/>',"#d93025","#fdecea"),
 "allocation-chomage":('<path d="M4 4v16h16"/><path d="M7 9l4 4 3-3 5 5"/><path d="M19 11v4h-4"/>',"#00796b","#e0f2f1"),
 "heures-supplementaires":('<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M10 2h4M19 6l1.5-1.5"/><path d="M8.5 19.5h7"/>',"#b26a00","#fff8e1"),
 "frais-de-notaire":('<path d="M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z"/>',"#0f9d58","#e6f4ea"),
 "credit-immobilier":('<path d="M3 21h18M5 21V10M19 21V10M9.5 21V10M14.5 21V10M2 10l10-6 10 6z"/>',"#b06000","#fef7e0"),
 "capacite-emprunt":('<circle cx="12" cy="12" r="9"/><path d="M15 9.5a3 3 0 0 0-3-1.5c-1.7 0-3 .9-3 2s1.3 1.7 3 2 3 .9 3 2-1.3 2-3 2a3 3 0 0 1-3-1.5M12 6v2M12 16v2"/>',"#2e7d32","#e8f5e9"),
 "calcul-tva":('<path d="M5 3h14v18l-3-2-2 2-2-2-2 2-2-2-3 2z"/><path d="M9 8h6M9 12h6"/>',"#8430ce","#f3e8fd"),
 "calcul-pourcentage":('<path d="M19 5L5 19"/><circle cx="7" cy="7" r="2.5"/><circle cx="17" cy="17" r="2.5"/>',"#007b83","#e0f7fa"),
 "jours-entre-deux-dates":('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',"#c5221f","#fce8f3"),
 "calendrier-2027":('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M7 14h2M11 14h2M15 14h2M7 17.5h2M11 17.5h2"/>',"#5e35b1","#ede7f6"),
 "jours-ouvres":('<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M8 15.5l2.5 2.5 5-5"/>',"#e65100","#fff3e0"),
}
def icon(slug):
    d,fg,bg=ICONS[slug]
    return f'<span class="ico" style="background:{bg};color:{fg}"><svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg></span>'
def card(t): return f'<a class="tool" href="{t[0]}.html">{icon(t[0])}<span><strong>{t[2]}</strong><small>{t[3]}</small></span></a>'
def related(slug):
    allt=[t for _,l in TOOLS for t in l if t[0]!=slug][:3]
    gl=[g for g in GUIDES_META if g[3]==slug]
    gh=('<h2>Pour aller plus loin</h2><ul class="guides">'+"".join(f'<li><a href="{g[0]}.html">{g[1]}</a></li>' for g in gl)+'</ul>') if gl else ''
    return gh+'<h2>Autres simulateurs utiles</h2><div class="grid">'+"".join(card(t) for t in allt)+'</div>'

SOURCES = {
 "salaire-brut-net":'<a href="https://www.urssaf.fr" rel="nofollow">urssaf.fr</a> et <a href="https://www.service-public.gouv.fr" rel="nofollow">service-public.gouv.fr</a>',
 "indemnite-licenciement":'<a href="https://www.service-public.gouv.fr" rel="nofollow">service-public.gouv.fr</a> (Code du travail)',
 "frais-de-notaire":'<a href="https://www.service-public.gouv.fr" rel="nofollow">service-public.gouv.fr</a>, <a href="https://www.notaires.fr" rel="nofollow">notaires.fr</a> et <a href="https://www.impots.gouv.fr" rel="nofollow">impots.gouv.fr</a>',
 "credit-immobilier":'<a href="https://www.banque-france.fr" rel="nofollow">Banque de France</a> et recommandations du HCSF',
 "capacite-emprunt":'<a href="https://www.banque-france.fr" rel="nofollow">Banque de France</a> et recommandations du HCSF',
 "calcul-tva":'<a href="https://www.impots.gouv.fr" rel="nofollow">impots.gouv.fr</a>',
 "jours-ouvres":'<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F2405" rel="nofollow">service-public.gouv.fr</a> et <a href="https://www.legifrance.gouv.fr/codes/id/LEGISCTA000033008129/" rel="nofollow">Code du travail, art. L3133-1</a>',
 "calendrier-2027":'<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F2405" rel="nofollow">service-public.gouv.fr</a> (jours fériés), <a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F31952" rel="nofollow">service-public.gouv.fr</a> (vacances scolaires 2026-2027) et <a href="https://www.legifrance.gouv.fr/codes/id/LEGISCTA000033008129/" rel="nofollow">Code du travail, art. L3133-1</a>',
 "allocation-chomage":'<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F14860" rel="nofollow">service-public.gouv.fr</a> (montant et SJR), <a href="https://www.unedic.org/la-reglementation/fiches-thematiques/allocation-d-aide-au-retour-a-l-emploi-are" rel="nofollow">Unédic</a> (durées, dégressivité, retenues) et <a href="https://code.travail.gouv.fr/actualite/rupture-conventionnelle-et-chomage-les-nouvelles-durees-dindemnisation-a-partir-du-1er-septembre-2026" rel="nofollow">code.travail.gouv.fr</a> (rupture conventionnelle)',
 "heures-supplementaires":'<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F2391" rel="nofollow">service-public.gouv.fr</a> (majorations, réduction de cotisations, contingent), <a href="https://simulateur-ir-ifi.impots.gouv.fr/calcul_impot/2027/aides/salaires.htm" rel="nofollow">impots.gouv.fr</a> (exonération d\'impôt de 7 500 € pour 2026) et <a href="https://boss.gouv.fr/portail/accueil/exonerations/exonerations-heures-supplementai.html" rel="nofollow">BOSS</a> (CSG non déductible)',
 "impot-sur-le-revenu":'<a href="https://www.service-public.gouv.fr/particuliers/vosdroits/F1419" rel="nofollow">service-public.gouv.fr</a> (loi de finances pour 2026) et <a href="https://www.impots.gouv.fr" rel="nofollow">impots.gouv.fr</a>',
}

FOOT = "".join('<div><h3>'+c+'</h3>'+"".join(f'<a href="{t[0]}.html">{t[2]}</a>' for t in l)+'</div>' for c,l in TOOLS)
urls = []

# ---------- SALAIRE ----------
# Barèmes 2026 (sources : URSSAF, Agirc-Arrco, service-public.fr). PMSS 2026 = 4 005 €.
PMSS = 4005
SMIC = 1897.35  # SMIC mensuel brut 35 h depuis le 1er décembre 2026 (décret n° 2026-1082 du 25/11/2026, 12,51 €/h)
ANNUELS = sorted(list(range(18000,60001,1000)) + list(range(18500,49501,1000)) + [62000,65000,70000,75000,80000,90000,100000])
SMIC_H = 12.51
HORAIRES = [12.51,13,13.5,14,14.5,15,15.5,16,16.5,17,17.5,18,19,20,21,22,23,24,25,30,35,40]
def h_txt(h): return fr(h, 0 if h==int(h) else 2)
def h_slug(h): return f"salaire-horaire-{int(h)}{'' if h==int(h) else '-'+str(round(h*100)%100).ljust(2,'0')}-euros-brut-en-net"
def an_slug(a): return f"salaire-{a}-euros-brut-annuel-en-net"
def cotis(b, st):
    """Cotisations salariales mensuelles (hors mutuelle) pour un brut mensuel b.
    st : 'nc' non-cadre, 'c' cadre, 'fp' fonctionnaire titulaire (primes = 20 % du brut)."""
    csg = 0.097 * (0.9825 * min(b, 4*PMSS) + max(b - 4*PMSS, 0))  # CSG 9,20 % + CRDS 0,50 %
    if st == 'fp':
        ti = 0.8 * b  # traitement indiciaire
        return 0.111 * ti + 0.05 * min(b - ti, 0.2 * ti) + csg  # pension civile/CNRACL 11,10 % + RAFP 5 %
    t1 = min(b, PMSS); t2 = min(max(b - PMSS, 0), 7*PMSS)
    c = 0.069*t1 + 0.004*b + (0.0315 + 0.0086)*t1 + (0.0864 + 0.0108)*t2 + csg
    if b > PMSS: c += 0.0014 * (t1 + t2)  # CET
    if st == 'c': c += 0.00024 * min(b, 4*PMSS)  # APEC
    return c
def net(b, st): return b - cotis(b, st)
COTIS_JS = """const P=4005;function cotis(b,st){const csg=0.097*(0.9825*Math.min(b,4*P)+Math.max(b-4*P,0));
if(st==='fp'){const ti=0.8*b;return 0.111*ti+0.05*Math.min(b-ti,0.2*ti)+csg}
const t1=Math.min(b,P),t2=Math.min(Math.max(b-P,0),7*P);let c=0.069*t1+0.004*b+0.0401*t1+0.0972*t2+csg;
if(b>P)c+=0.0014*(t1+t2);if(st==='c')c+=0.00024*Math.min(b,4*P);return c}"""

urls.append(page("salaire-brut-net", "Salaire brut en net 2026 : calculateur gratuit et instantané",
 "Convertissez votre salaire brut en net (et net en brut) avec les taux de cotisations 2026 : cadre, non-cadre, fonction publique. Mensuel, annuel, horaire, avec prélèvement à la source.",
 """<h1>Calcul salaire brut en net 2026</h1>
<p class="lead">Saisissez un montant brut ou net : l'autre se calcule automatiquement avec les taux de cotisations 2026.</p>
<div class="card">
<div class="row"><div><label for="statut">Statut</label><select id="statut">
<option value="nc">Salarié non-cadre (privé)</option><option value="c">Salarié cadre (privé)</option>
<option value="fp">Fonctionnaire titulaire</option></select></div>
<div><label for="periode">Période</label><select id="periode"><option value="1">Mensuel</option><option value="12">Annuel</option><option value="h">Horaire (35 h)</option></select></div></div>
<div class="row"><div><label for="brut">Salaire brut (€)</label><input id="brut" type="number" inputmode="decimal" value="2500" data-range="1000,10000,50" data-suffix="€"></div>
<div><label for="net">Salaire net avant impôt (€)</label><input id="net" type="number" inputmode="decimal" data-suffix="€"></div></div>
<div class="row"><div><label for="mut">Mutuelle et prévoyance, part salariale (€ / mois)</label><input id="mut" type="number" step="1" value="0" data-suffix="€"></div>
<div><label for="pas">Taux de prélèvement à la source (%)</label><input id="pas" type="number" step="0.1" value="0" data-suffix="%"></div></div>
<div class="result" aria-live="polite"><div>Net après impôt</div><div class="big" id="apres">–</div>
<div class="bar" id="bar"></div><div class="kv"><span>Net mensuel avant impôt</span><b id="nm">–</b></div>
<div class="kv"><span>Net annuel avant impôt</span><b id="na">–</b></div>
<div class="kv"><span>Cotisations salariales</span><b id="cot">–</b></div></div>
</div>
""" + AD + """
<h2>Montants les plus recherchés</h2><p class="chips">""" + "".join(f'<a href="salaire-{m}-euros-brut-en-net.html">{m} € brut</a>' for m in range(1500,5001,100)) + """</p>
<h2>Net en brut : les montants les plus recherchés</h2><p class="chips">""" + "".join(f'<a href="salaire-{n}-euros-net-en-brut.html">{n} € net</a>' for n in range(1200,4001,100)) + """</p>
<h2>Salaire brut annuel en net</h2><p class="chips">""" + "".join(f'<a href="{an_slug(a)}.html">{a//1000}\u202f000 € brut/an</a>' for a in ANNUELS if a%1000==0) + """</p>
<p>Montants intermédiaires : """ + " · ".join(f'<a href="{an_slug(a)}.html">{fr(a)} €</a>' for a in ANNUELS if a%1000) + """.</p>
<p>Vous faites des heures au-delà de 35 h ? Estimez leur montant net, majoration comprise, avec le <a href="heures-supplementaires.html">calcul des heures supplémentaires</a>.</p>
<h2>Taux horaire brut en net</h2><p class="chips">""" + "".join(f'<a href="{h_slug(h)}.html">{h_txt(h)} € brut/h</a>' for h in HORAIRES) + """</p>
<h2>Comment passer du brut au net ?</h2>
<p>Le salaire net correspond au salaire brut diminué des cotisations salariales. Dans le privé en 2026, elles comprennent l'assurance vieillesse (6,90 % jusqu'au plafond de la Sécurité sociale de 4 005 € par mois, plus 0,40 % sur tout le salaire), la retraite complémentaire Agirc-Arrco (3,15 % + 0,86 % jusqu'au plafond, 8,64 % + 1,08 % au-delà) et la CSG-CRDS (9,70 % sur 98,25 % du brut). Cela représente environ 21 % du brut, auxquels s'ajoute la part salariale de votre mutuelle et de votre prévoyance.</p>
<p>Un cadre paie en plus la cotisation APEC (0,024 %) : sous le plafond de 4 005 €, son net est donc presque identique à celui d'un non-cadre. Pour un fonctionnaire titulaire, la retenue pour pension (11,10 % du traitement indiciaire), la retraite additionnelle sur les primes (5 %) et la CSG-CRDS représentent environ 19 % du brut.</p>
<p>Depuis 2019, l'impôt sur le revenu est en plus prélevé à la source. Le montant versé sur votre compte est donc le « net après impôt ». Pour estimer votre impôt annuel et votre taux, utilisez notre <a href="impot-sur-le-revenu.html">calculateur d'impôt sur le revenu</a>.</p>
<p class="note">Estimation indicative avec les taux 2026 du régime général, hors mutuelle si vous ne la renseignez pas. Pour la fonction publique, le calcul suppose des primes égales à 20 % du brut. Votre fiche de paie peut différer selon votre convention collective, votre prévoyance et vos avantages en nature.</p>""",
 faq=[("Combien fait 2 000 € brut en net ?",f"Pour un salarié du privé, cadre ou non-cadre, 2 000 € brut par mois donnent environ {fr(net(2000,'nc'))} € net avant impôt en 2026, avant la part salariale de la mutuelle d'entreprise."),
      ("Quelle différence entre net avant et après impôt ?","Le net avant impôt sert de base au prélèvement à la source. Le net après impôt est ce que vous recevez réellement sur votre compte."),
      ("Un cadre touche-t-il moins de net qu'un non-cadre pour le même brut ?","Presque pas sous le plafond de la Sécurité sociale (4 005 € brut par mois en 2026) : seule la cotisation APEC de 0,024 % s'ajoute. Au-delà, la part du salaire qui dépasse le plafond supporte des cotisations de retraite complémentaire plus élevées, pour les cadres comme pour les non-cadres, et la prévoyance des cadres est souvent plus chère.")],
 script="""<script>
const $=id=>document.getElementById(id);let src='brut';
""" + COTIS_JS + """
function per(){const p=$('periode').value;return p==='h'?151.67:(+p===12?1/12:1)}
function brutDe(n,st){let lo=0,hi=n*2+100;for(let i=0;i<60;i++){const m=(lo+hi)/2;(m-cotis(m,st)<n)?lo=m:hi=m}return (lo+hi)/2}
function calc(){const st=$('statut').value,f=per(),mut=+$('mut').value||0;
 if(src==='brut'){const b=+$('brut').value*f;$('net').value=$('brut').value?((b-cotis(b,st)-mut)/f).toFixed(2):''}
 else{const n=+$('net').value*f;$('brut').value=$('net').value?(brutDe(n+mut,st)/f).toFixed(2):''}
 const bm=+$('brut').value*f,nm=bm-cotis(bm,st)-mut,pas=+$('pas').value/100;
 $('nm').textContent=eur2(nm);bar('bar',[{l:'Net versé',v:nm*(1-pas),c:'var(--accent)'},{l:'Impôt à la source',v:nm*pas,c:'#c9a227'},{l:'Cotisations',v:cotis(bm,st),c:'#b9b3a5'},{l:'Mutuelle',v:mut,c:'#8c8577'}]);$('na').textContent=eur(nm*12);$('cot').textContent=eur2(bm-nm)+' / mois';$('apres').textContent=eur2(nm*(1-pas))+' / mois'}
$('brut').oninput=()=>{src='brut';calc()};$('net').oninput=()=>{src='net';calc()};['statut','periode','pas','mut'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- NOTAIRE ----------
urls.append(page("frais-de-notaire", "Calcul frais de notaire 2026 : simulateur ancien et neuf",
 "Estimez vos frais de notaire 2026 pour un achat immobilier dans l'ancien ou le neuf : droits de mutation, émoluments, débours. Détail complet et gratuit.",
 """<h1>Calcul des frais de notaire 2026</h1>
<p class="lead">Environ 7 à 8 % du prix dans l'ancien, 2 à 3 % dans le neuf. Obtenez le détail exact.</p>
<div class="card"><div class="row">
<div><label for="prix">Prix d'achat du bien (€)</label><input id="prix" type="number" value="250000" data-range="50000,1000000,5000" data-suffix="€"></div>
<div><label for="type">Type de bien</label><select id="type"><option value="ancien">Ancien</option><option value="neuf">Neuf (VEFA)</option></select></div></div>
<div class="row"><div><label for="dmto">Taux du département (ancien)</label><select id="dmto">
<option value="0.0631850">Taux relevé (5 %) – 88 départements en 2026</option><option value="0.0580665">Taux de 4,5 % – autres départements et primo-accédants</option><option value="0.0509006">Taux de 3,8 % – Indre</option></select></div>
<div><label for="mob">Mobilier inclus (€, déductible)</label><input id="mob" type="number" value="0" data-suffix="€"></div></div>
<div class="result" aria-live="polite"><div>Frais de notaire estimés</div><div class="big" id="tot">–</div>
<div class="bar" id="bar"></div><div class="kv"><span>Droits de mutation (taxes)</span><b id="d">–</b></div>
<div class="kv"><span>Émoluments du notaire (TTC)</span><b id="e">–</b></div>
<div class="kv"><span>Contribution de sécurité immobilière</span><b id="c">–</b></div>
<div class="kv"><span>Formalités et débours (estimation)</span><b id="f">–</b></div>
<div class="kv"><span>Part du prix</span><b id="pct">–</b></div></div></div>
""" + AD + """
<h2>Frais de notaire par prix</h2><p class="chips">""" + "".join(f'<a href="frais-de-notaire-{p}-euros.html">{p//1000} 000 €</a>' for p in range(100000,500001,25000)) + """</p>
<h2>De quoi se composent les frais de notaire ?</h2>
<p>Malgré leur nom, près de 80 % des « frais de notaire » sont des taxes reversées à l'État et aux collectivités (droits de mutation). Le reste comprend la rémunération réglementée du notaire (émoluments, selon un barème national), la contribution de sécurité immobilière (0,10 %) et les débours avancés pour votre compte.</p>
<p>Depuis avril 2025, les départements peuvent relever leur taux de 4,5 % à 5 % jusqu'au 31 mars 2028. Au 1er juin 2026, 88 départements l'ont fait. Les 11 autres restent à 4,5 % (Hautes-Alpes, Alpes-Maritimes, Ardèche, Charente, Drôme, Lozère, Oise, Hautes-Pyrénées, Saône-et-Loire, Guadeloupe et Mayotte) et l'Indre applique 3,8 %. À ces taux s'ajoutent la taxe communale de 1,20 % et les frais d'assiette de l'État (2,37 % du droit départemental).</p>
<p>La hausse à 5 % ne s'applique pas aux primo-accédants, c'est-à-dire aux acheteurs qui n'ont pas été propriétaires de leur résidence principale au cours des deux dernières années et qui achètent leur future résidence principale : choisissez alors le taux de 4,5 %.</p>
<p>Les émoluments du notaire suivent le barème national reconduit à l'identique jusqu'au 29 février 2028 : 3,870 % jusqu'à 6 500 €, 1,596 % de 6 500 à 17 000 €, 1,064 % de 17 000 à 60 000 € et 0,799 % au-delà, hors TVA de 20 %. Pour un prix d'au moins 100 000 €, le notaire peut accorder une remise de 20 % au maximum sur la part de ses émoluments calculée au-delà de 100 000 €. Les formalités et débours (cadastre, urbanisme, état hypothécaire…) sont estimés ici à 1 200 € ; le montant exact figure dans le décompte de votre notaire.</p>
<p class="note">Estimation indicative. Seul votre notaire peut vous communiquer le montant définitif.</p>""",
 faq=[("Comment réduire ses frais de notaire ?","Vous pouvez déduire du prix la valeur du mobilier vendu avec le logement (cuisine équipée, électroménager), dans une limite raisonnable d'environ 5 % du prix."),
      ("Les frais de notaire peuvent-ils être financés par le prêt ?","Certaines banques acceptent de les financer, mais la plupart demandent qu'ils soient couverts par votre apport personnel."),
      ("Pourquoi les frais sont-ils plus bas dans le neuf ?","Dans le neuf, l'acheteur paie la TVA incluse dans le prix ; les droits de mutation sont donc réduits à environ 0,7 %.")],
 script="""<script>
const $=id=>document.getElementById(id);
function emol(p){const t=[[6500,.0387],[17000,.01596],[60000,.01064],[Infinity,.00799]];let r=0,prev=0;for(const[l,x]of t){if(p>prev)r+=(Math.min(p,l)-prev)*x;prev=l}return r*1.2}
function calc(){const prix=Math.max(0,+$('prix').value-+$('mob').value),neuf=$('type').value==='neuf';$('dmto').disabled=neuf;
 const d=prix*(neuf?0.00715:+$('dmto').value),e=emol(prix),c=Math.max(15,prix*0.001),f=1200,t=d+e+c+f;
 $('d').textContent=eur(d);$('e').textContent=eur(e);$('c').textContent=eur(c);$('f').textContent=eur(f);$('tot').textContent=eur(t);bar('bar',[{l:'Taxes',v:d,c:'#b9b3a5'},{l:'Notaire',v:e,c:'var(--accent)'},{l:'Débours',v:f,c:'#c9a227'},{l:'Sécurité immo.',v:c,c:'#8c8577'}]);
 $('pct').textContent=(+$('prix').value?(t/+$('prix').value*100).toFixed(2).replace('.',','):0)+' %'}
['prix','type','dmto','mob'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- CRÉDIT ----------
urls.append(page("credit-immobilier", "Simulateur crédit immobilier 2026 : mensualités et coût total",
 "Calculez gratuitement vos mensualités de crédit immobilier, le coût total des intérêts et de l'assurance, et votre tableau d'amortissement année par année.",
 """<h1>Simulateur de crédit immobilier</h1>
<p class="lead">Mensualité, coût total et tableau d'amortissement, mis à jour en direct.</p>
<div class="card"><div class="row">
<div><label for="cap">Montant emprunté (€)</label><input id="cap" type="number" value="200000" data-range="20000,800000,5000" data-suffix="€"></div>
<div><label for="duree">Durée (années)</label><input id="duree" type="number" value="25" min="1" max="30" data-range="5,30,1" data-suffix="ans"></div></div>
<div class="row"><div><label for="taux">Taux nominal annuel (%)</label><input id="taux" type="number" step="0.01" value="3.70" data-range="1,7,0.05" data-suffix="%"></div>
<div><label for="ass">Taux d'assurance annuel (%)</label><input id="ass" type="number" step="0.01" value="0.30" data-range="0,1,0.01" data-suffix="%"></div></div>
<label for="rev">Revenus nets mensuels du foyer (€, optionnel)</label><input id="rev" type="number" value="" data-suffix="€">
<div class="result" aria-live="polite"><div>Mensualité (assurance incluse)</div><div class="big" id="m">–</div>
<div class="bar" id="bar"></div><div class="kv"><span>Dont assurance</span><b id="ma">–</b></div>
<div class="kv"><span>Coût total des intérêts</span><b id="ci">–</b></div>
<div class="kv"><span>Coût total de l'assurance</span><b id="ca">–</b></div>
<div class="kv"><span>Coût total du crédit</span><b id="ct">–</b></div>
<div class="kv"><span>Taux d'endettement</span><b id="te">–</b></div></div></div>
""" + AD + """
<h2>Tableau d'amortissement annuel</h2><div class="tablewrap"><table id="tab"><thead><tr><th>Année</th><th>Capital remboursé</th><th>Intérêts</th><th>Capital restant</th></tr></thead><tbody></tbody></table></div>
<h2>Simulations les plus recherchées</h2><p class="chips">""" + "".join(f'<a href="emprunter-{c}-euros-sur-{y}-ans.html">{c//1000} 000 € sur {y} ans</a>' for c in range(100000,400001,50000) for y in (20,25)) + """</p>
<h2>Comment est calculée la mensualité ?</h2>
<p>La mensualité d'un prêt amortissable est constante : au début, elle rembourse surtout des intérêts, puis de plus en plus de capital. L'assurance emprunteur est ici calculée sur le capital initial, comme dans la plupart des contrats bancaires.</p>
<p>Les banques limitent le taux d'endettement à 35 % des revenus, assurance comprise, et la durée à 25 ans (27 ans pour certains achats dans le neuf).</p>
<p>En novembre 2026, les taux moyens hors assurance se situent autour de 3,5 à 3,9 % sur 20 à 25 ans selon les courtiers. Le taux proposé par défaut (3,70 %) est donc un point de départ : remplacez-le par celui de votre offre.</p>""",
 faq=[("Quelle mensualité pour 200 000 € sur 25 ans ?","À 3,70 % hors assurance, la mensualité est d'environ 1 025 €. Avec une assurance à 0,30 %, comptez environ 1 075 €."),
      ("Qu'est-ce que le taux d'endettement ?","C'est la part de vos revenus consacrée au remboursement de vos crédits. Le Haut Conseil de stabilité financière le plafonne à 35 %."),
      ("Peut-on changer d'assurance emprunteur ?","Oui, depuis la loi Lemoine de 2022, vous pouvez changer d'assurance à tout moment, ce qui permet souvent d'économiser plusieurs milliers d'euros.")],
 script="""<script>
const $=id=>document.getElementById(id);
function calc(){const C=+$('cap').value,n=Math.round(+$('duree').value*12),r=+$('taux').value/100/12,a=C*(+$('ass').value/100)/12;
 if(!C||!n)return;const m=r?C*r/(1-Math.pow(1+r,-n)):C/n,tot=m+a;
 $('m').textContent=eur2(tot);$('ma').textContent=eur2(a);$('ci').textContent=eur(m*n-C);$('ca').textContent=eur(a*n);$('ct').textContent=eur(m*n-C+a*n);bar('bar',[{l:'Capital',v:C,c:'var(--accent)'},{l:'Intérêts',v:m*n-C,c:'#c9a227'},{l:'Assurance',v:a*n,c:'#b9b3a5'}]);
 const rev=+$('rev').value;$('te').textContent=rev?(tot/rev*100).toFixed(1)+' %'+(tot/rev>0.35?' (au-delà de 35 %)':''):'Renseignez vos revenus';
 let k=C,rows='';for(let y=1;y*12<=n+11&&k>0.5;y++){let cp=0,it=0;for(let i=0;i<12&&k>0.5;i++){const x=k*r,p=m-x;it+=x;cp+=p;k-=p}rows+=`<tr><td>${y}</td><td>${eur(cp)}</td><td>${eur(it)}</td><td>${eur(Math.max(0,k))}</td></tr>`}
 document.querySelector('#tab tbody').innerHTML=rows}
['cap','duree','taux','ass','rev'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- TVA ----------
urls.append(page("calcul-tva", "Calcul TVA : convertir HT en TTC et TTC en HT (20 %, 10 %, 5,5 %)",
 "Calculateur de TVA gratuit : passez du prix HT au prix TTC et inversement avec les taux français 20 %, 10 %, 5,5 % et 2,1 %. Montant de TVA détaillé.",
 """<h1>Calcul de la TVA : HT ↔ TTC</h1>
<p class="lead">Saisissez un montant HT ou TTC, l'autre se calcule instantanément.</p>
<div class="card"><label for="t">Taux de TVA</label><select id="t"><option value="20">20 % (taux normal)</option><option value="10">10 % (taux intermédiaire)</option><option value="5.5">5,5 % (taux réduit)</option><option value="2.1">2,1 % (taux particulier)</option></select>
<div class="row"><div><label for="ht">Montant HT (€)</label><input id="ht" type="number" value="100" data-range="0,5000,10" data-suffix="€"></div><div><label for="ttc">Montant TTC (€)</label><input id="ttc" type="number" data-suffix="€"></div></div>
<div class="result" aria-live="polite"><div>Montant de la TVA</div><div class="big" id="tva">–</div><div class="bar" id="bar"></div><div class="kv"><span>Prix HT</span><b id="rht">–</b></div><div class="kv"><span>Prix TTC</span><b id="rttc">–</b></div></div></div>
""" + AD + """
<h2>Les formules de la TVA</h2>
<p><b>HT vers TTC :</b> TTC = HT × (1 + taux). Avec 20 %, on multiplie par 1,2.<br><b>TTC vers HT :</b> HT = TTC ÷ (1 + taux). Avec 20 %, on divise par 1,2.</p>
<h2>Quel taux de TVA appliquer ?</h2>
<p>Le taux normal de 20 % s'applique à la majorité des biens et services. Le taux de 10 % concerne notamment la restauration, les transports et certains travaux de rénovation. Le taux de 5,5 % s'applique aux produits alimentaires, aux livres et aux travaux de rénovation énergétique. Le taux de 2,1 % est réservé à certains médicaments remboursés et à la presse.</p>""",
 faq=[("Comment calculer 20 % de TVA ?","Multipliez le montant HT par 0,2 pour obtenir la TVA, ou par 1,2 pour obtenir directement le prix TTC."),
      ("Pourquoi ne pas retirer 20 % d'un prix TTC ?","Parce que la TVA est calculée sur le prix HT. Pour retrouver le HT, il faut diviser le TTC par 1,2 et non retirer 20 %.")],
 script="""<script>
const $=id=>document.getElementById(id);let src='ht';
function calc(){const t=+$('t').value/100;if(src==='ht'){$('ttc').value=$('ht').value?(+$('ht').value*(1+t)).toFixed(2):''}else{$('ht').value=$('ttc').value?(+$('ttc').value/(1+t)).toFixed(2):''}
const h=+$('ht').value,c=+$('ttc').value;$('tva').textContent=eur2(c-h);$('rht').textContent=eur2(h);$('rttc').textContent=eur2(c);bar('bar',[{l:'Prix HT',v:h,c:'var(--accent)'},{l:'TVA',v:c-h,c:'#c9a227'}])}
$('ht').oninput=()=>{src='ht';calc()};$('ttc').oninput=()=>{src='ttc';calc()};$('t').oninput=calc;calc();
</script>"""))

# ---------- POURCENTAGE ----------
urls.append(page("calcul-pourcentage", "Calcul de pourcentage : augmentation, réduction, évolution",
 "Calculez facilement un pourcentage, une remise, une augmentation ou un taux d'évolution entre deux valeurs. Outil gratuit avec explications.",
 """<h1>Calcul de pourcentage</h1><p class="lead">Quatre calculs courants, résultats instantanés.</p>
<div class="card"><h2 style="margin-top:0">Combien font X % de Y ?</h2><div class="row"><div><label for="a1">Pourcentage (%)</label><input id="a1" type="number" value="15" data-suffix="%"></div><div><label for="a2">Valeur</label><input id="a2" type="number" value="80"></div></div><div class="result"><div class="big" id="r1">–</div></div></div>
<div class="card"><h2 style="margin-top:0">Prix après remise ou augmentation</h2><div class="row"><div><label for="b1">Prix initial</label><input id="b1" type="number" value="50"></div><div><label for="b2">Variation (%, négatif pour une remise)</label><input id="b2" type="number" value="-30" data-range="-90,100,1" data-suffix="%"></div></div><div class="result"><div class="big" id="r2">–</div></div></div>
""" + AD + """
<div class="card"><h2 style="margin-top:0">Taux d'évolution entre deux valeurs</h2><div class="row"><div><label for="c1">Valeur de départ</label><input id="c1" type="number" value="1200"></div><div><label for="c2">Valeur d'arrivée</label><input id="c2" type="number" value="1500"></div></div><div class="result"><div class="big" id="r3">–</div></div></div>
<div class="card"><h2 style="margin-top:0">X représente quel pourcentage de Y ?</h2><div class="row"><div><label for="d1">Partie</label><input id="d1" type="number" value="45"></div><div><label for="d2">Total</label><input id="d2" type="number" value="180"></div></div><div class="result"><div class="big" id="r4">–</div><div class="bar" id="bar"></div></div></div>
<h2>Les formules à retenir</h2><p>X % de Y = Y × X ÷ 100. Taux d'évolution = (arrivée − départ) ÷ départ × 100. Attention : une baisse de 50 % suivie d'une hausse de 50 % ne ramène pas au prix de départ (100 → 50 → 75).</p>""",
 faq=[("Comment calculer une réduction de 30 % ?","Multipliez le prix par 0,7. Par exemple, 50 € avec 30 % de remise donnent 35 €."),
      ("Comment calculer un pourcentage d'augmentation ?","Soustrayez l'ancienne valeur de la nouvelle, divisez par l'ancienne valeur, puis multipliez par 100.")],
 script="""<script>
const $=id=>document.getElementById(id),fr=n=>isFinite(n)?n.toLocaleString('fr-FR',{maximumFractionDigits:2}):'–';
function calc(){$('r1').textContent=fr(+$('a1').value*+$('a2').value/100);$('r2').textContent=fr(+$('b1').value*(1+ +$('b2').value/100));
const e=(+$('c2').value-+$('c1').value)/+$('c1').value*100;$('r3').textContent=(e>0?'+':'')+fr(e)+' %';$('r4').textContent=fr(+$('d1').value/+$('d2').value*100)+' %';bar('bar',[{l:'Partie',v:+$('d1').value,c:'var(--accent)'},{l:'Reste',v:+$('d2').value-+$('d1').value,c:'#b9b3a5'}])}
document.querySelectorAll('input').forEach(i=>i.oninput=calc);calc();
</script>"""))

# ---------- INDEMNITÉ ----------
urls.append(page("indemnite-licenciement", "Indemnité de licenciement et rupture conventionnelle 2026 : calcul",
 "Calculez le montant minimum légal de votre indemnité de licenciement ou de rupture conventionnelle selon votre ancienneté et votre salaire de référence.",
 """<h1>Calcul de l'indemnité de licenciement ou de rupture conventionnelle</h1>
<p class="lead">Montant minimum légal, applicable aussi à la rupture conventionnelle.</p>
<div class="card"><div class="row"><div><label for="sal">Salaire brut mensuel de référence (€)</label><input id="sal" type="number" value="2800" data-range="1000,10000,50" data-suffix="€"></div>
<div><label for="ans">Ancienneté (années)</label><input id="ans" type="number" value="6" data-range="0,40,1" data-suffix="ans"></div><div><label for="mois">+ mois</label><input id="mois" type="number" value="0" min="0" max="11" data-suffix="mois"></div></div>
<div class="result" aria-live="polite"><div>Indemnité légale minimum</div><div class="big" id="ind">–</div><div class="bar" id="bar"></div><p class="note" id="msg"></p></div></div>
""" + AD + """
<h2>Comment est calculée l'indemnité légale ?</h2>
<p>Le salarié doit justifier d'au moins 8 mois d'ancienneté. L'indemnité est égale à 1/4 de mois de salaire par année d'ancienneté jusqu'à 10 ans, puis à 1/3 de mois par année au-delà. Les années incomplètes sont comptées au prorata des mois.</p>
<p>Le salaire de référence est le plus avantageux entre la moyenne des 12 derniers mois et celle des 3 derniers mois. Votre convention collective peut prévoir un montant plus élevé : c'est alors lui qui s'applique. Pour la suite, estimez aussi votre <a href="allocation-chomage.html">allocation chômage</a>.</p>
<p class="note">Estimation du minimum légal hors faute grave ou lourde. Vérifiez votre convention collective.</p>""",
 faq=[("L'indemnité de rupture conventionnelle est-elle imposable ?","Elle est exonérée d'impôt sur le revenu à hauteur du plus élevé de ces montants : l'indemnité légale ou conventionnelle, deux fois votre rémunération brute de l'année précédente, ou la moitié de l'indemnité versée, dans la limite de 6 plafonds annuels de la Sécurité sociale (288 360 € en 2026). Elle est entièrement imposable si vous pouvez déjà toucher une pension de retraite."),
      ("Peut-on négocier plus que le minimum ?","Oui. Dans une rupture conventionnelle, le montant légal est un plancher : rien n'empêche de négocier davantage.")],
 script="""<script>
const $=id=>document.getElementById(id);
function calc(){const s=+$('sal').value,a=+$('ans').value+ +$('mois').value/12;
if(a<8/12){$('ind').textContent=eur(0);$('bar').innerHTML='';$('msg').textContent="Moins de 8 mois d'ancienneté : pas d'indemnité légale.";return}
const i=s*(Math.min(a,10)/4+Math.max(0,a-10)/3);$('ind').textContent=eur(i);bar('bar',[{l:'10 premières années',v:s*Math.min(a,10)/4,c:'var(--accent)'},{l:'Au-delà de 10 ans',v:s*Math.max(0,a-10)/3,c:'#c9a227'}]);$('msg').textContent='Soit '+(i/s).toLocaleString('fr-FR',{maximumFractionDigits:2})+' mois de salaire.'}
['sal','ans','mois'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- ALLOCATION CHÔMAGE (ARE) ----------
# Paramètres vérifiés le 21/12/2026 : service-public F14860 (vérifiée le 23/07/2026) et F2064 (SJR, plafond 16 020 €/mois),
# Unédic (fiche ARE mise à jour le 05/10/2026 ; retenues sociales mise à jour le 13/10/2026), code.travail.gouv.fr
# (rupture conventionnelle, loi n° 2026-470 du 11/06/2026, fins de contrat à compter du 01/09/2026). Pas de revalorisation au 01/07/2026.
ARE_FIXE, ARE_MIN, ARE_PLANCHER, ARE_SEUIL_CSG, ARE_PLAF_SAL = 13.18, 32.13, 92.57, 61, 16020
ARE_DUREE = {"m55":(548,456), "55":(685,624), "57":(822,624)}  # jours max (coef. 0,75) : (cas général, rupture conventionnelle 15 / 20,5 mois)
def are(sal, mois=24, age="m55", rc=False):
    sjr = min(sal, ARE_PLAF_SAL) * 12 / 365
    a = min(max(0.404*sjr + ARE_FIXE, 0.57*sjr, ARE_MIN), 0.75*sjr)
    def nets(a):
        r = min(0.03*sjr, max(0, a - ARE_MIN))
        c = min(0.067*0.9825*a, max(0, a - r - ARE_SEUIL_CSG)) if a >= ARE_SEUIL_CSG else 0
        return a - r - c, r, c
    n, r, c = nets(a)
    cap = ARE_DUREE[age][1 if rc else 0]
    jours = max(182, min(math.ceil(round(mois*365/12)*0.75), cap))
    a2 = max(ARE_PLANCHER, 0.7*a) if (age == "m55" and a > ARE_PLANCHER) else a
    return dict(sjr=sjr, a=a, n=n, r=r, c=c, jours=jours, a2=a2, n2=nets(a2)[0])
ARE_JS = """function are(sal,mois,age,rc){const sjr=Math.min(sal,16020)*12/365;let a=Math.min(Math.max(.404*sjr+13.18,.57*sjr,32.13),.75*sjr);
function nets(a){const r=Math.min(.03*sjr,Math.max(0,a-32.13)),c=a>=61?Math.min(.067*.9825*a,Math.max(0,a-r-61)):0;return[a-r-c,r,c]}
const[n,r,c]=nets(a),cap={m55:[548,456],'55':[685,624],'57':[822,624]}[age][rc?1:0],jours=Math.max(182,Math.min(Math.ceil(Math.round(mois*365/12)*.75),cap));
const a2=(age==='m55'&&a>92.57)?Math.max(92.57,.7*a):a;return{sjr,a,n,r,c,jours,a2,n2:nets(a2)[0]}}"""
_ex = [(s, are(s)) for s in (1500,1800,2000,2200,2500,3000,3500,4000,5000,6000)]
_x2 = are(2000); _x3 = are(3000); _x6 = are(6000)
urls.append(page("allocation-chomage", "Simulateur chômage 2026 : montant et durée de l'allocation ARE",
 "Estimez votre allocation chômage (ARE) : montant brut et net par jour et par mois, durée d'indemnisation selon l'âge, rupture conventionnelle depuis septembre 2026, dégressivité.",
 """<h1>Simulateur d'allocation chômage (ARE)</h1>
<p class="lead">Montant brut et net de votre allocation, par jour et par mois, et durée maximale d'indemnisation, avec les règles en vigueur fin 2026.</p>
<div class="card"><div class="row"><div><label for="sal">Salaire brut mensuel moyen, primes comprises (€)</label><input id="sal" type="number" inputmode="decimal" value="2500" data-range="1000,10000,50" data-suffix="€"></div>
<div><label for="mois">Mois travaillés sur les 24 derniers mois (36 dès 55 ans)</label><input id="mois" type="number" value="24" min="0" max="36" data-range="0,36,1" data-suffix="mois"></div></div>
<div class="row"><div><label for="age">Âge à la fin du contrat</label><select id="age"><option value="m55">Moins de 55 ans</option><option value="55">55 ou 56 ans</option><option value="57">57 ans ou plus</option></select></div>
<div><label for="rup">Motif de fin de contrat</label><select id="rup"><option value="0">Licenciement, fin de CDD ou d'intérim, démission légitime</option><option value="1">Rupture conventionnelle (depuis le 1er septembre 2026)</option></select></div></div>
<div class="result" aria-live="polite"><div>Allocation nette estimée par mois (30 jours)</div><div class="big" id="nm">–</div>
<div class="bar" id="bar"></div>
<div class="kv"><span>Salaire journalier de référence</span><b id="sjr">–</b></div>
<div class="kv"><span>Allocation brute par jour</span><b id="ab">–</b></div>
<div class="kv"><span>Allocation nette par jour</span><b id="an">–</b></div>
<div class="kv"><span>Soit, par rapport à votre salaire net</span><b id="tx">–</b></div>
<div class="kv"><span>Durée maximale d'indemnisation</span><b id="du">–</b></div>
<div class="kv"><span>À partir du 7e mois (dégressivité)</span><b id="dg">–</b></div>
<p class="note" id="msg"></p></div></div>
""" + AD + """
<h2>Comment est calculée l'allocation chômage ?</h2>
<p><b>1. Le salaire journalier de référence (SJR).</b> France Travail additionne les salaires bruts perçus sur les 24 derniers mois (36 mois à partir de 55 ans), primes comprises mais hors indemnités de licenciement, de rupture ou de congés payés, puis divise par le nombre de jours calendaires entre le début du premier contrat et la fin du dernier. Pour une personne qui a travaillé sans interruption, le SJR revient au salaire annuel brut divisé par 365. Les salaires sont retenus dans la limite de 16 020 € par mois.</p>
<p><b>2. L'allocation brute par jour.</b> On retient le plus élevé des deux calculs : 40,4 % du SJR + 13,18 €, ou 57 % du SJR. Le résultat ne peut pas être inférieur à 32,13 € par jour, ni dépasser 75 % du SJR. Ces montants n'ont pas été revalorisés au 1er juillet 2026.</p>
<p><b>3. Les retenues.</b> Une cotisation de retraite complémentaire de 3 % du SJR est prélevée, sans faire descendre l'allocation sous 32,13 €. La CSG (6,2 %) et la CRDS (0,5 %) s'appliquent sur 98,25 % de l'allocation lorsqu'elle atteint 61 € par jour, sans pouvoir la faire passer sous ce seuil. Les personnes dont le revenu fiscal de référence est faible paient une CSG réduite ou nulle : le simulateur retient le taux plein.</p>
<h2>Exemples de montants</h2>
<p>Allocation estimée pour une personne de moins de 55 ans ayant travaillé 24 mois sans interruption (taux plein de CSG) :</p>
<div class="tablewrap"><table><thead><tr><th>Salaire brut mensuel</th><th>ARE brute / jour</th><th>ARE nette / mois</th><th>Dès le 7e mois</th></tr></thead><tbody>""" + "".join(
 f'<tr><td>{fr(s)} €</td><td>{fr(x["a"],2)} €</td><td>{fr(x["n"]*30)} €</td><td>{fr(x["n2"]*30) + " €" if x["a2"]<x["a"] else "inchangé"}</td></tr>' for s,x in _ex) + """</tbody></table></div>
<h2>Combien de temps dure le chômage ?</h2>
<p>Il faut avoir travaillé au moins 6 mois (130 jours ou 910 heures) sur les 24 derniers mois, ou 36 mois à partir de 55 ans. La durée d'indemnisation est égale au nombre de jours calendaires travaillés sur cette période, multiplié par 0,75, avec un minimum de 182 jours et un maximum qui dépend de l'âge :</p>
<div class="tablewrap"><table><thead><tr><th>Âge à la fin du contrat</th><th>Cas général</th><th>Rupture conventionnelle (depuis le 01/09/2026)</th></tr></thead><tbody>
<tr><td>Moins de 55 ans</td><td>18 mois (548 jours)</td><td>15 mois</td></tr>
<tr><td>55 ou 56 ans</td><td>22,5 mois (685 jours)</td><td>20,5 mois</td></tr>
<tr><td>57 ans et plus</td><td>27 mois (822 jours)</td><td>20,5 mois</td></tr></tbody></table></div>
<p>Durées valables en métropole. Pour les ruptures conventionnelles signées depuis le 1er septembre 2026, la loi du 11 juin 2026 a raccourci la durée maximale ; les autres motifs de fin de contrat ne sont pas concernés. Si vous envisagez une rupture conventionnelle, calculez aussi votre <a href="indemnite-licenciement.html">indemnité minimum</a> et lisez notre <a href="guide-rupture-conventionnelle.html">guide de la rupture conventionnelle</a>.</p>
<h2>La dégressivité à partir du 7e mois</h2>
<p>Pour les allocataires de moins de 55 ans à la fin de leur contrat, une allocation supérieure à 92,57 € brut par jour baisse de 30 % à partir du 7e mois d'indemnisation, sans pouvoir descendre sous 92,57 € par jour. Cela concerne, en pratique, les anciens salaires d'environ 4 940 € brut par mois et plus.</p>
<p class="note">Estimation indicative pour une personne ayant travaillé de façon continue, en métropole. Ne sont pas pris en compte : le délai d'attente de 7 jours, les différés liés aux congés payés et aux indemnités supra-légales, le cumul avec une activité reprise, la retenue Alsace-Moselle et les exonérations de CSG liées au revenu fiscal. Seul France Travail calcule vos droits définitifs.</p>""",
 faq=[("Combien touche-t-on au chômage avec 2 000 € brut ?",f"Avec 2 000 € brut par mois pendant 24 mois, le salaire journalier de référence est d'environ {fr(_x2['sjr'],2)} €. L'allocation brute est de {fr(_x2['a'],2)} € par jour, soit environ {fr(_x2['n']*30)} € net pour un mois de 30 jours."),
      ("Combien touche-t-on au chômage avec 3 000 € brut ?",f"Environ {fr(_x3['a'],2)} € brut par jour, soit à peu près {fr(_x3['n']*30)} € net par mois de 30 jours, ce qui représente 57 % du salaire journalier de référence."),
      ("Quelle durée de chômage après une rupture conventionnelle ?","Pour une rupture conventionnelle dont le contrat prend fin à compter du 1er septembre 2026, la durée maximale est de 15 mois avant 55 ans et de 20,5 mois à partir de 55 ans, contre 18, 22,5 et 27 mois pour un licenciement ou une fin de CDD."),
      ("Le chômage est-il versé dès le premier jour ?","Non. Un délai d'attente de 7 jours s'applique, sauf s'il a déjà été appliqué dans les 12 derniers mois. S'y ajoutent un différé correspondant aux congés payés non pris et, si vous avez touché plus que l'indemnité légale, un différé spécifique pouvant aller jusqu'à 150 jours."),
      ("L'allocation chômage baisse-t-elle avec le temps ?",f"Seulement pour les allocataires de moins de 55 ans dont l'allocation dépasse 92,57 € brut par jour : elle baisse alors de 30 % à partir du 7e mois, sans descendre sous ce plancher. Avec 6 000 € brut par mois, elle passe ainsi d'environ {fr(_x6['a'],2)} € à {fr(_x6['a2'],2)} € brut par jour."),
      ("L'allocation chômage est-elle imposable ?","Oui. L'ARE est soumise à l'impôt sur le revenu et au prélèvement à la source, en plus des retenues sociales (retraite complémentaire, CSG et CRDS). Notre simulateur d'impôt sur le revenu permet d'en estimer l'effet sur une année complète.")],
 script="""<script>
const $=id=>document.getElementById(id);""" + COTIS_JS + ARE_JS + """
function calc(){const sal=Math.max(0,+$('sal').value||0),age=$('age').value,rc=$('rup').value==='1',lim=age==='m55'?24:36;let mo=Math.max(0,+$('mois').value||0);if(mo>lim)mo=lim;
const x=are(sal,mo,age,rc),e2=n=>eur2(n);
if(mo<6){$('nm').textContent=eur(0);$('bar').innerHTML='';['sjr','ab','an','tx','du','dg'].forEach(i=>$(i).textContent='–');$('msg').textContent="Il faut avoir travaillé au moins 6 mois (130 jours ou 910 heures) sur la période de référence pour ouvrir des droits.";return}
$('nm').textContent=eur(x.n*30);$('sjr').textContent=e2(x.sjr);$('ab').textContent=e2(x.a);$('an').textContent=e2(x.n);
const sn=sal-cotis(sal,'nc');$('tx').textContent=sn>0?Math.round(x.n*30/sn*100)+' %':'–';
const mm=(x.jours*12/365).toLocaleString('fr-FR',{maximumFractionDigits:1});$('du').textContent=x.jours+' jours (≈ '+mm+' mois)';
$('dg').textContent=x.a2<x.a?eur(x.n2*30)+' net / mois':'pas de baisse';
bar('bar',[{l:'Allocation nette',v:x.n*30,c:'var(--accent)'},{l:'Retraite complémentaire',v:x.r*30,c:'#c9a227'},{l:'CSG et CRDS',v:x.c*30,c:'#b9b3a5'}]);
$('msg').textContent=(+$('mois').value>lim?'Avant 55 ans, seuls les 24 derniers mois comptent. ':'')+(rc?'Rupture conventionnelle : durée maximale réduite pour les fins de contrat depuis le 1er septembre 2026. ':'')+(sal>16020?'Salaire retenu dans la limite de 16 020 € par mois. ':'')+'Durée calculée sur des mois travaillés en continu.'}
['sal','mois','age','rup'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))


# ---------- HEURES SUPPLÉMENTAIRES ----------
# Vérifié le 28/12/2026 : service-public F2391 (vérifiée le 11/12/2026) : majoration 25 % (36e à 43e heure) puis 50 %, accord >= 10 %,
# réduction des cotisations salariales d'assurance vieillesse dans la limite de 11,31 %, exonération d'impôt de 7 500 € par an, contingent 220 h.
# impots.gouv (simulateur 2027, revenus 2026) : plafond de 7 500 € net imposable pour 2026, commun avec la monétisation des RTT, montant retenu dans le RFR ;
# brochure IR 2026 : 7 500 € net imposable = 8 037 € brut. BOSS : CSG-CRDS dues, CSG intégralement non déductible sur les heures exonérées.
HS_RED, HS_PLAF_IR = 0.1131, 7500
def vieil(b):
    """Cotisations salariales d'assurance vieillesse (base + Agirc-Arrco, CEG, CET) pour un brut mensuel b."""
    t1 = min(b, PMSS); t2 = min(max(b - PMSS, 0), 7*PMSS)
    v = 0.069*t1 + 0.004*b + (0.0315 + 0.0086)*t1 + (0.0864 + 0.0108)*t2
    return v + (0.0014*(t1 + t2) if b > PMSS else 0)
def csgf(b): return 0.097 * (0.9825*min(b, 4*PMSS) + max(b - 4*PMSS, 0))
def hs(brut, h, maj="legal", st="nc"):
    th = brut / 151.67; hm = h * 52 / 12
    if maj == "legal": hb = th * (1.25*min(h, 8) + 1.5*max(h - 8, 0)) * 52 / 12
    else: hb = th * (1 + int(maj)/100) * hm
    dc = cotis(brut + hb, st) - cotis(brut, st); dcsg = csgf(brut + hb) - csgf(brut)
    red = min(HS_RED*hb, vieil(brut + hb) - vieil(brut))
    autres = dc - dcsg - red
    n = hb - autres - dcsg
    imp = hb - autres - dcsg*0.068/0.097  # net imposable des heures sup (CSG déductible 6,8 % retirée)
    return dict(th=th, hm=hm, hb=hb, red=red, csg=dcsg, autres=autres, n=n, imp=imp, exo=min(imp*12, HS_PLAF_IR))
HS_JS = """function vieil(b){const t1=Math.min(b,P),t2=Math.min(Math.max(b-P,0),7*P);let v=.069*t1+.004*b+.0401*t1+.0972*t2;return v+(b>P?.0014*(t1+t2):0)}
function csgf(b){return .097*(.9825*Math.min(b,4*P)+Math.max(b-4*P,0))}
function hs(brut,h,maj,st){const th=brut/151.67,hm=h*52/12;const hb=maj==='legal'?th*(1.25*Math.min(h,8)+1.5*Math.max(h-8,0))*52/12:th*(1+maj/100)*hm;
const dc=cotis(brut+hb,st)-cotis(brut,st),dcsg=csgf(brut+hb)-csgf(brut),red=Math.min(.1131*hb,vieil(brut+hb)-vieil(brut)),autres=dc-dcsg-red,n=hb-autres-dcsg,imp=hb-autres-dcsg*.068/.097;
return{th,hm,hb,red,csg:dcsg,autres,n,imp,exo:Math.min(imp*12,7500)}}"""
_hsx = [(SMIC if b=="smic" else b, hs(SMIC if b=="smic" else b, 4)) for b in ("smic",2000,2200,2500,3000,3500,4000,5000)]
_hsh = [(h, hs(2500, h)) for h in (1,2,3,4,5,8,10,13)]
_h1 = hs(2000, 4); _h2 = hs(2500, 4); _h3 = hs(2500, 10); _h4 = hs(SMIC, 1)
urls.append(page("heures-supplementaires", "Calcul heures supplémentaires 2026 : majoration et salaire net",
 "Calculez le montant brut et net de vos heures supplémentaires : majoration de 25 % et 50 %, réduction de cotisations de 11,31 %, exonération d'impôt jusqu'à 7 500 € par an.",
 """<h1>Calcul des heures supplémentaires</h1>
<p class="lead">Combien vous rapportent vos heures au-delà de 35 h ? Montant brut majoré, net après la réduction de cotisations, et part exonérée d'impôt sur le revenu.</p>
<div class="card"><div class="row"><div><label for="sal">Salaire brut mensuel pour 35 h (€)</label><input id="sal" type="number" inputmode="decimal" value="2200" data-range="1500,8000,50" data-suffix="€"></div>
<div><label for="h">Heures supplémentaires par semaine</label><input id="h" type="number" inputmode="decimal" value="4" min="0" max="13" step="0.5" data-range="0,13,0.5" data-suffix="h"></div></div>
<div class="row"><div><label for="maj">Taux de majoration</label><select id="maj"><option value="legal">Légal : 25 %, puis 50 % dès 44 h</option><option value="25">25 % pour toutes les heures</option><option value="10">10 % (accord d'entreprise ou de branche)</option></select></div>
<div><label for="st">Statut</label><select id="st"><option value="nc">Salarié non-cadre (privé)</option><option value="c">Salarié cadre (privé)</option></select></div></div>
<div class="row"><div><label for="pas">Votre taux de prélèvement à la source (%)</label><input id="pas" type="number" inputmode="decimal" value="0" min="0" max="45" step="0.1" data-range="0,20,0.1" data-suffix="%"></div><div></div></div>
<div class="result" aria-live="polite"><div>Gain net des heures supplémentaires par mois</div><div class="big" id="gn">–</div>
<div class="bar" id="bar"></div>
<div class="kv"><span>Taux horaire brut de base</span><b id="th">–</b></div>
<div class="kv"><span>Heures supplémentaires par mois</span><b id="hm">–</b></div>
<div class="kv"><span>Montant brut majoré par mois</span><b id="hb">–</b></div>
<div class="kv"><span>Réduction de cotisations (11,31 % max)</span><b id="red">–</b></div>
<div class="kv"><span>Gain net par heure supplémentaire</span><b id="nh">–</b></div>
<div class="kv"><span>Gain net sur un an</span><b id="na">–</b></div>
<div class="kv"><span>Part exonérée d'impôt sur le revenu (par an)</span><b id="exo">–</b></div>
<div class="kv"><span>Prélèvement à la source évité (par mois)</span><b id="pe">–</b></div>
<p class="note" id="msg"></p></div></div>
""" + AD + """
<h2>Comment sont payées les heures supplémentaires ?</h2>
<p>Toute heure travaillée au-delà de 35 heures par semaine, à la demande ou avec l'accord de l'employeur, est une heure supplémentaire. Elle est payée au taux horaire de base, augmenté d'une majoration. Sans accord collectif, la majoration est de <b>25 % pour les 8 premières heures</b> (de la 36e à la 43e heure) et de <b>50 % à partir de la 44e heure</b>. Un accord d'entreprise ou, à défaut, de branche peut fixer un autre taux, sans descendre sous 10 %. Les heures peuvent aussi être compensées, en tout ou partie, par un repos équivalent.</p>
<p>Le taux horaire de base se calcule en divisant le salaire mensuel brut par 151,67 heures (35 h × 52 semaines ÷ 12 mois). Le simulateur lisse de la même façon vos heures supplémentaires régulières : 4 heures par semaine représentent 17,33 heures par mois.</p>
<h2>Pourquoi le net est plus avantageux que sur un salaire normal</h2>
<p><b>Moins de cotisations.</b> Les cotisations salariales d'assurance vieillesse dues sur les heures supplémentaires sont réduites, dans la limite de 11,31 % de leur montant. Pour un salaire sous le plafond de la Sécurité sociale (""" + fr(PMSS) + """ € par mois en 2026), la réduction efface toute la cotisation vieillesse, base et complémentaire : il ne reste que la CSG et la CRDS (9,70 % sur 98,25 % du montant). Une heure supplémentaire perd ainsi environ 9,5 % entre le brut et le net, contre environ 21 % pour une heure normale.</p>
<p><b>Pas d'impôt jusqu'à 7 500 € par an.</b> La rémunération des heures supplémentaires est exonérée d'impôt sur le revenu dans la limite de 7 500 € de net imposable par an (environ 8 037 € brut), plafond commun avec la monétisation des jours de RTT. Elle ne subit donc pas de prélèvement à la source. Elle reste toutefois comptée dans le revenu fiscal de référence, qui sert par exemple au calcul de certaines aides. Au-delà de 7 500 €, la part qui dépasse est imposable normalement.</p>
<h2>Exemples : 4 heures supplémentaires par semaine</h2>
<p>Gain pour un salarié non-cadre à 39 heures par semaine (35 h + 4 h majorées à 25 %) :</p>
<div class="tablewrap"><table><thead><tr><th>Salaire brut (35 h)</th><th>Heures sup brutes / mois</th><th>Net / mois</th><th>Net / an</th></tr></thead><tbody>""" + "".join(
 f'<tr><td>{fr(b,2) if b==SMIC else fr(b)} €{" (SMIC)" if b==SMIC else ""}</td><td>{fr(x["hb"])} €</td><td>{fr(x["n"])} €</td><td>{fr(x["n"]*12)} €</td></tr>' for b,x in _hsx) + """</tbody></table></div>
<h2>Selon le nombre d'heures, pour 2 500 € brut</h2>
<div class="tablewrap"><table><thead><tr><th>Heures sup / semaine</th><th>Durée totale</th><th>Brut majoré / mois</th><th>Net / mois</th></tr></thead><tbody>""" + "".join(
 f'<tr><td>{h} h</td><td>{35+h} h</td><td>{fr(x["hb"])} €</td><td>{fr(x["n"])} €</td></tr>' for h,x in _hsh) + """</tbody></table></div>
<p>À partir de la 44e heure, chaque heure est majorée de 50 %, d'où la hausse plus rapide au-delà de 8 heures. La durée de travail ne peut pas dépasser 48 heures sur une semaine, ni 44 heures en moyenne sur 12 semaines consécutives, sauf dérogation.</p>
<h2>Contingent annuel et repos compensateur</h2>
<p>Sans accord collectif, le contingent est de 220 heures supplémentaires par an et par salarié. Les heures faites au-delà ouvrent droit, en plus de la majoration, à une contrepartie obligatoire en repos. Sur 47 semaines travaillées (congés déduits), 4 heures par semaine représentent environ 190 heures ; à partir de 5 heures par semaine, on dépasse le contingent.</p>
<p>Pour convertir votre salaire de base, utilisez le <a href="salaire-brut-net.html">calculateur brut en net</a> ou les pages par taux horaire, comme <a href=\"""" + h_slug(15) + """.html">15 € brut de l'heure en net</a>. Pour l'effet sur votre impôt annuel, voyez le <a href="impot-sur-le-revenu.html">simulateur d'impôt sur le revenu</a> et le <a href="guide-prelevement-a-la-source.html">guide du prélèvement à la source</a>.</p>
<p class="note">Estimation indicative pour un salarié à temps plein du secteur privé (régime général, taux de cotisations 2026, heures supplémentaires régulières lissées sur 52 semaines). Non pris en compte : heures complémentaires des temps partiels, forfaits jours, conventions collectives particulières, mutuelle. Votre bulletin de paie fait foi.</p>""",
 faq=[("Combien rapportent 4 heures supplémentaires par semaine ?",f"Avec 2 000 € brut par mois pour 35 h, 4 heures supplémentaires par semaine (majorées de 25 %) représentent environ {fr(_h1['hb'])} € brut et {fr(_h1['n'])} € net par mois. Avec 2 500 € brut : environ {fr(_h2['hb'])} € brut et {fr(_h2['n'])} € net par mois, sans impôt sur le revenu."),
      ("Comment calculer une heure supplémentaire majorée à 25 % ?",f"Divisez votre salaire brut mensuel par 151,67 pour obtenir le taux horaire, puis multipliez par 1,25. Au SMIC ({fr(SMIC_H,2)} € de l'heure), une heure supplémentaire vaut {fr(SMIC_H*1.25,2)} € brut, soit environ {fr(_h4['n']/_h4['hm'],2)} € net après la réduction de cotisations."),
      ("Les heures supplémentaires sont-elles imposables ?","Non, dans la limite de 7 500 € de net imposable par an (environ 8 037 € brut). Elles ne subissent donc pas de prélèvement à la source jusqu'à ce plafond. Elles restent soumises à la CSG et à la CRDS et sont comptées dans le revenu fiscal de référence. La part au-delà de 7 500 € est imposée normalement."),
      ("Les heures supplémentaires sont-elles majorées à 50 % ?",f"Oui, à partir de la 44e heure de la semaine (au-delà de 8 heures supplémentaires), en l'absence d'accord collectif. Avec 2 500 € brut et 10 heures supplémentaires par semaine, le gain atteint environ {fr(_h3['n'])} € net par mois."),
      ("Un accord peut-il réduire la majoration ?","Oui. Un accord d'entreprise ou d'établissement, ou à défaut un accord de branche, peut prévoir un taux de majoration différent, qui ne peut pas être inférieur à 10 %. Le simulateur permet de choisir ce taux."),
      ("Les heures supplémentaires comptent-elles pour la retraite ?","Oui. La réduction de cotisations est une prise en charge : vos droits à la retraite de base et complémentaire sont calculés sur le montant total, heures supplémentaires comprises.")],
 script="""<script>
const $=id=>document.getElementById(id);""" + COTIS_JS + HS_JS + """
function calc(){const sal=Math.max(0,+$('sal').value||0);let h=Math.max(0,+$('h').value||0);const hc=Math.min(h,13),maj=$('maj').value,st=$('st').value,pas=Math.max(0,+$('pas').value||0);
if(!sal||!hc){$('gn').textContent=eur(0);$('bar').innerHTML='';['th','hm','hb','red','nh','na','exo','pe'].forEach(i=>$(i).textContent='–');$('msg').textContent=sal?'Indiquez le nombre d\\u2019heures faites au-delà de 35 h par semaine.':'Indiquez votre salaire brut mensuel.';return}
const x=hs(sal,hc,maj,st);
$('gn').textContent=eur(x.n);$('th').textContent=eur2(x.th);$('hm').textContent=x.hm.toLocaleString('fr-FR',{maximumFractionDigits:2})+' h';$('hb').textContent=eur(x.hb);
$('red').textContent=eur(x.red);$('nh').textContent=eur2(x.n/x.hm);$('na').textContent=eur(x.n*12);$('exo').textContent=eur(x.exo);
const imp=x.imp*12,exc=Math.max(0,imp-7500);$('pe').textContent=eur2(x.exo/12*pas/100);
bar('bar',[{l:'Gain net',v:x.n,c:'var(--accent)'},{l:'CSG et CRDS',v:x.csg,c:'#b9b3a5'},{l:'Autres cotisations',v:x.autres,c:'#c9a227'}]);
let m=[];if(h>13)m.push('La durée maximale est de 48 h par semaine : calcul limité à 13 heures supplémentaires.');
if(hc*47>220)m.push('Sur une année (47 semaines travaillées), ce rythme dépasse le contingent légal de 220 heures (sauf accord) : les heures au-delà ouvrent droit à un repos obligatoire.');
if(exc>0)m.push('Le net imposable de vos heures sup (≈ '+eur(imp)+' par an) dépasse le plafond de 7 500 € : '+eur(exc)+' seront imposables.');
if(sal+x.hb>4005)m.push('Au-delà du plafond de la Sécurité sociale (4 005 € par mois), les cotisations vieillesse dues sont plus faibles : la réduction est limitée à leur montant réel, sous le maximum de 11,31 %.');
$('msg').textContent=m.join(' ')||'Heures régulières lissées sur l\\u2019année (52 semaines).'}
['sal','h','maj','st','pas'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- IMPÔT SUR LE REVENU ----------
# Barème 2026 sur les revenus 2025 (loi de finances pour 2026), vérifié le 16/11/2026 sur service-public.gouv.fr
# F1419 (tranches), F2705 et F34328 (plafonnement QF, décote, seuil de recouvrement), F1989 (abattement 10 %).
IR_TR = [(11600,0.0),(29579,0.11),(84577,0.30),(181917,0.41),(None,0.45)]
IR_QF, IR_QF_ISOLE = 1807, 4262          # avantage max par demi-part ; 2 premières demi-parts d'un parent isolé
IR_DEC = {1:(1982,897), 2:(3277,1483)}  # seuil d'impôt brut, montant de la décote ; taux 45,25 %
ABAT_MIN, ABAT_MAX = 509, 14555
def ir_bareme(r, parts):
    q = r/parts; t = 0; lo = 0
    for hi, tx in IR_TR:
        if hi is None or q > lo: t += (min(q, hi) - lo if hi else q - lo) * tx if q > lo else 0
        if hi is None or q <= hi: break
        lo = hi
    return t*parts
def ir_parts(couple, enf, isole):
    p = (2 if couple else 1) + 0.5*min(enf,2) + max(enf-2,0)
    if isole and not couple and enf > 0: p += 0.5
    return p
def abat(sal): return min(sal, max(ABAT_MIN, min(ABAT_MAX, 0.1*sal))) if sal > 0 else 0
def impot(sal1, sal2=0, autres=0, couple=False, enf=0, isole=False):
    r = max(0, sal1 - abat(sal1) + (sal2 - abat(sal2) if couple else 0) + autres)
    base = 2 if couple else 1; parts = ir_parts(couple, enf, isole)
    h = round((parts - base)*2)
    plaf = (IR_QF_ISOLE + max(h-2,0)*IR_QF) if (isole and not couple and enf>0) else h*IR_QF
    brut = max(ir_bareme(r, parts), ir_bareme(r, base) - plaf)
    seuil, dmax = IR_DEC[base]
    dec = max(0, dmax - 0.4525*brut) if brut < seuil else 0
    net = max(0, brut - dec)
    if net < 61: net = 0
    return round(net), r, parts
IR_JS = """const TR=[[11600,0],[29579,.11],[84577,.30],[181917,.41],[Infinity,.45]];
function bar_(r,p){const q=r/p;let t=0,lo=0;for(const[hi,tx]of TR){if(q>lo)t+=(Math.min(q,hi)-lo)*tx;if(q<=hi)break;lo=hi}return t*p}
function abat(s){return s>0?Math.min(s,Math.max(509,Math.min(14555,.1*s))):0}
function impot(s1,s2,au,cpl,enf,iso){const r=Math.max(0,s1-abat(s1)+(cpl?s2-abat(s2):0)+au),base=cpl?2:1;
let p=base+.5*Math.min(enf,2)+Math.max(enf-2,0);const pi=iso&&!cpl&&enf>0;if(pi)p+=.5;const h=Math.round((p-base)*2);
const plaf=pi?4262+Math.max(h-2,0)*1807:h*1807,sans=bar_(r,p),brut=Math.max(sans,bar_(r,base)-plaf);
const[seuil,dm]=cpl?[3277,1483]:[1982,897],dec=brut<seuil?Math.max(0,dm-.4525*brut):0;let net=Math.max(0,brut-dec);const nonrec=net>0&&net<61;if(nonrec)net=0;
let tmi=0;for(const[hi,tx]of TR){tmi=tx;if(r/p<=hi)break}
return{r,p,brut,dec:Math.min(dec,brut),net:Math.round(net),plafonne:brut>sans+0.5,tmi,nonrec}}"""
_e1 = impot(30000); _e2 = impot(30000,30000,0,True,2); _e3 = impot(40000)
urls.append(page("impot-sur-le-revenu", "Calcul impôt sur le revenu 2026 : simulateur gratuit (revenus 2025)",
 "Estimez votre impôt sur le revenu 2026 sur les revenus 2025 : barème officiel, parts fiscales, plafonnement du quotient familial, décote, taux moyen et taux marginal.",
 """<h1>Calcul de l'impôt sur le revenu 2026</h1>
<p class="lead">Simulation de l'impôt payé en 2026 sur les revenus de 2025, avec le barème de la loi de finances pour 2026.</p>
<div class="card"><div class="row">
<div><label for="sit">Situation</label><select id="sit"><option value="1">Célibataire, divorcé(e) ou veuf(ve)</option><option value="2">Marié(e) ou pacsé(e)</option></select></div>
<div><label for="enf">Enfants à charge</label><input id="enf" type="number" value="0" min="0" max="10" data-range="0,6,1" data-suffix="enf."></div></div>
<div class="row"><div><label for="s1">Salaires nets imposables 2025, déclarant 1 (€ / an)</label><input id="s1" type="number" inputmode="decimal" value="30000" data-range="0,150000,500" data-suffix="€"></div>
<div id="w2"><label for="s2">Salaires nets imposables 2025, déclarant 2 (€ / an)</label><input id="s2" type="number" inputmode="decimal" value="0" data-range="0,150000,500" data-suffix="€"></div></div>
<div class="row"><div><label for="au">Autres revenus imposables, après abattements (€ / an)</label><input id="au" type="number" value="0" data-suffix="€"></div>
<div id="wiso"><label for="iso">Vous vivez seul(e) avec vos enfants (case T)</label><select id="iso"><option value="0">Non</option><option value="1">Oui, parent isolé</option></select></div></div>
<div class="result" aria-live="polite"><div>Impôt sur le revenu 2026</div><div class="big" id="ir">–</div>
<div class="bar" id="bar"></div>
<div class="kv"><span>Revenu net imposable</span><b id="rni">–</b></div>
<div class="kv"><span>Nombre de parts</span><b id="np">–</b></div>
<div class="kv"><span>Impôt brut (après plafonnement)</span><b id="ib">–</b></div>
<div class="kv"><span>Décote</span><b id="dc">–</b></div>
<div class="kv"><span>Taux moyen d'imposition</span><b id="tm">–</b></div>
<div class="kv"><span>Taux marginal (tranche)</span><b id="tmi">–</b></div>
<p class="note" id="msg"></p></div></div>
""" + AD + """
<h2>Le barème 2026 de l'impôt sur le revenu</h2>
<p>Le barème appliqué aux revenus de 2025, fixé par la loi de finances pour 2026, s'applique au revenu imposable divisé par le nombre de parts (le quotient familial) :</p>
<div class="tablewrap"><table><thead><tr><th>Revenu imposable par part</th><th>Taux</th></tr></thead><tbody>
<tr><td>Jusqu'à 11 600 €</td><td>0 %</td></tr><tr><td>De 11 601 € à 29 579 €</td><td>11 %</td></tr><tr><td>De 29 580 € à 84 577 €</td><td>30 %</td></tr><tr><td>De 84 578 € à 181 917 €</td><td>41 %</td></tr><tr><td>Plus de 181 917 €</td><td>45 %</td></tr></tbody></table></div>
<p>Chaque taux ne s'applique qu'à la fraction du revenu comprise dans sa tranche : passer dans la tranche à 30 % n'augmente pas l'impôt sur tout votre revenu. Le résultat est ensuite multiplié par le nombre de parts.</p>
<h2>Comment est calculé votre impôt ?</h2>
<p><b>1. Le revenu net imposable.</b> Vos salaires nets imposables (le cumul « net imposable » de votre fiche de paie de décembre) sont diminués de l'abattement forfaitaire de 10 % pour frais professionnels, d'au moins 509 € et d'au plus 14 555 € par personne. Pour passer de votre salaire brut au net, utilisez notre <a href="salaire-brut-net.html">convertisseur brut en net</a>.</p>
<p><b>2. Le nombre de parts.</b> Une personne seule a 1 part, un couple marié ou pacsé 2 parts. Les deux premiers enfants donnent chacun une demi-part, puis chaque enfant à partir du troisième une part entière. Un parent qui vit seul avec ses enfants (case T) a une demi-part de plus.</p>
<p><b>3. Le plafonnement du quotient familial.</b> L'économie d'impôt apportée par chaque demi-part supplémentaire est limitée à 1 807 €. Pour un parent isolé, les deux premières demi-parts liées au premier enfant sont plafonnées ensemble à 4 262 €.</p>
<p><b>4. La décote.</b> Si votre impôt brut ne dépasse pas 1 982 € (personne seule) ou 3 277 € (couple), il est diminué d'une décote égale à 897 € (ou 1 483 € pour un couple) moins 45,25 % de l'impôt brut. Enfin, un impôt inférieur à 61 € n'est pas mis en recouvrement.</p>
<p class="note">Estimation indicative. Ne sont pas pris en compte : les réductions et crédits d'impôt (emploi à domicile, garde d'enfants, dons…), les frais réels, les abattements pour personnes âgées ou invalides, les demi-parts spéciales (invalidité, ancien combattant), la garde alternée, les revenus soumis au prélèvement forfaitaire unique et la contribution exceptionnelle sur les hauts revenus.</p>""",
 faq=[("Combien d'impôt pour 30 000 € de salaire ?",f"Pour une personne seule sans enfant avec 30 000 € de salaires nets imposables en 2025, le revenu imposable est de {fr(_e1[1])} € après l'abattement de 10 %. L'impôt 2026 est d'environ {fr(_e1[0])} €, décote comprise."),
      ("Combien paie un couple avec deux enfants ?",f"Un couple marié ou pacsé avec deux enfants et 60 000 € de salaires nets imposables (30 000 € chacun) a 3 parts et un revenu imposable de {fr(_e2[1])} €. Son impôt 2026 est d'environ {fr(_e2[0])} €."),
      ("Quelle est la différence entre taux marginal et taux moyen ?",f"Le taux marginal est celui de la tranche la plus haute atteinte par votre quotient familial : il s'applique au dernier euro gagné. Le taux moyen rapporte l'impôt à votre revenu imposable. Avec 40 000 € de salaires, une personne seule est dans la tranche à 30 % mais son taux moyen n'est que d'environ {fr(_e3[0]/_e3[1]*100,1)} %."),
      ("À partir de quel revenu paie-t-on l'impôt ?","Pour une personne seule sans enfant, grâce à la décote et au seuil de recouvrement de 61 €, l'impôt devient payable à partir d'environ 17 600 € de revenu net imposable, soit environ 19 560 € de salaires nets imposables."),
      ("Ce montant correspond-il à mon prélèvement à la source ?","Le prélèvement à la source est un acompte calculé avec un taux fixé d'après votre dernière déclaration. L'impôt réel est calculé au printemps lors de votre déclaration : la différence est remboursée ou prélevée à la fin de l'été.")],
 script="""<script>
const $=id=>document.getElementById(id);""" + IR_JS + """
function calc(){const cpl=$('sit').value==='2',enf=Math.max(0,Math.round(+$('enf').value||0));$('w2').style.display=cpl?'':'none';$('wiso').style.display=(!cpl&&enf>0)?'':'none';
const x=impot(+$('s1').value||0,+$('s2').value||0,+$('au').value||0,cpl,enf,$('iso').value==='1');
$('ir').textContent=eur(x.net);$('rni').textContent=eur(x.r);$('np').textContent=x.p.toLocaleString('fr-FR');$('ib').textContent=eur(x.brut);$('dc').textContent=x.dec>0?'− '+eur(x.dec):'aucune';
$('tm').textContent=(x.r?x.net/x.r*100:0).toLocaleString('fr-FR',{maximumFractionDigits:1})+' %';$('tmi').textContent=Math.round(x.tmi*100)+' %';
bar('bar',[{l:'Revenu après impôt',v:x.r-x.net,c:'var(--accent)'},{l:'Impôt',v:x.net,c:'#c9a227'}]);
$('msg').textContent=x.nonrec?"Impôt inférieur à 61 € : il n'est pas mis en recouvrement.":(x.plafonne?"Le plafonnement du quotient familial s'applique : l'avantage lié à vos parts supplémentaires est limité.":'')}
['sit','enf','s1','s2','au','iso'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))

# ---------- DATES ----------
urls.append(page("jours-entre-deux-dates", "Nombre de jours entre deux dates : calculateur gratuit",
 "Calculez le nombre de jours, de semaines et de jours ouvrés entre deux dates, ou ajoutez des jours à une date. Outil gratuit et instantané.",
 """<h1>Nombre de jours entre deux dates</h1><p class="lead">Jours calendaires, semaines et jours ouvrés (hors week-ends).</p>
<div class="card"><div class="row"><div><label for="d1">Date de début</label><input id="d1" type="date"></div><div><label for="d2">Date de fin</label><input id="d2" type="date"></div></div>
<div class="result" aria-live="polite"><div>Écart</div><div class="big" id="j">–</div>
<div class="bar" id="bar"></div><div class="kv"><span>En semaines</span><b id="s">–</b></div><div class="kv"><span>Jours ouvrés (lundi au vendredi)</span><b id="o">–</b></div></div></div>
""" + AD + """
<div class="card"><h2 style="margin-top:0">Ajouter ou retirer des jours</h2><div class="row"><div><label for="b">Date</label><input id="b" type="date"></div><div><label for="n">Nombre de jours (négatif pour retirer)</label><input id="n" type="number" value="90" data-suffix="jours"></div></div>
<div class="result"><div class="big" id="res">–</div></div></div>
<p class="note">Les jours fériés ne sont pas déduits ici. Pour un décompte précis, utilisez notre <a href="jours-ouvres.html">calculateur de jours ouvrés avec jours fériés</a>.</p>
<h2>Jours calendaires, ouvrables ou ouvrés ?</h2>
<p>Les <b>jours calendaires</b> sont tous les jours du calendrier, week-ends et jours fériés compris. Un délai de 15 jours calendaires qui commence le 1er du mois se termine donc le 15, quel que soit le nombre de week-ends. Les <b>jours ouvrables</b> vont du lundi au samedi, hors jours fériés, et les <b>jours ouvrés</b> sont les jours travaillés dans l'entreprise, en général du lundi au vendredi.</p>
<p>Pour savoir combien de jours il reste avant une date (vacances, échéance, anniversaire), saisissez la date du jour en début et la date visée en fin : l'écart affiché est le nombre de jours restants.</p>""",
 faq=[("La date de fin est-elle comptée ?","Non, le calcul donne l'écart entre les deux dates. Ajoutez 1 si vous voulez inclure les deux jours."),
      ("Quelle différence entre jours ouvrés et ouvrables ?","Les jours ouvrés vont du lundi au vendredi. Les jours ouvrables incluent aussi le samedi."),
      ("Comment calculer 15 jours calendaires ?","On compte tous les jours, week-ends et jours fériés inclus. Si le délai commence le 1er, le 15e jour calendaire est le 15 du mois. Si le délai court à partir du lendemain d'un événement (cas fréquent en droit), ajoutez 15 jours à la date de l'événement avec l'outil « Ajouter ou retirer des jours »."),
      ("Combien de jours avant une date ?","Mettez la date d'aujourd'hui en date de début et la date visée en date de fin : le résultat est le nombre de jours restants, sans compter aujourd'hui.")],
 script="""<script>
const $=id=>document.getElementById(id),D=864e5,iso=d=>d.toISOString().slice(0,10);const t=new Date();$('d1').value=iso(t);$('d2').value=iso(new Date(t.getFullYear(),11,31,12));$('b').value=iso(t);
function calc(){const a=new Date($('d1').value+'T12:00'),b=new Date($('d2').value+'T12:00');if(!isNaN(a)&&!isNaN(b)){const n=Math.round((b-a)/D);
$('j').textContent=n.toLocaleString('fr-FR')+' jours';$('s').textContent=(n/7).toLocaleString('fr-FR',{maximumFractionDigits:1});
let o=0,s=Math.sign(n);for(let i=0;i<Math.abs(n);i++){const d=new Date(+a+s*(i+(s>0?1:0))*D).getDay();if(d%6)o++}$('o').textContent=o;bar('bar',[{l:'Jours ouvrés',v:o,c:'var(--accent)'},{l:'Week-ends',v:Math.abs(n)-o,c:'#b9b3a5'}])}
const c=new Date($('b').value+'T12:00');if(!isNaN(c)){const r=new Date(+c+ +$('n').value*D);$('res').textContent=r.toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',year:'numeric'})}}
document.querySelectorAll('input').forEach(i=>i.oninput=calc);calc();
</script>"""))


# ---------- JOURS OUVRÉS ET FÉRIÉS ----------
# Jours fériés : art. L3133-1 du Code du travail (11 fêtes légales) ; Alsace-Moselle : Vendredi saint et 26 décembre
# (service-public.gouv.fr F2405, vérifié le 30/11/2026).
import datetime as _dt
def paques(y):
    a,b,c=y%19,y//100,y%100;d,e=b//4,b%4;f=(b+8)//25;g=(b-f+1)//3;h=(19*a+b-d-g+15)%30;i,k=c//4,c%4
    l=(32+2*e+2*i-h-k)%7;m=(a+11*h+22*l)//451;mo=(h+l-7*m+114)//31;return _dt.date(y,mo,(h+l-7*m+114)%31+1)
def feries(y, am=False):
    P=paques(y);D=_dt.timedelta
    f=[(_dt.date(y,1,1),"Jour de l'an"),(P+D(1),"Lundi de Pâques"),(_dt.date(y,5,1),"Fête du Travail"),(_dt.date(y,5,8),"Victoire 1945"),
       (P+D(39),"Ascension"),(P+D(50),"Lundi de Pentecôte"),(_dt.date(y,7,14),"Fête nationale"),(_dt.date(y,8,15),"Assomption"),
       (_dt.date(y,11,1),"Toussaint"),(_dt.date(y,11,11),"Armistice 1918"),(_dt.date(y,12,25),"Noël")]
    if am: f+=[(P-D(2),"Vendredi saint"),(_dt.date(y,12,26),"Saint-Étienne")]
    return sorted(f)
assert paques(2026)==_dt.date(2026,4,5) and paques(2027)==_dt.date(2027,3,28)
JOURS=["lundi","mardi","mercredi","jeudi","vendredi","samedi","dimanche"]
MOIS=["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
def dfr(d): return f"{JOURS[d.weekday()]} {d.day}{'er' if d.day==1 else ''} {MOIS[d.month-1]} {d.year}"
def compte(y,mo):
    fe={d for d,_ in feries(y)};o=ob=0;d=_dt.date(y,mo,1)
    while d.month==mo:
        if d not in fe:
            if d.weekday()<5:o+=1
            if d.weekday()<6:ob+=1
        d+=_dt.timedelta(1)
    return o,ob
def table_annee(y):
    rows="".join(f"<tr><td>{MOIS[m-1].capitalize()}</td><td>{compte(y,m)[0]}</td><td>{compte(y,m)[1]}</td></tr>" for m in range(1,13))
    to=sum(compte(y,m)[0] for m in range(1,13));tb=sum(compte(y,m)[1] for m in range(1,13))
    return to,tb,f'<div class="tablewrap"><table><thead><tr><th>Mois {y}</th><th>Jours ouvrés</th><th>Jours ouvrables</th></tr></thead><tbody>{rows}<tr><td><b>Total {y}</b></td><td><b>{to}</b></td><td><b>{tb}</b></td></tr></tbody></table></div>'
def liste_feries(y):
    return "<ul>"+"".join(f"<li><b>{n}</b> : {dfr(d)}</li>" for d,n in feries(y))+"</ul>"
o26,b26,t26=table_annee(2026);o27,b27,t27=table_annee(2027)
FERIES_JS=r"""function paques(y){const a=y%19,b=Math.floor(y/100),c=y%100,d=Math.floor(b/4),e=b%4,f=Math.floor((b+8)/25),g=Math.floor((b-f+1)/3),h=(19*a+b-d-g+15)%30,i=Math.floor(c/4),k=c%4,l=(32+2*e+2*i-h-k)%7,m=Math.floor((a+11*h+22*l)/451),x=h+l-7*m+114;return Date.UTC(y,Math.floor(x/31)-1,x%31+1)}
const FC={};function feries(y,am){const k=y+'-'+am;if(FC[k])return FC[k];const P=paques(y),D=864e5,u=(m,d)=>Date.UTC(y,m-1,d);
const f=[[u(1,1),"Jour de l'an"],[P+D,'Lundi de Pâques'],[u(5,1),'Fête du Travail'],[u(5,8),'Victoire 1945'],[P+39*D,'Ascension'],[P+50*D,'Lundi de Pentecôte'],[u(7,14),'Fête nationale'],[u(8,15),'Assomption'],[u(11,1),'Toussaint'],[u(11,11),'Armistice 1918'],[u(12,25),'Noël']];
if(am)f.push([P-2*D,'Vendredi saint'],[u(12,26),'Saint-Étienne']);const m=new Map(f);FC[k]=m;return m}"""
urls.append(page("jours-ouvres", "Calcul des jours ouvrés entre deux dates (jours fériés déduits) – 2026 et 2027",
 "Calculez le nombre de jours ouvrés et ouvrables entre deux dates, jours fériés déduits (Alsace-Moselle incluse). Calendrier des jours ouvrés 2026 et 2027.",
 f"""<h1>Calcul des jours ouvrés entre deux dates</h1><p class="lead">Jours ouvrés et ouvrables, jours fériés français déduits automatiquement.</p>
<div class="card"><div class="row"><div><label for="d1">Date de début (incluse)</label><input id="d1" type="date"></div><div><label for="d2">Date de fin (incluse)</label><input id="d2" type="date"></div></div>
<div class="row"><div><label for="zone">Jours fériés appliqués</label><select id="zone"><option value="0">France (cas général, 11 jours)</option><option value="1">Alsace-Moselle (13 jours)</option></select></div></div>
<div class="result" aria-live="polite"><div>Jours ouvrés (lundi au vendredi, hors fériés)</div><div class="big" id="o">–</div><div class="bar" id="bar"></div>
<div class="kv"><span>Jours ouvrables (lundi au samedi, hors fériés)</span><b id="ob">–</b></div><div class="kv"><span>Jours calendaires</span><b id="cal">–</b></div>
<div class="kv"><span>Jours fériés tombant en semaine</span><b id="nf">–</b></div><p class="note" id="lf"></p></div></div>
""" + AD + f"""
<div class="card"><h2 style="margin-top:0">Ajouter des jours ouvrés à une date</h2><div class="row"><div><label for="b">Date de départ</label><input id="b" type="date"></div><div><label for="n">Nombre de jours ouvrés</label><input id="n" type="number" value="10" min="1" max="500" data-range="1,250,1" data-suffix="jours"></div></div>
<div class="result"><div>Date atteinte (le jour de départ n'est pas compté)</div><div class="big" id="res" style="font-size:1.5rem">–</div></div></div>
<h2>Combien de jours ouvrés en 2026 et en 2027 ?</h2>
<p>En 2026, on compte <b>{o26} jours ouvrés</b> et {b26} jours ouvrables en France (hors Alsace-Moselle). En 2027, on en compte <b>{o27}</b> (et {b27} jours ouvrables), car plusieurs jours fériés tombent un samedi ou un dimanche : 1er mai, 8 mai, 15 août et 25 décembre.</p>
{t26}{t27}
<h2>Les jours fériés en France</h2>
<p>Le Code du travail (article L3133-1) fixe 11 jours fériés. Seul le 1er mai est obligatoirement chômé et payé : pour les autres, tout dépend de votre convention collective ou de l'usage dans l'entreprise. En Alsace-Moselle, le Vendredi saint et le 26 décembre s'ajoutent.</p>
<h3>Jours fériés 2027</h3>{liste_feries(2027)}
<h3>Jours fériés 2026</h3>{liste_feries(2026)}
<h2>Jours ouvrés ou ouvrables : quelle différence ?</h2>
<p>Les <b>jours ouvrables</b> sont tous les jours de la semaine sauf le jour de repos hebdomadaire (en général le dimanche) et les jours fériés non travaillés : du lundi au samedi. Les <b>jours ouvrés</b> sont les jours effectivement travaillés dans l'entreprise, le plus souvent du lundi au vendredi. Les congés payés se comptent en 30 jours ouvrables ou 25 jours ouvrés par an selon l'entreprise : c'est la même durée de cinq semaines.</p>
<p>Pour un simple écart en jours calendaires ou pour ajouter des jours à une date, utilisez notre <a href="jours-entre-deux-dates.html">calculateur de jours entre deux dates</a>.</p>
<p class="note">Le calcul considère comme ouvrés les jours du lundi au vendredi. Les ponts, la journée de solidarité et les fériés propres à l'Outre-mer ne sont pas pris en compte.</p>""",
 faq=[("Combien y a-t-il de jours ouvrés en 2027 ?",f"{o27} jours ouvrés en 2027 en France hors Alsace-Moselle, contre {o26} en 2026. Le 1er mai, le 8 mai, le 15 août et Noël tombent un week-end en 2027."),
      ("Les jours fériés sont-ils des jours ouvrés ?","Non, un jour férié chômé n'est pas un jour ouvré. S'il est travaillé dans votre entreprise, il compte comme un jour ouvré normal. Seul le 1er mai est obligatoirement chômé."),
      ("Le lundi de Pentecôte est-il férié ?","Oui, c'est un jour férié légal. Beaucoup d'entreprises en font la journée de solidarité : il est alors travaillé sans être payé en plus."),
      ("Comment compter 10 jours ouvrés ?","Partez du lendemain de la date de départ et comptez uniquement les jours du lundi au vendredi qui ne sont pas fériés. L'outil « Ajouter des jours ouvrés » le fait pour vous.")],
 script="""<script>
const $=id=>document.getElementById(id),D=864e5;"""+FERIES_JS+"""
const iso=t=>new Date(t).toISOString().slice(0,10),U=v=>{const p=v.split('-');return Date.UTC(+p[0],p[1]-1,+p[2])},fd=t=>new Date(t).toLocaleDateString('fr-FR',{weekday:'long',day:'numeric',month:'long',year:'numeric',timeZone:'UTC'});
const now=new Date(),t0=Date.UTC(now.getFullYear(),now.getMonth(),now.getDate());$('d1').value=iso(t0);$('d2').value=iso(Date.UTC(now.getFullYear(),11,31));$('b').value=iso(t0);
function calc(){const am=$('zone').value==='1';let a=U($('d1').value),b=U($('d2').value);
if(!isNaN(a)&&!isNaN(b)){if(b<a)[a,b]=[b,a];const n=Math.min(Math.round((b-a)/D)+1,36600);let o=0,ob=0,nf=0,we=0;const L=[];
for(let i=0;i<n;i++){const t=a+i*D,w=new Date(t).getUTCDay(),f=feries(new Date(t).getUTCFullYear(),am).get(t);
if(w%6===0)we++;else if(f){nf++;if(L.length<15)L.push(f+' ('+new Date(t).toLocaleDateString('fr-FR',{day:'numeric',month:'short',year:'numeric',timeZone:'UTC'})+')')}else o++;
if(!f&&w>0)ob++}
$('o').textContent=o.toLocaleString('fr-FR')+(o>1?' jours':' jour');$('ob').textContent=ob.toLocaleString('fr-FR');$('cal').textContent=n.toLocaleString('fr-FR');$('nf').textContent=nf;
$('lf').textContent=L.length?'Jours fériés déduits : '+L.join(', ')+(nf>L.length?'…':'')+'.':'';
bar('bar',[{l:'Jours ouvrés',v:o,c:'var(--accent)'},{l:'Fériés en semaine',v:nf,c:'#c9a227'},{l:'Week-ends',v:we,c:'#b9b3a5'}])}
let c=U($('b').value),k=Math.max(0,Math.min(2000,Math.round(+$('n').value||0)));if(!isNaN(c)&&k){while(k>0){c+=D;const w=new Date(c).getUTCDay();if(w%6&&!feries(new Date(c).getUTCFullYear(),am).has(c))k--}$('res').textContent=fd(c)}}
document.querySelectorAll('input,select').forEach(i=>i.oninput=calc);calc();
</script>"""))

# ---------- PAGES « X € BRUT EN NET » ----------
STATUTS = [("Non-cadre (privé)","nc"),("Cadre (privé)","c"),("Fonctionnaire titulaire","fp")]
MONTANTS = list(range(1500,4001,50)) + list(range(4100,5001,100)) + [5500,6000,6500,7000,8000,10000]
def sal_slug(m): return f"salaire-{m}-euros-brut-en-net"
def net_slug(n): return f"salaire-{n}-euros-net-en-brut"
def brut_de(n,st):
    lo,hi=n,n*2
    for _ in range(60):
        mid=(lo+hi)/2
        lo,hi=(mid,hi) if net(mid,st)<n else (lo,mid)
    return (lo+hi)/2
for m in MONTANTS:
    rows="".join(f"<tr><td>{st}</td><td>{fr(net(m,k))}&nbsp;€</td><td>{fr(net(m,k)*12)}&nbsp;€</td><td>{fr(net(m,k)/151.67,2)}&nbsp;€</td></tr>" for st,k in STATUTS)
    nc=net(m,'nc'); ca=net(m,'c'); fp=net(m,'fp')
    pct=cotis(m,'nc')/m*100
    i=MONTANTS.index(m);voisins=" · ".join(f'<a href="{sal_slug(v)}.html">{fr(v)} € brut</a>' for v in MONTANTS[max(0,i-2):i]+MONTANTS[i+1:i+3])+f' · <a href="{net_slug(round(net(m,"nc")/100)*100)}.html">Et dans l\'autre sens : {fr(round(net(m,"nc")/100)*100)} € net en brut</a>' if 1200<=round(net(m,"nc")/100)*100<=4000 else " · ".join(f'<a href="{sal_slug(v)}.html">{fr(v)} € brut</a>' for v in MONTANTS[max(0,i-2):i]+MONTANTS[i+1:i+3])
    smic = (f"<p>À noter : {fr(m)} € brut est inférieur au SMIC mensuel à temps plein ({fr(SMIC,2)} € brut depuis le 1er décembre 2026). "
            f"Ce montant correspond donc à un temps partiel, à un contrat d'apprentissage ou à un salaire d'avant la dernière revalorisation.</p>") if m < SMIC else ""
    if m <= PMSS:
        cadre_txt = (f"Pour un cadre, la seule cotisation en plus est l'APEC (0,024 %), soit environ {fr(ca)} € net : sous le plafond de la Sécurité sociale "
                     f"({fr(PMSS)} € par mois en 2026), cadres et non-cadres touchent quasiment le même net.")
    else:
        cadre_txt = (f"Comme ce salaire dépasse le plafond de la Sécurité sociale ({fr(PMSS)} € par mois en 2026), la part au-delà supporte des cotisations "
                     f"de retraite complémentaire plus élevées (8,64 % + 1,08 % + 0,14 %). Un cadre, qui paie aussi l'APEC (0,024 %), touche environ {fr(ca)} € net.")
    urls.append(page(sal_slug(m), f"{fr(m)} € brut en net : combien touche-t-on en 2026 ?",
     f"{fr(m)} € brut par mois correspondent à environ {fr(nc)} € net avant impôt en 2026 dans le privé. Détail cadre, fonction publique, annuel et horaire.",
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="salaire-brut-net.html">Salaire brut en net</a> › <span>{fr(m)} € brut</span> <em class="upd">Mis à jour : décembre 2026</em></nav>
<h1>{fr(m)} € brut en net</h1>
<p class="lead">Un salaire de <b>{fr(m)} € brut par mois</b> correspond à environ <b>{fr(nc)} € net</b> avant impôt pour un salarié non-cadre du privé en 2026.</p>
<div class="card"><div class="tablewrap"><table><thead><tr><th>Statut</th><th>Net mensuel</th><th>Net annuel</th><th>Net horaire</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Base de 35 heures par semaine (151,67 h par mois), avant prélèvement à la source et avant la part salariale de la mutuelle d'entreprise (souvent 20 à 60 € par mois).</p></div>
""" + AD + f"""
<h2>Combien touche-t-on réellement avec {fr(m)} € brut ?</h2>
<p>Sur un salaire brut de {fr(m)} €, un non-cadre du privé paie environ {fr(m-nc)} € de cotisations salariales, soit {fr(pct,1)} % : assurance vieillesse, retraite complémentaire Agirc-Arrco et CSG-CRDS. {cadre_txt}</p>
<p>Un fonctionnaire titulaire paie la retenue pour pension (11,10 % du traitement indiciaire), la retraite additionnelle sur ses primes et la CSG-CRDS, soit environ {fr(fp)} € net si ses primes représentent 20 % de son brut.</p>
{smic}<p>Sur une année, {fr(m)} € brut mensuels représentent {fr(m*12)} € brut, soit environ {fr(nc*12)} € net pour un non-cadre, hors primes et treizième mois{(' (détail : <a href="'+an_slug(m*12)+'.html">'+fr(m*12)+' € brut annuel en net</a>)') if m*12 in ANNUELS else ''}.</p>
<p>Pour un calcul personnalisé (temps partiel, mutuelle, taux de prélèvement à la source), utilisez notre <a href="salaire-brut-net.html">calculateur de salaire brut en net</a>.</p>
<h2>Montants proches</h2><p>{voisins}</p>
<p class="note">Estimation indicative avec les taux de cotisations 2026 du régime général. Le montant exact dépend de votre convention collective, de votre mutuelle, de votre prévoyance et de vos avantages.</p>""",
     faq=[(f"{fr(m)} € brut, ça fait combien en net ?",f"Environ {fr(nc)} € net par mois pour un non-cadre, {fr(ca)} € pour un cadre et {fr(fp)} € pour un fonctionnaire titulaire, avant impôt et avant mutuelle."),
          (f"Quel est le salaire net annuel pour {fr(m)} € brut par mois ?",f"Environ {fr(nc*12)} € net par an pour un non-cadre, sur 12 mois.")]))

# ---------- PAGES « X € NET EN BRUT » ----------
NETS = list(range(1200,4001,100))
for n in NETS:
    bn=brut_de(n,'nc'); bc=brut_de(n,'c'); bf=brut_de(n,'fp')
    rows="".join(f"<tr><td>{st}</td><td>{fr(brut_de(n,k))}&nbsp;€</td><td>{fr(brut_de(n,k)*12)}&nbsp;€</td><td>{fr(brut_de(n,k)/151.67,2)}&nbsp;€</td></tr>" for st,k in STATUTS)
    vo=" · ".join(f'<a href="{net_slug(v)}.html">{fr(v)} € net</a>' for v in (n-200,n-100,n+100,n+200) if v in NETS)
    near=min(MONTANTS,key=lambda x:abs(x-bn))
    smic=(f"<p>Pour comparaison, le SMIC mensuel à temps plein est de {fr(SMIC,2)} € brut depuis le 1er décembre 2026, soit environ {fr(net(SMIC,'nc'))} € net. "
          f"Un net de {fr(n)} € correspond donc à un temps partiel ou à un salaire inférieur au minimum légal à temps plein.</p>") if bn<SMIC else ""
    urls.append(page(net_slug(n), f"{fr(n)} € net en brut : quel salaire brut en 2026 ?",
     f"Pour toucher {fr(n)} € net par mois en 2026, il faut environ {fr(bn)} € brut dans le privé (non-cadre). Détail cadre, fonction publique, annuel et horaire.",
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="salaire-brut-net.html">Salaire brut en net</a> › <span>{fr(n)} € net</span> <em class="upd">Mis à jour : décembre 2026</em></nav>
<h1>{fr(n)} € net en brut</h1>
<p class="lead">Pour toucher <b>{fr(n)} € net par mois</b> avant impôt, un salarié non-cadre du privé doit gagner environ <b>{fr(bn)} € brut</b> en 2026.</p>
<div class="card"><div class="tablewrap"><table><thead><tr><th>Statut</th><th>Brut mensuel</th><th>Brut annuel</th><th>Brut horaire</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Net avant prélèvement à la source et avant la part salariale de la mutuelle d'entreprise. Base de 35 heures par semaine (151,67 h par mois).</p></div>
""" + AD + f"""
<h2>Comment passer de {fr(n)} € net au brut ?</h2>
<p>Le salaire brut comprend les cotisations salariales, qui représentent environ {fr((bn-n)/bn*100,1)} % du brut pour un non-cadre du privé. Pour retrouver le brut, on ne peut donc pas simplement ajouter 22 % au net : il faut diviser le net par environ {fr(n/bn,3)}, ce qui donne {fr(bn)} € brut, dont {fr(bn-n)} € de cotisations.</p>
<p>Un cadre doit gagner un peu plus, environ {fr(bc)} € brut, à cause de la cotisation APEC et, au-delà du plafond de la Sécurité sociale ({fr(PMSS)} € par mois), de cotisations de retraite plus élevées. Pour un fonctionnaire titulaire dont les primes représentent 20 % du brut, il faut environ {fr(bf)} € brut.</p>
{smic}<p>Sur une année, {fr(n)} € net par mois représentent {fr(n*12)} € net, soit environ {fr(bn*12)} € brut annuels pour un non-cadre. C'est ce montant brut annuel qui figure en général dans les offres d'emploi.</p>
<p>Dans l'autre sens, consultez par exemple <a href="{sal_slug(near)}.html">{fr(near)} € brut en net</a>, ou utilisez notre <a href="salaire-brut-net.html">calculateur de salaire brut en net</a> pour un calcul personnalisé.</p>
<h2>Montants proches</h2><p>{vo}</p>
<p class="note">Estimation indicative avec les taux de cotisations 2026 du régime général. Le montant exact dépend de votre convention collective, de votre mutuelle et de vos avantages.</p>""",
     faq=[(f"{fr(n)} € net, ça fait combien en brut ?",f"Environ {fr(bn)} € brut par mois pour un non-cadre du privé, {fr(bc)} € pour un cadre et {fr(bf)} € pour un fonctionnaire titulaire."),
          (f"Quel salaire brut annuel pour {fr(n)} € net par mois ?",f"Environ {fr(bn*12)} € brut par an pour un non-cadre, sur 12 mois.")]))

# ---------- PAGES « X € BRUT ANNUEL EN NET » ----------
for a in ANNUELS:
    m=a/12; nc=net(m,'nc'); ca=net(m,'c'); fp=net(m,'fp')
    rows="".join(f"<tr><td>{st}</td><td>{fr(net(m,k)*12)}&nbsp;€</td><td>{fr(net(m,k))}&nbsp;€</td><td>{fr(net(m,k)*12/13)}&nbsp;€</td></tr>" for st,k in STATUTS)
    i=ANNUELS.index(a)
    vo=" · ".join(f'<a href="{an_slug(v)}.html">{fr(v)} € brut par an</a>' for v in ANNUELS[max(0,i-2):i]+ANNUELS[i+1:i+3])
    near=min(MONTANTS,key=lambda x:abs(x-m))
    cot=a-nc*12; pct=cot/a*100
    smic=(f"<p>À noter : {fr(a)} € brut par an, soit {fr(m,2)} € par mois, est inférieur au SMIC annuel à temps plein ({fr(SMIC*12,2)} € brut, sur la base de {fr(SMIC,2)} € par mois depuis le 1er décembre 2026). "
          f"Ce montant correspond donc à un temps partiel, à un contrat d'apprentissage ou à une année incomplète.</p>") if m < SMIC else ""
    if m <= PMSS:
        cadre_txt=(f"Sous le plafond annuel de la Sécurité sociale ({fr(PMSS*12)} € en 2026), un cadre ne paie en plus que l'APEC (0,024 %) : il touche environ {fr(ca*12)} € net par an, quasiment comme un non-cadre.")
    else:
        cadre_txt=(f"Ce salaire dépasse le plafond annuel de la Sécurité sociale ({fr(PMSS*12)} € en 2026) : la part au-delà supporte des cotisations de retraite complémentaire plus élevées (8,64 % + 1,08 % + 0,14 %). "
                   f"Un cadre, qui paie aussi l'APEC (0,024 %), touche environ {fr(ca*12)} € net par an.")
    k=fr(a/1000,1 if a%1000 else 0)
    urls.append(page(an_slug(a), f"{fr(a)} € brut annuel en net : combien par mois en 2026 ?",
     f"{fr(a)} € brut par an ({k}k€) font environ {fr(nc*12)} € net annuels, soit {fr(nc)} € net par mois sur 12 mois en 2026 (non-cadre). Détail cadre, 13 mois.",
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="salaire-brut-net.html">Salaire brut en net</a> › <span>{fr(a)} € brut par an</span> <em class="upd">Mis à jour : décembre 2026</em></nav>
<h1>{fr(a)} € brut annuel en net</h1>
<p class="lead">Un salaire de <b>{fr(a)} € brut par an</b> ({k}k€) correspond à environ <b>{fr(nc*12)} € net par an</b>, soit <b>{fr(nc)} € net par mois</b> sur 12 mois, pour un salarié non-cadre du privé en 2026.</p>
<div class="card"><div class="tablewrap"><table><thead><tr><th>Statut</th><th>Net par an</th><th>Par mois (×12)</th><th>Par mois (×13)</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Net avant prélèvement à la source et avant la part salariale de la mutuelle d'entreprise. Brut mensuel sur 12 mois : {fr(m,2)} €, soit {fr(a/1820.04,2)} € brut de l'heure sur la base de 35 heures par semaine.</p></div>
""" + AD + f"""
<h2>Combien touche-t-on par mois avec {fr(a)} € brut par an ?</h2>
<p>Les offres d'emploi indiquent le plus souvent un salaire <b>brut annuel</b>. Pour le convertir, on divise d'abord par le nombre de versements : sur 12 mois, {fr(a)} € brut donnent {fr(m,2)} € brut par mois. On retire ensuite les cotisations salariales, environ {fr(pct,1)} % du brut pour un non-cadre (assurance vieillesse, retraite complémentaire Agirc-Arrco, CSG-CRDS), soit {fr(cot)} € par an. Il reste environ {fr(nc*12)} € net par an, ou {fr(nc)} € par mois.</p>
<p>Si votre employeur verse un treizième mois, le même salaire annuel est réparti sur 13 versements : environ {fr(nc*12/13)} € net par mois, plus un treizième mois du même montant (en général en décembre).</p>
<p>{cadre_txt} Un fonctionnaire titulaire dont les primes représentent 20 % du brut touche environ {fr(fp*12)} € net par an.</p>
{smic}<p>Ce net est un montant <b>avant impôt</b> : l'impôt sur le revenu est ensuite prélevé à la source selon votre taux. Pour l'estimer, utilisez notre <a href="impot-sur-le-revenu.html">calculateur d'impôt sur le revenu</a>. Pour un calcul personnalisé (mutuelle, temps partiel), passez par le <a href="salaire-brut-net.html">calculateur de salaire brut en net</a> en choisissant la période « Annuel ».</p>
<p>En mensuel, voir aussi <a href="{sal_slug(near)}.html">{fr(near)} € brut en net</a>.</p>
<h2>Montants proches</h2><p>{vo}</p>
<p class="note">Estimation indicative avec les taux de cotisations 2026 du régime général, calculée mois par mois sur un salaire régulier. Le montant exact dépend de votre convention collective, de votre mutuelle, de votre prévoyance et de vos primes.</p>""",
     faq=[(f"{fr(a)} € brut par an, ça fait combien net par mois ?",f"Environ {fr(nc)} € net par mois sur 12 mois pour un non-cadre du privé ({fr(nc*12/13)} € sur 13 mois), avant impôt et avant mutuelle. Un cadre touche environ {fr(ca)} € net par mois."),
          (f"Quel est le salaire net annuel pour {fr(a)} € brut ?",f"Environ {fr(nc*12)} € net par an pour un non-cadre, {fr(ca*12)} € pour un cadre et {fr(fp*12)} € pour un fonctionnaire titulaire, avant impôt."),
          (f"Combien fait {k}k brut en net ?",f"{k}k€ brut, soit {fr(a)} € brut par an, font environ {fr(nc*12)} € net par an, ou {fr(nc)} € net par mois sur 12 mois."),
          (f"{k}k par an, ça fait combien par mois ?",f"{k}k€ par an représentent {fr(m,2)} € brut par mois sur 12 mois ({fr(a/13,2)} € sur 13 mois), soit environ {fr(nc)} € net par mois pour un non-cadre du privé.")]))

# ---------- PAGES « X € BRUT DE L'HEURE EN NET » ----------
# Base légale : 35 h par semaine = 151,67 h par mois. SMIC horaire 12,51 € brut depuis le 1er décembre 2026 (service-public F2300, vérifié le 14/12/2026).
HEBDO = [(20,"20 h"),(24,"24 h (minimum légal à temps partiel)"),(28,"28 h"),(30,"30 h"),(32,"32 h"),(35,"35 h (temps plein)")]
for h in HORAIRES:
    m=SMIC if h==SMIC_H else h*151.67; nc=net(m,"nc"); ca=net(m,"c"); fp=net(m,"fp")
    rows="".join(f"<tr><td>{st}</td><td>{fr(net(m,k)/151.67,2)}&nbsp;€</td><td>{fr(net(m,k))}&nbsp;€</td><td>{fr(net(m,k)*12)}&nbsp;€</td></tr>" for st,k in STATUTS)
    rows2="".join(f"<tr><td>{lab}</td><td>{fr(w*52/12,2)}&nbsp;h</td><td>{fr(h*w*52/12)}&nbsp;€</td><td>{fr(net(h*w*52/12,'nc'))}&nbsp;€</td></tr>" for w,lab in HEBDO)
    i=HORAIRES.index(h)
    vo=" · ".join(f'<a href="{h_slug(v)}.html">{h_txt(v)} € brut de l\'heure</a>' for v in HORAIRES[max(0,i-2):i]+HORAIRES[i+1:i+3])
    near=min(MONTANTS,key=lambda x:abs(x-m)); a=round(m*12/1000)*1000
    pct=(m-nc)/m*100
    if h==SMIC_H:
        smic=(f"<p><b>{h_txt(h)} € brut de l'heure, c'est le SMIC horaire</b> en vigueur depuis le 1er décembre 2026 (décret n° 2026-1082 du 25 novembre 2026). "
              f"À temps plein, il correspond à {fr(SMIC,2)} € brut par mois, soit environ {fr(nc)} € net. Aucun salarié majeur ne peut être payé moins, sauf apprentis et jeunes de moins de 18 ans sans expérience (abattements prévus par la loi).</p>")
    else:
        smic=(f"<p>Pour comparaison, le SMIC horaire est de {fr(SMIC_H,2)} € brut depuis le 1er décembre 2026 : {h_txt(h)} € brut de l'heure représentent {fr(h/SMIC_H,2)} fois le SMIC "
              f"(<a href=\"{h_slug(SMIC_H)}.html\">voir le SMIC horaire en net</a>).</p>")
    cadre_txt=(f"Un cadre paie en plus la cotisation APEC (0,024 %) et touche environ {fr(ca/151.67,2)} € net de l'heure." if m<=PMSS else
               f"À temps plein, ce salaire dépasse le plafond de la Sécurité sociale ({fr(PMSS)} € par mois en 2026) : la part au-delà supporte des cotisations de retraite complémentaire plus élevées, d'où un taux de cotisations un peu supérieur. Un cadre touche environ {fr(ca/151.67,2)} € net de l'heure.")
    seo=f"{h_txt(h)} € brut de l'heure"
    urls.append(page(h_slug(h), f"{seo} en net : combien par mois en 2026 ?",
     f"{seo} font environ {fr(nc/151.67,2)} € net de l'heure en 2026, soit {fr(nc)} € net par mois à 35 h (non-cadre). Détail temps partiel, cadre, annuel.",
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="salaire-brut-net.html">Salaire brut en net</a> › <span>{h_txt(h)} € brut de l'heure</span> <em class="upd">Mis à jour : décembre 2026</em></nav>
<h1>{seo} en net</h1>
<p class="lead">Un taux horaire de <b>{h_txt(h)} € brut</b> correspond à environ <b>{fr(nc/151.67,2)} € net de l'heure</b>, soit <b>{fr(nc)} € net par mois</b> à temps plein (35 h par semaine), pour un salarié non-cadre du privé en 2026.</p>
<div class="card"><div class="result"><div>Répartition d'une heure payée {h_txt(h)} € brut</div><div class="bar" id="bar"></div></div>
<div class="tablewrap"><table><thead><tr><th>Statut</th><th>Net de l'heure</th><th>Net mensuel (35 h)</th><th>Net annuel</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Brut mensuel à temps plein : {fr(m,2)} € ({h_txt(h)} € × 151,67 h). Net avant prélèvement à la source et avant la part salariale de la mutuelle d'entreprise.</p></div>
""" + AD + f"""
<h2>Combien par mois avec {seo} ?</h2>
<p>Le salaire mensuel se calcule à partir du nombre d'heures prévu au contrat, lissé sur l'année : heures par semaine × 52 semaines ÷ 12 mois. À 35 heures, cela fait 151,67 heures par mois, soit {fr(m,2)} € brut. Pour un temps partiel, le calcul est le même avec moins d'heures :</p>
<div class="tablewrap"><table><thead><tr><th>Durée par semaine</th><th>Heures par mois</th><th>Brut mensuel</th><th>Net mensuel (non-cadre)</th></tr></thead><tbody>{rows2}</tbody></table></div>
<h2>Du brut au net : quelles cotisations ?</h2>
<p>Sur chaque heure payée {h_txt(h)} € brut, un non-cadre du privé paie environ {fr(h-nc/151.67,2)} € de cotisations salariales, soit {fr(pct,1)} % : assurance vieillesse (6,90 % + 0,40 %), retraite complémentaire Agirc-Arrco (3,15 % + 0,86 %) et CSG-CRDS (9,70 % sur 98,25 % du brut). {cadre_txt}</p>
<p>Un fonctionnaire titulaire dont les primes représentent 20 % du brut touche environ {fr(fp/151.67,2)} € net de l'heure, soit {fr(fp)} € par mois à temps plein.</p>
{smic}<p>Sur une année à temps plein, {seo} représentent {fr(m*12)} € brut, soit environ {fr(nc*12)} € net{(' (détail : <a href="'+an_slug(a)+'.html">'+fr(a)+' € brut annuel en net</a>)') if a in ANNUELS else ''}. En mensuel, voir aussi <a href="{sal_slug(near)}.html">{fr(near)} € brut en net</a>.</p>
<p>Les heures supplémentaires, au-delà de 35 heures, sont majorées (25 % pour les 8 premières heures en l'absence d'accord) et ne sont pas comptées ici : calculez-les avec notre <a href="heures-supplementaires.html">simulateur d'heures supplémentaires</a>. Pour un calcul personnalisé avec mutuelle et taux de prélèvement à la source, utilisez notre <a href="salaire-brut-net.html">calculateur de salaire brut en net</a> en choisissant la période « Horaire ».</p>
<h2>Autres taux horaires</h2><p>{vo}</p>
<p class="note">Estimation indicative avec les taux de cotisations 2026 du régime général. Le montant exact dépend de votre convention collective, de votre mutuelle, de votre prévoyance et de vos primes.</p>""",
     faq=[(f"{seo}, ça fait combien en net ?",f"Environ {fr(nc/151.67,2)} € net de l'heure pour un non-cadre du privé, {fr(ca/151.67,2)} € pour un cadre et {fr(fp/151.67,2)} € pour un fonctionnaire titulaire, avant impôt et avant mutuelle."),
          (f"Combien gagne-t-on par mois à {h_txt(h)} € brut de l'heure ?",f"À 35 heures par semaine (151,67 h par mois) : {fr(m,2)} € brut, soit environ {fr(nc)} € net par mois pour un non-cadre. À 24 heures par semaine : environ {fr(net(h*104,'nc'))} € net."),
          (f"Quel salaire annuel pour {seo} ?",f"À temps plein, {fr(m*12)} € brut par an, soit environ {fr(nc*12)} € net par an pour un non-cadre, hors heures supplémentaires et primes.")],
     script=f"<script>bar('bar',[{{l:'Net : {fr(nc/151.67,2)} €',v:{nc/151.67:.4f},c:'var(--accent)'}},{{l:'Cotisations : {fr(h-nc/151.67,2)} €',v:{h-nc/151.67:.4f},c:'#b9b3a5'}}])</script>"))

# ---------- CAPACITÉ D'EMPRUNT ----------
urls.append(page("capacite-emprunt", "Capacité d'emprunt 2026 : combien pouvez-vous emprunter ?",
 "Calculez gratuitement votre capacité d'emprunt immobilier 2026 selon vos revenus, vos charges, la durée et le taux, avec la règle des 35 % d'endettement.",
 """<h1>Calcul de capacité d'emprunt</h1>
<p class="lead">Combien la banque peut-elle vous prêter ? Estimation instantanée selon la règle des 35 % d'endettement.</p>
<div class="card"><div class="row">
<div><label for="rev">Revenus nets mensuels du foyer (€)</label><input id="rev" type="number" value="4000" data-range="1000,15000,100" data-suffix="€"></div>
<div><label for="chg">Crédits en cours (€ / mois)</label><input id="chg" type="number" value="0" data-suffix="€"></div></div>
<div class="row"><div><label for="duree">Durée (années)</label><input id="duree" type="number" value="25" min="5" max="27" data-range="5,27,1" data-suffix="ans"></div>
<div><label for="taux">Taux nominal (%)</label><input id="taux" type="number" step="0.01" value="3.70" data-range="1,7,0.05" data-suffix="%"></div>
<div><label for="ass">Assurance (% par an)</label><input id="ass" type="number" step="0.01" value="0.30" data-range="0,1,0.01" data-suffix="%"></div></div>
<div class="result" aria-live="polite"><div>Vous pouvez emprunter environ</div><div class="big" id="cap">–</div>
<div class="bar" id="bar"></div><div class="kv"><span>Mensualité maximale (assurance incluse)</span><b id="mm">–</b></div>
<div class="kv"><span>Reste à vivre après mensualités</span><b id="rav">–</b></div>
<div class="kv"><span>Budget total avec 10 % d'apport</span><b id="bud">–</b></div></div></div>
""" + AD + """
<h2>Comment les banques calculent-elles votre capacité d'emprunt ?</h2>
<p>Depuis 2022, le Haut Conseil de stabilité financière (HCSF) impose aux banques deux règles : le taux d'endettement ne doit pas dépasser <b>35 % des revenus nets</b>, assurance comprise, et la durée est limitée à <b>25 ans</b> (27 ans pour un achat dans le neuf ou avec travaux importants). Les banques peuvent déroger à ces règles pour 20 % de leurs dossiers, en priorité pour la résidence principale.</p>
<p>La mensualité maximale correspond donc à 35 % de vos revenus, moins vos crédits en cours. On en déduit le capital empruntable avec la formule d'un prêt amortissable à mensualités constantes.</p>
<p>Le « reste à vivre » (ce qu'il vous reste une fois les crédits payés) compte aussi : avec des revenus modestes, une banque peut refuser un dossier même sous 35 %.</p>
<p>Pour connaître le coût total et le détail année par année, utilisez notre <a href="credit-immobilier.html">simulateur de crédit immobilier</a>, puis estimez vos <a href="frais-de-notaire.html">frais de notaire</a>.</p>
<p class="note">Estimation indicative : l'accord final dépend de votre apport, de votre stabilité professionnelle et de la politique de la banque.</p>""",
 faq=[("Combien emprunter avec 3 000 € de salaire ?","Avec 3 000 € de revenus nets et sans autre crédit, la mensualité maximale est de 1 050 €. Sur 25 ans à 3,70 % avec 0,30 % d'assurance, cela permet d'emprunter environ 196 000 €."),
      ("Faut-il un apport personnel ?","La plupart des banques demandent au moins 10 % du prix, pour couvrir les frais de notaire et de garantie. Sans apport, l'accord est possible mais plus difficile."),
      ("Les revenus locatifs sont-ils pris en compte ?","Oui, en général à hauteur de 70 % des loyers perçus, pour tenir compte de la vacance et des charges.")],
 script="""<script>
const $=id=>document.getElementById(id);
function calc(){const R=+$('rev').value,ch=+$('chg').value,n=Math.round(+$('duree').value*12),r=+$('taux').value/100/12,a=+$('ass').value/100/12;
 const mm=Math.max(0,R*0.35-ch);if(!n){return}const f=r?(r/(1-Math.pow(1+r,-n))):1/n,C=mm/(f+a);
 $('cap').textContent=eur(Math.round(C/1000)*1000);$('mm').textContent=eur2(mm);$('rav').textContent=eur(R-mm-ch)+' / mois';bar('bar',[{l:'Crédit immobilier',v:mm,c:'var(--accent)'},{l:'Autres crédits',v:ch,c:'#c9a227'},{l:'Reste à vivre',v:R-mm-ch,c:'#b9b3a5'}]);$('bud').textContent=eur(Math.round(C/0.9/1000)*1000)}
['rev','chg','duree','taux','ass'].forEach(i=>$(i).oninput=calc);calc();
</script>"""))


# ---------- CALENDRIER 2027 ----------
# Vacances scolaires 2026-2027 (métropole) : service-public F31952 (page vérifiée le 02/09/2026), relu le 16/12/2026.
# Jours de vacances = du samedi de fin des cours au dimanche précédant la reprise.
_d=_dt.date
VAC = {"A":[(_d(2026,12,19),_d(2027,1,3),"Noël"),(_d(2027,2,13),_d(2027,2,28),"Hiver"),(_d(2027,4,10),_d(2027,4,25),"Printemps"),(_d(2027,7,3),_d(2027,8,31),"Été")],
       "B":[(_d(2026,12,19),_d(2027,1,3),"Noël"),(_d(2027,2,20),_d(2027,3,7),"Hiver"),(_d(2027,4,17),_d(2027,5,2),"Printemps"),(_d(2027,7,3),_d(2027,8,31),"Été")],
       "C":[(_d(2026,12,19),_d(2027,1,3),"Noël"),(_d(2027,2,6),_d(2027,2,21),"Hiver"),(_d(2027,4,3),_d(2027,4,18),"Printemps"),(_d(2027,7,3),_d(2027,8,31),"Été")]}
def en_vac(d,z): return any(a<=d<=b for a,b,_ in VAC[z])
F27=dict(feries(2027))
def mois_html(y,m):
    d=_d(y,m,1);rows=[];cur=[];wk=None
    pad=d.weekday();cur=['<td></td>']*pad;wk=d.isocalendar()[1]
    while d.month==m:
        cls=[];tit=[]
        if d.weekday()>=5: cls.append("we")
        if d in F27: cls.append("fe");tit.append(F27[d])
        z="".join(f'<i class="z{x}"></i>' for x in "ABC" if en_vac(d,x))
        if z: tit.append("Vacances zone "+", ".join(x for x in "ABC" if en_vac(d,x)))
        cur.append(f'<td class="{" ".join(cls)}"{(" title=\""+" · ".join(tit)+"\"") if tit else ""}>{d.day}{("<span>"+z+"</span>") if z else ""}</td>')
        if d.weekday()==6:
            rows.append(f'<tr><th class="wk">{wk}</th>{"".join(cur)}</tr>');cur=[];wk=(d+_dt.timedelta(1)).isocalendar()[1]
        d+=_dt.timedelta(1)
    if cur: rows.append(f'<tr><th class="wk">{wk}</th>{"".join(cur+["<td></td>"]*(7-len(cur)))}</tr>')
    o,ob=compte(y,m)
    return (f'<div class="mois"><h3>{MOIS[m-1].capitalize()} {y}</h3><table class="cal"><thead><tr><th class="wk">S.</th><th>L</th><th>M</th><th>M</th><th>J</th><th>V</th><th>S</th><th>D</th></tr></thead>'
            f'<tbody>{"".join(rows)}</tbody></table><p class="mo">{o} jours ouvrés · {ob} ouvrables</p></div>')
def ponts(y):
    out=[]
    for d,n in feries(y):
        if d.weekday()==1: out.append((d,n,d-_dt.timedelta(1)))
        if d.weekday()==3: out.append((d,n,d+_dt.timedelta(1)))
    return out
PONTS="".join(f"<li><b>{n}</b>, {dfr(d)} : pont possible le {dfr(p)}</li>" for d,n,p in ponts(2027))
WE27=[n for d,n in feries(2027) if d.weekday()>=5]
vrow=lambda nom:"".join(f"<td>{dfr(a).replace(' 2026','').replace(' 2027','') if nom!='Été' else 'à partir du '+dfr(a).replace(' 2027','')}{'' if nom=='Été' else ' → '+dfr(b+_dt.timedelta(1)).replace(' 2027','')}</td>" for z in "ABC" for a,b,n in VAC[z] if n==nom)
urls.append(page("calendrier-2027", "Calendrier 2027 à imprimer : jours fériés, vacances scolaires et semaines",
 "Calendrier 2027 gratuit à imprimer (PDF) avec les 11 jours fériés, les vacances scolaires des zones A, B et C, les numéros de semaine, les ponts et les jours ouvrés.",
 f"""<h1>Calendrier 2027 avec jours fériés et vacances scolaires</h1>
<p class="lead">Les 12 mois de 2027 sur une page, avec les jours fériés, les vacances scolaires des zones A, B et C, les numéros de semaine et le nombre de jours ouvrés de chaque mois. Gratuit, à imprimer ou à télécharger en PDF.</p>
<p class="actions"><a class="btn" href="calendrier-2027.pdf" download>Télécharger le PDF (A4)</a> <button class="btn ghost" type="button" onclick="print()">Imprimer</button></p>
<div class="card calgrid">{"".join(mois_html(2027,m) for m in range(1,13))}
<p class="legend"><span class="lg fe">1</span> Jour férié <span class="lg we">1</span> Week-end <i class="zA"></i> Zone A <i class="zB"></i> Zone B <i class="zC"></i> Zone C · S. = numéro de semaine</p><p class="printonly">Calendrier gratuit, mis à jour sur simulmalin.fr/calendrier-2027</p></div>
""" + AD + f"""
<h2>Les 11 jours fériés de 2027</h2>
{liste_feries(2027)}
<p>En 2027, {len(WE27)} jours fériés tombent un samedi ou un dimanche ({", ".join(WE27)}). Le 1er mai est le seul jour férié obligatoirement chômé et payé. En Alsace-Moselle, le Vendredi saint ({dfr(paques(2027)-_dt.timedelta(2))}) et la Saint-Étienne (26 décembre) s'ajoutent.</p>
<h2>Les ponts de 2027</h2>
<ul>{PONTS}</ul>
<p>Le lundi de Pâques et le lundi de Pentecôte tombent toujours un lundi : ils donnent naturellement un week-end de trois jours. Le vendredi 7 mai 2027, lendemain de l'Ascension, il n'y a pas classe dans les écoles.</p>
<h2>Vacances scolaires 2026-2027</h2>
<div class="tablewrap"><table><thead><tr><th>Vacances</th><th>Zone A</th><th>Zone B</th><th>Zone C</th></tr></thead><tbody>
<tr><td>Noël</td>{vrow("Noël")}</tr><tr><td>Hiver</td>{vrow("Hiver")}</tr><tr><td>Printemps</td>{vrow("Printemps")}</tr><tr><td>Été</td>{vrow("Été")}</tr></tbody></table></div>
<p class="note">Première date : début des vacances (après les cours du samedi, ou du vendredi pour les élèves qui n'ont pas cours le samedi). Seconde date : jour de reprise des cours. Zone A : académies de Besançon, Bordeaux, Clermont-Ferrand, Dijon, Grenoble, Limoges, Lyon, Poitiers. Zone B : Aix-Marseille, Amiens, Lille, Nancy-Metz, Nantes, Nice, Normandie, Orléans-Tours, Reims, Rennes, Strasbourg. Zone C : Créteil, Montpellier, Paris, Toulouse, Versailles. Les vacances de la Toussaint et de Noël 2027 relèvent de l'année scolaire 2027-2028 et ne figurent pas sur ce calendrier ; la date de la rentrée 2027 n'est pas reprise ici.</p>
<h2>Combien de jours ouvrés en 2027 ?</h2>
<p>On compte <b>{o27} jours ouvrés</b> (du lundi au vendredi, hors jours fériés) et {b27} jours ouvrables en 2027, contre {o26} jours ouvrés en 2026. Le détail mois par mois figure sous chaque mois du calendrier. Pour compter les jours ouvrés entre deux dates précises, utilisez notre <a href="jours-ouvres.html">calculateur de jours ouvrés</a>.</p>
<h2>Numéros de semaine 2027</h2>
<p>La semaine 1 de 2027 commence le {dfr(_d.fromisocalendar(2027,1,1))} (norme ISO 8601 : la semaine 1 est celle qui contient le premier jeudi de l'année). L'année 2027 compte {_d(2027,12,28).isocalendar()[1]} semaines. Les numéros figurent dans la colonne « S. » de chaque mois.</p>
<h2>Utiliser ce calendrier</h2>
<p>Vous pouvez imprimer ce calendrier, le télécharger en PDF, le partager ou l'afficher dans votre entreprise, votre école ou votre association. Un lien vers cette page est le meilleur moyen d'en faire profiter les autres : elle sera mise à jour si un jour férié ou une date de vacances change.</p>""",
 faq=[("Quels sont les jours fériés en 2027 ?","Jour de l'an (vendredi 1er janvier), lundi de Pâques (29 mars), fête du Travail (samedi 1er mai), Victoire 1945 (samedi 8 mai), Ascension (jeudi 6 mai), lundi de Pentecôte (17 mai), fête nationale (mercredi 14 juillet), Assomption (dimanche 15 août), Toussaint (lundi 1er novembre), Armistice (jeudi 11 novembre) et Noël (samedi 25 décembre)."),
      ("Quels sont les ponts en 2027 ?","Le vendredi 7 mai (après l'Ascension) et le vendredi 12 novembre (après l'Armistice). Le 1er novembre et le lundi de Pâques et de Pentecôte donnent des week-ends de trois jours."),
      ("Combien de jours ouvrés en 2027 ?",f"{o27} jours ouvrés en 2027 en France (hors Alsace-Moselle), contre {o26} en 2026."),
      ("Quand sont les vacances d'hiver 2027 ?","Zone C (Paris, Créteil, Versailles, Montpellier, Toulouse) : du 6 au 22 février 2027. Zone A : du 13 février au 1er mars. Zone B : du 20 février au 8 mars (dates de reprise incluses)."),
      ("Le calendrier est-il gratuit ?","Oui, vous pouvez l'imprimer, le télécharger en PDF et le partager librement.")]))

# ---------- PAGES « FRAIS DE NOTAIRE POUR X € » ----------
def emol(p):
    r,prev=0,0
    for l,x in [(6500,.0387),(17000,.01596),(60000,.01064),(float('inf'),.00799)]:
        if p>prev: r+=(min(p,l)-prev)*x
        prev=l
    return r*1.2
def notaire(p, taux):
    d=p*taux; e=emol(p); c=max(15,p*0.001); f=1200
    return d,e,c,f,d+e+c+f
PRIX = list(range(100000,500001,25000))
def not_slug(p): return f"frais-de-notaire-{p}-euros"
for p in PRIX:
    d5,e,c,f,t5 = notaire(p,0.0631850)
    d45,_,_,_,t45 = notaire(p,0.0580665)
    dn,_,_,_,tn = notaire(p,0.00715)
    voisins=" · ".join(f'<a href="{not_slug(v)}.html">{fr(v)} €</a>' for v in (p-50000,p-25000,p+25000,p+50000) if v in PRIX)
    urls.append(page(not_slug(p), f"Frais de notaire pour {fr(p)} € : montant exact en 2026",
     f"Pour un achat à {fr(p)} € dans l'ancien, les frais de notaire s'élèvent à environ {fr(t5)} € en 2026 ({fr(t5/p*100,1)} %). Détail ancien, neuf et primo-accédant.",
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="frais-de-notaire.html">Frais de notaire</a> › <span>{fr(p)} €</span> <em class="upd">Mis à jour : novembre 2026</em></nav>
<h1>Frais de notaire pour un bien à {fr(p)} €</h1>
<p class="lead">Pour un achat à <b>{fr(p)} €</b> dans l'ancien, comptez environ <b>{fr(t5)} €</b> de frais de notaire en 2026, soit {fr(t5/p*100,1)} % du prix.</p>
<div class="card"><div class="tablewrap"><table><thead><tr><th>Situation</th><th>Frais estimés</th><th>Part du prix</th></tr></thead><tbody>
<tr><td>Ancien, département à 5 % (cas général)</td><td>{fr(t5)}&nbsp;€</td><td>{fr(t5/p*100,1)}&nbsp;%</td></tr>
<tr><td>Ancien, primo-accédant ou département à 4,5 %</td><td>{fr(t45)}&nbsp;€</td><td>{fr(t45/p*100,1)}&nbsp;%</td></tr>
<tr><td>Neuf (VEFA)</td><td>{fr(tn)}&nbsp;€</td><td>{fr(tn/p*100,1)}&nbsp;%</td></tr></tbody></table></div></div>
""" + AD + f"""
<h2>Détail des frais dans l'ancien</h2>
<div class="card"><div class="kv"><span>Droits de mutation (taxes)</span><b>{fr(d5)} €</b></div>
<div class="kv"><span>Émoluments du notaire (TTC)</span><b>{fr(e)} €</b></div>
<div class="kv"><span>Contribution de sécurité immobilière</span><b>{fr(c)} €</b></div>
<div class="kv"><span>Formalités et débours (estimation)</span><b>{fr(f)} €</b></div></div>
<p>Sur les {fr(t5)} € payés, {fr(d5)} € (soit {fr(d5/t5*100,0)} %) sont des taxes reversées au département, à la commune et à l'État. La rémunération du notaire, fixée par un barème national, ne représente que {fr(e)} € TTC.</p>
<p>Si vous achetez votre première résidence principale, vous échappez à la hausse des droits à 5 % : les frais tombent alors à environ {fr(t45)} €, soit {fr(t5-t45)} € d'économie. Dans le neuf, les droits de mutation sont réduits et les frais passent à environ {fr(tn)} €.</p>
<p>Pour un calcul avec votre département ou du mobilier déductible, utilisez notre <a href="frais-de-notaire.html">calculateur de frais de notaire</a>. Pour savoir si vous pouvez financer ce projet, testez votre <a href="capacite-emprunt.html">capacité d'emprunt</a>.</p>
<h2>Autres prix</h2><p>{voisins}</p>
<p class="note">Estimation indicative fondée sur les barèmes 2026. Seul votre notaire peut communiquer le montant définitif.</p>""",
     faq=[(f"Quels sont les frais de notaire pour {fr(p)} € ?",f"Environ {fr(t5)} € dans l'ancien (cas général), {fr(t45)} € pour un primo-accédant et {fr(tn)} € dans le neuf."),
          ("Les frais de notaire sont-ils négociables ?","Les taxes ne le sont pas. Le notaire peut seulement accorder une remise de 20 % au maximum sur la part de ses émoluments calculée au-delà de 100 000 €.")]))

# ---------- PAGES « EMPRUNTER X € SUR Y ANS » ----------
TAUX_D={15:3.45,20:3.60,25:3.70}
CAPITAUX=list(range(100000,400001,50000))
def cred_slug(c,y): return f"emprunter-{c}-euros-sur-{y}-ans"
for c in CAPITAUX:
    for y in (15,20,25):
        t=TAUX_D[y]; r=t/100/12; n=y*12; m=c*r/(1-(1+r)**-n); a=c*0.003/12; tot=m+a
        interets=m*n-c; revmin=tot/0.35
        autres=" · ".join(f'<a href="{cred_slug(c,yy)}.html">sur {yy} ans</a>' for yy in (15,20,25) if yy!=y)
        voisins=" · ".join(f'<a href="{cred_slug(v,y)}.html">{fr(v)} €</a>' for v in (c-50000,c+50000) if v in CAPITAUX)
        urls.append(page(cred_slug(c,y), f"Emprunter {fr(c)} € sur {y} ans : mensualité et salaire nécessaire",
         f"Pour emprunter {fr(c)} € sur {y} ans en 2026, comptez environ {fr(tot)} € par mois assurance comprise. Salaire nécessaire, coût total et intérêts.",
         f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="credit-immobilier.html">Crédit immobilier</a> › <span>{fr(c)} € sur {y} ans</span> <em class="upd">Mis à jour : novembre 2026</em></nav>
<h1>Emprunter {fr(c)} € sur {y} ans</h1>
<p class="lead">Au taux moyen de <b>{fr(t,2)} %</b> constaté en novembre 2026, la mensualité est d'environ <b>{fr(tot)} € par mois</b>, assurance comprise.</p>
<div class="card"><div class="kv"><span>Mensualité hors assurance</span><b>{fr(m)} €</b></div>
<div class="kv"><span>Assurance (0,30 % par an)</span><b>{fr(a)} €</b></div>
<div class="kv"><span>Coût total des intérêts</span><b>{fr(interets)} €</b></div>
<div class="kv"><span>Coût total de l'assurance</span><b>{fr(a*n)} €</b></div>
<div class="kv"><span>Revenus nets minimum (35 %)</span><b>{fr(revmin)} € / mois</b></div></div>
""" + AD + f"""
<h2>Quel salaire pour emprunter {fr(c)} € sur {y} ans ?</h2>
<p>Les banques limitent le taux d'endettement à 35 % des revenus nets, assurance comprise. Pour une mensualité de {fr(tot)} €, il faut donc des revenus d'au moins <b>{fr(revmin)} € net par mois</b> pour le foyer, sans autre crédit en cours.</p>
<p>Sur {y} ans, ce prêt vous coûtera environ {fr(interets+a*n)} € au total (intérêts et assurance), soit {fr((interets+a*n)/c*100,0)} % du montant emprunté. Allonger la durée baisse la mensualité mais augmente fortement ce coût : comparez avec {autres}.</p>
<p>Ces calculs utilisent un taux indicatif. Pour simuler votre propre taux et voir le tableau d'amortissement, utilisez notre <a href="credit-immobilier.html">simulateur de crédit immobilier</a>.</p>
<h2>Autres montants sur {y} ans</h2><p>{voisins}</p>
<p class="note">Taux moyens indicatifs hors assurance en novembre 2026 : {fr(TAUX_D[15],2)} % sur 15 ans, {fr(TAUX_D[20],2)} % sur 20 ans, {fr(TAUX_D[25],2)} % sur 25 ans. Votre taux réel dépend de votre profil et de votre banque.</p>""",
         faq=[(f"Quelle mensualité pour {fr(c)} € sur {y} ans ?",f"Environ {fr(tot)} € par mois avec une assurance à 0,30 %, au taux de {fr(t,2)} %."),
              (f"Quel salaire pour emprunter {fr(c)} € sur {y} ans ?",f"Au moins {fr(revmin)} € net par mois pour le foyer, pour respecter le plafond d'endettement de 35 %.")]))

# ---------- GUIDES ----------
GUIDES = _guides(fr, cotis, net, impot, notaire, PMSS, SMIC)
for g in GUIDES:
    autres = "".join(f'<li><a href="{h["slug"]}.html">{h["title"]}</a></li>' for h in GUIDES if h["slug"] != g["slug"])
    urls.append(page(g["slug"], g["title"], g["desc"],
     f"""<nav class="crumb"><a href="index.html">Accueil</a> › <a href="guides.html">Guides</a> › <span>{g["title"]}</span></nav>
<article class="guide"><h1>{g["title"]}</h1>
<p class="meta">Lecture : {g["minutes"]} min · Mis à jour en décembre 2026 · Rédaction SimulMalin</p>
{g["body"]}
<p class="cta"><a class="btn" href="{g["tool"]}.html">{g["tool_label"]} →</a></p>
<p class="note">Ce guide a une vocation pédagogique. Les montants sont calculés avec les barèmes 2026 et ne remplacent pas l'avis d'un professionnel (expert-comptable, notaire, avocat, conseiller bancaire).</p></article>
<h2>Autres guides</h2><ul class="guides">{autres}</ul>"""))
urls.append(page("guides", "Guides pratiques : salaire, impôts, immobilier, travail",
 "Nos guides expliquent pas à pas la fiche de paie, l'impôt sur le revenu, les frais de notaire, le crédit immobilier et la rupture conventionnelle.",
 """<h1>Guides pratiques</h1>
<p class="lead">Nos simulateurs donnent un chiffre ; nos guides expliquent d'où il vient. Chaque guide reprend les règles officielles 2026, avec des exemples calculés par les mêmes formules que nos outils.</p>
<div class="guide-list">""" + "".join(f'<a class="gcard" href="{g["slug"]}.html"><strong>{g["title"]}</strong><small>{g["desc"]}</small><em>{g["minutes"]} min de lecture</em></a>' for g in GUIDES) + "</div>"))

# ---------- ACCUEIL ----------

# ---------- PAGE « SIMULATEURS À INTÉGRER » ----------
urls.append(page("integrer-simulateurs", "Simulateurs gratuits à intégrer sur votre site – SimulMalin",
 "Ajoutez gratuitement nos simulateurs (salaire brut en net, frais de notaire, crédit, impôt, TVA, jours ouvrés…) sur votre site ou votre blog avec un simple code à copier.",
 """<nav class="crumb"><a href="index.html">Accueil</a> › <span>Simulateurs à intégrer</span></nav>
<h1>Simulateurs gratuits à intégrer sur votre site</h1>
<p class="lead">Blog, site d'agence immobilière, cabinet comptable, intranet RH, association : affichez nos calculateurs sur vos pages, gratuitement et sans inscription.</p>
<p>Chaque simulateur s'affiche dans un cadre, <b>sans publicité</b>, et reste à jour automatiquement quand les barèmes changent (SMIC, cotisations, impôt, frais de notaire). Copiez le code, collez-le dans votre page (bloc « HTML personnalisé » sur WordPress), c'est tout. En échange, nous vous demandons simplement de conserver le lien sous le cadre.</p>
""" + "".join(f'<h2>{t[2]}</h2><p>{t[3]} <a href="{t[0]}.html">Voir le simulateur</a> · <a href="embed-{t[0]}.html">Aperçu du cadre</a></p><textarea class="embed" readonly rows="4" aria-label="Code à copier : {t[2]}" onclick="this.select()">' + embed_code(t[0],t[2]).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;") + '</textarea>' for _,l in TOOLS for t in l if t[0] in EMBED) + """
<h2>Questions fréquentes</h2>
<p><b>Est-ce vraiment gratuit ?</b> Oui. Le cadre ne contient aucune publicité et aucun traceur. <b>Puis-je changer la hauteur ?</b> Oui, modifiez la valeur <code>height</code> du code (en pixels). <b>Une question, un simulateur à proposer ?</b> Écrivez-nous depuis la page <a href="contact.html">contact</a>.</p>"""))

urls.append(page("index", "SimulMalin : simulateurs gratuits salaire, notaire, crédit",
 "Calculateurs gratuits et instantanés : salaire brut en net, frais de notaire, mensualités de crédit immobilier. Simple, rapide, sans inscription.",
 """<section class="hero"><div><p class="kicker">Simulateurs indépendants · barèmes 2026 vérifiés</p>
<h1>Le bon chiffre, <em>avant</em> de signer.</h1>
<p class="lead">Salaire, achat immobilier, prêt, rupture de contrat : on fait le calcul avec vous, en détaillant chaque ligne et en citant nos sources.</p></div>
<div class="ticket live"><p>Essayez : votre salaire en net</p>
<label for="hb">Salaire brut mensuel</label><span class="suffix" data-s="€"><input id="hb" type="number" inputmode="decimal" value="2500"></span>
<div class="seg" role="radiogroup" aria-label="Statut"><button type="button" data-st="nc" aria-pressed="true">Non-cadre</button><button type="button" data-st="c" aria-pressed="false">Cadre</button><button type="button" data-st="fp" aria-pressed="false">Fonctionnaire</button></div>
<div class="l"><span>Cotisations</span><span id="hc">–</span></div>
<div class="l"><span>Net avant impôt</span><span class="t" id="hn">–</span></div>
<a href="salaire-brut-net.html">Calcul détaillé (mutuelle, impôt, annuel) →</a></div></section>
""" + "".join('<h2 class="cat"'+(' id="outils"' if i==0 else '')+'>'+c+'</h2><div class="grid">'+"".join(card(t) for t in l)+'</div>' for i,(c,l) in enumerate(TOOLS)) + """
<h2>Guides pratiques</h2><ul class="guides">""" + "".join(f'<li><a href="{g[0]}.html">{g[1]}</a></li>' for g in GUIDES_META) + """</ul>
<h2>Recherches populaires</h2><p class="chips">""" + "".join(f'<a href="{u}.html">{t}</a>' for u,t in [("salaire-2000-euros-brut-en-net","2 000 € brut en net"),("salaire-2500-euros-brut-en-net","2 500 € brut en net"),("salaire-3000-euros-brut-en-net","3 000 € brut en net"),("salaire-2000-euros-net-en-brut","2 000 € net en brut"),("frais-de-notaire-200000-euros","Frais de notaire 200 000 €"),("frais-de-notaire-300000-euros","Frais de notaire 300 000 €"),("emprunter-200000-euros-sur-25-ans","Emprunter 200 000 € sur 25 ans"),("emprunter-250000-euros-sur-20-ans","Emprunter 250 000 € sur 20 ans"),("capacite-emprunt","Combien puis-je emprunter ?"),("impot-sur-le-revenu","Calcul impôt 2026"),("jours-ouvres","Jours ouvrés 2027")]) + """</p>
<h2>Notre méthode</h2>
<div class="method"><p><b>Des barèmes officiels.</b> Chaque taux vient d'une source publique (Urssaf, service-public.gouv.fr, impots.gouv.fr) et la date de vérification figure en bas de page.</p>
<p><b>Un calcul qu'on peut refaire.</b> Nous affichons le détail ligne par ligne : vous voyez d'où vient chaque euro, et vous pouvez le vérifier vous-même.</p>
<p><b>Rien n'est enregistré.</b> Les montants que vous saisissez restent dans votre navigateur. Pas de compte, pas de formulaire, pas de rappel commercial.</p>
<p><b>Une erreur ?</b> Écrivez-nous à <a href="mailto:contact@simulmalin.fr">contact@simulmalin.fr</a> : nous corrigeons et indiquons la date de mise à jour.</p></div>""", script="""<script>""" + COTIS_JS + """
let hst='nc';const hb=document.getElementById('hb');
function h(){const b=+hb.value||0,c=cotis(b,hst);document.getElementById('hc').textContent='− '+eur(c);document.getElementById('hn').textContent=eur(b-c)}
hb.oninput=h;document.querySelectorAll('.seg button').forEach(x=>x.onclick=()=>{hst=x.dataset.st;document.querySelectorAll('.seg button').forEach(y=>y.setAttribute('aria-pressed',y===x));h()});h();
</script>"""))


page("a-propos","À propos de SimulMalin","SimulMalin est un site indépendant de simulateurs et de guides gratuits sur le salaire, l'impôt, l'immobilier et le droit du travail.",
 """<h1>À propos de SimulMalin</h1><div class="card guide">
<p>SimulMalin est un site indépendant, lancé en 2026, qui aide à faire les calculs d'argent du quotidien : salaire brut en net, impôt sur le revenu, frais de notaire, crédit immobilier, indemnité de rupture, jours ouvrés. Il est né d'un constat simple : ces règles sont publiques, mais elles sont éparpillées entre plusieurs sites officiels, rédigées dans un langage difficile, et rarement accompagnées d'exemples chiffrés.</p>
<h2>Ce que nous proposons</h2>
<p><b>Des simulateurs</b> qui donnent un résultat immédiat et détaillent chaque ligne du calcul, pour que vous puissiez le vérifier vous-même. <b>Des pages de référence</b> pour les montants les plus recherchés (par exemple « 2 500 € brut en net » ou « frais de notaire pour 300 000 € »), qui répondent directement à la question sans avoir à saisir quoi que ce soit. <b>Des <a href="guides.html">guides pratiques</a></b>, rédigés à la main, qui expliquent les règles derrière les chiffres : la fiche de paie, le barème de l'impôt, les étapes d'un achat immobilier, la rupture conventionnelle.</p>
<h2>Notre méthode</h2>
<ul>
<li><b>Des sources officielles uniquement.</b> Les taux et barèmes viennent de l'Urssaf, de service-public.gouv.fr, d'impots.gouv.fr, de Légifrance et de la Banque de France. Chaque outil cite ses sources et la date de leur dernière vérification.</li>
<li><b>Une seule formule pour tout le site.</b> Les exemples des guides et les pages de référence sont calculés par les mêmes formules que les simulateurs : un chiffre est toujours le même, où qu'il apparaisse.</li>
<li><b>Des mises à jour à chaque changement de règle</b> : loi de finances en début d'année, revalorisation du SMIC, nouveau plafond de la Sécurité sociale, changement des droits de mutation.</li>
<li><b>Des limites affichées.</b> Nos résultats sont des estimations : ils ne tiennent pas compte de toutes les situations particulières (convention collective, régime spécial, avantages en nature). Nous le précisons sous chaque calcul.</li>
</ul>
<h2>Vos données</h2>
<p>Les montants que vous saisissez restent dans votre navigateur : ils ne sont ni envoyés ni enregistrés. Il n'y a pas de compte à créer, pas de formulaire de contact commercial, pas de revente de données. Voir notre <a href="confidentialite.html">politique de confidentialité</a>.</p>
<h2>Comment le site est financé</h2>
<p>SimulMalin est gratuit. Il est financé par de la publicité affichée via Google AdSense, clairement séparée du contenu. Aucun annonceur, banque ou courtier n'influence nos calculs ni nos explications, et nous ne touchons aucune commission sur les produits financiers.</p>
<h2>Signaler une erreur</h2>
<p>Une règle a changé, un calcul vous semble faux, une situation n'est pas couverte ? Écrivez à <a href="mailto:contact@simulmalin.fr">contact@simulmalin.fr</a>. Nous vérifions chaque signalement, corrigeons le site et mettons à jour la date de vérification de la page concernée.</p>
</div>""")
page("contact","Contact – SimulMalin","Contactez l'équipe SimulMalin pour signaler une erreur, proposer un nouveau simulateur ou toute autre demande.",
 """<h1>Contact</h1><div class="card"><p>Une erreur dans un calcul, une idée de nouveau simulateur, une demande de partenariat ? Écrivez-nous :</p>
<p class="big" style="font-size:1.3rem"><a href="mailto:contact@simulmalin.fr">contact@simulmalin.fr</a></p><p class="note">Nous répondons généralement sous 48 heures ouvrées.</p></div>""")

# ---------- LÉGAL ----------
page("mentions-legales","Mentions légales – SimulMalin","Mentions légales du site SimulMalin.",
 """<h1>Mentions légales</h1><div class="card"><p><b>Éditeur du site :</b> SimulMalin. Contact : <a href="mailto:contact@simulmalin.fr">contact@simulmalin.fr</a>.</p>
<p><b>Directeur de la publication :</b> l'équipe SimulMalin, joignable à la même adresse.</p>
<p><b>Propriété intellectuelle :</b> les textes et outils de ce site sont la propriété de SimulMalin. Toute reproduction sans autorisation est interdite.</p><p><b>Hébergeur :</b> GitHub, Inc. (GitHub Pages), 88 Colin P. Kelly Jr. Street, San Francisco, CA 94107, États-Unis.</p>
<p><b>Responsabilité :</b> les calculs proposés sont fournis à titre indicatif. Ils ne constituent ni un conseil juridique, ni un conseil financier.</p></div>""")
page("confidentialite","Confidentialité et cookies – SimulMalin","Politique de confidentialité et de cookies de SimulMalin.",
 """<h1>Confidentialité et cookies</h1><div class="card"><p>Les données saisies dans nos calculateurs restent dans votre navigateur et ne sont jamais transmises à nos serveurs.</p>
<p>Ce site affiche de la publicité via des partenaires (par exemple Google AdSense) qui peuvent déposer des cookies pour personnaliser les annonces. Conformément au RGPD, votre consentement est demandé via le bandeau de gestion des cookies, et vous pouvez le retirer à tout moment.</p>
<p>Pour toute question : contact@simulmalin.fr.</p></div>""")

urls += [f"{DOMAIN}/a-propos.html", f"{DOMAIN}/contact.html"]
SEARCH_JS = r"""
(function(){var P=__PAGES__;var q=document.getElementById('q'),r=document.getElementById('sr');if(!q)return;
function n(s){return s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/(\d)[\s\u00a0\u202f](?=\d{3}\b)/g,'$1')}
P.forEach(function(p){p.k=n(p.t+' '+p.d+' '+p.u.replace(/-/g,' '));p.h=n(p.t+' '+p.u.replace(/-/g,' '))});
function show(){var w=n(q.value).split(/\s+/).filter(Boolean);if(!w.length){r.innerHTML='';r.className='';return}
var res=P.filter(function(p){return w.every(function(x){return p.k.indexOf(x)>=0})}).sort(function(a,b){return w.filter(function(x){return b.h.indexOf(x)>=0}).length-w.filter(function(x){return a.h.indexOf(x)>=0}).length}).slice(0,8);
r.className='open';r.innerHTML=res.length?res.map(function(p){return '<a href="'+p.u+'"><b>'+p.t+'</b><small>'+p.d+'</small></a>'}).join(''):'<p>Aucun résultat. Essayez « salaire », « notaire » ou « crédit ».</p>'}
q.addEventListener('input',show);q.addEventListener('focus',show);
document.addEventListener('click',function(e){if(!e.target.closest('.search')){r.innerHTML='';r.className=''}});
q.addEventListener('keydown',function(e){if(e.key==='Enter'){var a=r.querySelector('a');if(a)location.href=a.getAttribute('href')}if(e.key==='Escape'){q.value='';show()}});})();
"""
open(os.path.join(ROOT,"search.js"),"w",encoding="utf-8").write(SEARCH_JS.replace("__PAGES__", json.dumps(PAGES, ensure_ascii=False)))
open(os.path.join(ROOT,"sitemap.xml"),"w").write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+"".join(f"<url><loc>{u}</loc></url>" for u in urls)+"</urlset>\n")
open(os.path.join(ROOT,"robots.txt"),"w").write(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
open(os.path.join(ROOT,"ads.txt"),"w").write("google.com, pub-5054730715284709, DIRECT, f08c47fec0942fa0\n")
print("ok", len(urls))
