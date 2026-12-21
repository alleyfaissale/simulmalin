# Guides pratiques de SimulMalin : articles de fond rédigés à la main.
# Les montants des exemples sont calculés par les mêmes fonctions que les simulateurs (build.py),
# pour que les guides et les outils donnent toujours les mêmes chiffres.

def guides(fr, cotis, net, impot, notaire, PMSS, SMIC):
    G = []
    def add(slug, title, desc, tool, tool_label, minutes, body):
        G.append(dict(slug=slug, title=title, desc=desc, tool=tool, tool_label=tool_label, minutes=minutes, body=body))

    # ---------------------------------------------------------------- fiche de paie
    b = 2500; t1 = min(b, PMSS)
    l_vp, l_vd = 0.069*t1, 0.004*b
    l_ar, l_ceg = 0.0315*t1, 0.0086*t1
    l_csgd, l_csgn = 0.068*0.9825*b, 0.029*0.9825*b
    tot = cotis(b, 'nc'); n = net(b, 'nc')
    imposable = n + l_csgn
    pas = 0.035
    add("guide-lire-sa-fiche-de-paie",
        "Comment lire sa fiche de paie, ligne par ligne",
        "Brut, cotisations, CSG, net imposable, prélèvement à la source : un bulletin de salaire 2026 expliqué ligne par ligne avec un exemple chiffré.",
        "salaire-brut-net", "Calculer mon salaire net", 7, f"""
<p class="lead">Un bulletin de salaire compte souvent plus de trente lignes. Bonne nouvelle : seules une dizaine comptent vraiment pour comprendre ce que vous touchez. Voici comment les lire, avec l'exemple d'un salarié non-cadre payé {fr(b)} € brut par mois en 2026.</p>

<h2>1. Le haut du bulletin : qui, quand, combien d'heures</h2>
<p>L'en-tête identifie l'employeur (nom, adresse, numéro SIRET, code APE), le salarié (emploi, coefficient, date d'entrée) et la convention collective applicable. Vérifiez surtout deux choses : la <b>période de paie</b> et la <b>convention collective</b>. C'est elle qui fixe vos primes, votre préavis ou votre indemnité de licenciement si elle est plus favorable que la loi.</p>
<p>Juste en dessous figure le salaire de base : pour un temps plein, il est calculé sur 151,67 heures par mois (35 heures × 52 semaines ÷ 12). Les heures supplémentaires, primes et absences viennent s'ajouter ou se retrancher pour former le <b>salaire brut</b>.</p>

<h2>2. Les cotisations salariales : ce qui part entre le brut et le net</h2>
<p>Depuis la simplification du bulletin, les cotisations sont regroupées par risque. Le salarié ne paie plus de cotisation chômage ni de cotisation maladie (hors Alsace-Moselle) : ces lignes n'apparaissent que dans la colonne « part employeur ». Pour {fr(b)} € brut, voici ce que le salarié paie réellement :</p>
<div class="tablewrap"><table><thead><tr><th>Ligne du bulletin</th><th>Taux 2026</th><th>Montant</th></tr></thead><tbody>
<tr><td>Retraite de base, plafonnée</td><td>6,90 %</td><td>{fr(l_vp,2)} €</td></tr>
<tr><td>Retraite de base, déplafonnée</td><td>0,40 %</td><td>{fr(l_vd,2)} €</td></tr>
<tr><td>Retraite complémentaire Agirc-Arrco, tranche 1</td><td>3,15 %</td><td>{fr(l_ar,2)} €</td></tr>
<tr><td>Contribution d'équilibre général (CEG)</td><td>0,86 %</td><td>{fr(l_ceg,2)} €</td></tr>
<tr><td>CSG déductible</td><td>6,80 % sur 98,25 % du brut</td><td>{fr(l_csgd,2)} €</td></tr>
<tr><td>CSG non déductible et CRDS</td><td>2,90 % sur 98,25 % du brut</td><td>{fr(l_csgn,2)} €</td></tr>
<tr><td><b>Total des cotisations salariales</b></td><td>environ {fr(tot/b*100,1)} %</td><td><b>{fr(tot,2)} €</b></td></tr>
</tbody></table></div>
<p>Le mot « plafonnée » signifie que le taux ne s'applique qu'à la part du salaire inférieure au plafond mensuel de la Sécurité sociale ({fr(PMSS)} € en 2026). Au-dessus, d'autres taux prennent le relais (tranche 2 de l'Agirc-Arrco), ce qui explique que le pourcentage de cotisations varie un peu selon le salaire.</p>

<h2>3. Le net à payer avant impôt</h2>
<p>Brut moins cotisations salariales donne le <b>net à payer avant impôt sur le revenu</b> : ici {fr(n,2)} €. Si votre entreprise a une mutuelle obligatoire, la part salariale (souvent 20 à 60 € par mois) est aussi retirée à ce stade. C'est ce montant que les simulateurs appellent « salaire net ».</p>

<h2>4. Le net imposable : pourquoi il est plus élevé que le net</h2>
<p>Le <b>net imposable</b> sert de base à l'impôt sur le revenu. Il est supérieur au net à payer, car la CSG non déductible et la CRDS ({fr(l_csgn,2)} € dans notre exemple) restent imposables même si vous ne les touchez pas. La part de mutuelle payée par l'employeur s'y ajoute aussi. Dans notre exemple, le net imposable s'élève à environ {fr(imposable,2)} € sans mutuelle.</p>
<p>C'est le cumul annuel de ce net imposable, visible en bas du bulletin de décembre, qui est prérempli sur votre déclaration de revenus au printemps.</p>

<h2>5. Le prélèvement à la source</h2>
<p>L'impôt est retenu directement sur le salaire : le bulletin affiche la base (le net imposable), le taux transmis par l'administration fiscale et le montant prélevé. Avec un taux de {fr(pas*100,1)} %, notre salarié se verrait prélever {fr(imposable*pas,2)} €. Le taux est personnel : votre employeur ne connaît pas vos autres revenus et applique seulement celui que lui communique l'administration. Notre guide sur <a href="guide-prelevement-a-la-source.html">le prélèvement à la source</a> explique comment le modifier.</p>

<h2>6. Le net payé et le montant net social</h2>
<p>La dernière ligne, en gras, est le <b>net payé</b> : ce qui arrive sur votre compte. Dans notre exemple, {fr(n - imposable*pas,2)} €. Juste au-dessus, une ligne « montant net social » est obligatoire depuis 2023 : c'est le chiffre à déclarer à la CAF pour la prime d'activité ou le RSA, ce qui évite de devoir le recalculer.</p>

<h2>Les vérifications qui valent le coup</h2>
<ul>
<li><b>Le taux horaire</b> : il ne peut pas être inférieur au SMIC ({fr(SMIC,2)} € brut par mois pour 35 heures en 2026) ni au minimum de votre convention collective.</li>
<li><b>Les heures supplémentaires</b> : elles sont majorées de 25 % pour les huit premières heures de la semaine, puis de 50 %, sauf accord d'entreprise différent.</li>
<li><b>Les congés payés</b> : le compteur indique les jours acquis et pris. Un écart persistant se règle plus facilement tout de suite qu'au départ de l'entreprise.</li>
<li><b>Le cumul annuel</b> : comparez le net imposable cumulé avec celui prérempli sur votre déclaration d'impôt.</li>
</ul>
<p>Conservez vos bulletins de salaire sans limite de durée : ils servent de preuve pour le calcul de votre retraite. Pour refaire le calcul avec votre propre salaire, utilisez notre <a href="salaire-brut-net.html">calculateur de salaire brut en net</a>.</p>""")

    # ---------------------------------------------------------------- brut / net
    exemples = [2000, 3000, 5000]
    rows = "".join(f"<tr><td>{fr(x)} €</td><td>{fr(net(x,'nc'))} €</td><td>{fr(net(x,'c'))} €</td><td>{fr(net(x,'fp'))} €</td></tr>" for x in exemples)
    add("guide-salaire-brut-net-difference",
        "Salaire brut, net, net imposable : quelles différences ?",
        "Pourquoi le net vaut environ 78 % du brut, ce qui change entre cadre, non-cadre et fonctionnaire, et comment passer de l'un à l'autre en 2026.",
        "salaire-brut-net", "Convertir mon salaire", 5, f"""
<p class="lead">Une offre d'emploi parle en brut annuel, votre banque regarde votre net mensuel, et votre déclaration d'impôt affiche encore un autre chiffre. Voici à quoi correspond chacun, et comment passer de l'un à l'autre sans se tromper.</p>

<h2>Le salaire brut : le montant du contrat</h2>
<p>Le brut est la rémunération prévue par votre contrat de travail, avant toute retenue. C'est lui qui sert de référence pour les négociations, les augmentations et la plupart des droits (indemnités, congés payés). En France, il s'exprime le plus souvent en brut annuel dans les offres d'emploi, et en brut mensuel sur le bulletin de paie.</p>
<p>À ne pas confondre avec le <b>coût employeur</b> (ou « super brut »), qui ajoute les cotisations patronales : pour un salaire proche du SMIC, elles sont fortement allégées, alors qu'elles représentent environ 40 à 45 % du brut pour les salaires plus élevés.</p>

<h2>Le salaire net : ce que vous percevez avant impôt</h2>
<p>Le net (ou « net avant impôt ») est le brut diminué des cotisations salariales : retraite de base, retraite complémentaire, CSG et CRDS. Pour un salarié du privé, ces retenues représentent environ 21 à 23 % du brut. On retient souvent la règle simple : <b>net ≈ brut × 0,78</b> pour un salarié du privé.</p>
<div class="tablewrap"><table><thead><tr><th>Brut mensuel</th><th>Net non-cadre</th><th>Net cadre</th><th>Net fonctionnaire*</th></tr></thead><tbody>{rows}</tbody></table></div>
<p class="note">Estimations 2026 avant impôt et hors mutuelle. *Fonctionnaire titulaire avec des primes égales à 20 % du brut.</p>

<h2>Cadre ou non-cadre : une différence minime</h2>
<p>Contrairement à une idée répandue, un cadre et un non-cadre paient presque les mêmes cotisations sous le plafond de la Sécurité sociale ({fr(PMSS)} € brut par mois en 2026). Depuis la fusion des régimes Agirc et Arrco en 2019, la seule différence est la cotisation APEC de 0,024 %, soit moins d'un euro par mois. L'écart vient plutôt de la prévoyance, obligatoire pour les cadres et souvent plus chère.</p>

<h2>Fonctionnaire : un calcul différent</h2>
<p>Un fonctionnaire titulaire cotise sur son traitement indiciaire (pension civile ou CNRACL à 11,10 %) et sur ses primes (retraite additionnelle à 5 %, dans la limite de 20 % du traitement). Comme ses primes cotisent moins, le net est souvent un peu plus élevé qu'un salarié du privé au même brut. Le rapport net/brut dépend donc beaucoup de la part des primes.</p>

<h2>Le net imposable : la base de l'impôt</h2>
<p>Le net imposable est un peu plus élevé que le net, car il réintègre la CSG non déductible et la CRDS (2,90 % de 98,25 % du brut) ainsi que la part patronale de la mutuelle. C'est ce montant qui figure sur votre déclaration et sert à calculer le <a href="guide-prelevement-a-la-source.html">prélèvement à la source</a>. Notre guide <a href="guide-lire-sa-fiche-de-paie.html">pour lire sa fiche de paie</a> détaille chacune de ces lignes.</p>

<h2>Le net après impôt : ce qui arrive sur le compte</h2>
<p>Enfin, le net payé est le net avant impôt diminué du prélèvement à la source. Pour un célibataire sans enfant gagnant {fr(3000)} € brut par mois, l'impôt représente environ {fr(impot(net(3000,'nc')*12*1.04)[0]/12)} € par mois en 2026, selon notre <a href="impot-sur-le-revenu.html">simulateur d'impôt</a>.</p>

<h2>Passer du mensuel à l'annuel</h2>
<p>Multipliez le mensuel par 12, ou par 13 si vous touchez un treizième mois. Attention aux offres exprimées « sur 13 mois » : 39 000 € brut annuel sur 13 mois font 3 000 € brut par mois, mais 3 250 € sur 12 mois. Pour un taux horaire, divisez le mensuel par 151,67 heures pour un temps plein.</p>""")

    # ---------------------------------------------------------------- prélèvement à la source
    r30, _, _ = impot(30000)
    add("guide-prelevement-a-la-source",
        "Prélèvement à la source : comment fonctionne votre taux",
        "Taux personnalisé, neutre ou individualisé, mise à jour en septembre, modulation en cours d'année : tout comprendre au prélèvement à la source en 2026.",
        "impot-sur-le-revenu", "Estimer mon impôt", 6, f"""
<p class="lead">Depuis 2019, l'impôt sur le revenu est retenu chaque mois sur le salaire. Ce n'est pas un nouvel impôt : c'est une nouvelle façon de le payer. Le principal est de comprendre d'où vient votre taux, et quand il vaut la peine de le changer.</p>

<h2>D'où vient votre taux ?</h2>
<p>L'administration fiscale calcule un <b>taux personnalisé</b> à partir de votre dernière déclaration de revenus : c'est le rapport entre l'impôt dû et les revenus imposables du foyer. Ce taux est transmis à votre employeur, à votre caisse de retraite ou à France Travail, qui l'appliquent au revenu net imposable de chaque mois.</p>
<p>Il est mis à jour une fois par an : le taux issu de la déclaration du printemps s'applique à partir des salaires de <b>septembre</b>, jusqu'au mois d'août suivant. Un changement de situation entre-temps n'est donc pas pris en compte automatiquement.</p>

<h2>Les trois options de taux</h2>
<ul>
<li><b>Taux personnalisé</b> (par défaut) : le même taux pour les deux membres d'un couple, calculé sur l'ensemble des revenus du foyer.</li>
<li><b>Taux individualisé</b> : utile quand les revenus d'un couple sont très différents. Chacun paie selon ses propres revenus, mais le total prélevé pour le foyer reste le même.</li>
<li><b>Taux neutre (non personnalisé)</b> : votre employeur applique un taux issu d'une grille officielle, qui ne dépend que de votre salaire. Vous ne révélez ainsi rien des autres revenus du foyer, mais si ce taux est trop faible, vous devez verser chaque mois la différence directement à l'administration.</li>
</ul>

<h2>Quand modifier son taux ?</h2>
<p>Vous pouvez demander une modification à tout moment dans votre espace particulier sur impots.gouv.fr, rubrique « Gérer mon prélèvement à la source ». Elle est utile notamment :</p>
<ul>
<li>après un mariage, un PACS, une séparation ou une naissance, qui changent le nombre de parts : la déclaration du changement est obligatoire dans les 60 jours ;</li>
<li>en cas de forte baisse ou hausse de revenus (perte d'emploi, création d'entreprise, retraite) : une baisse n'est acceptée que si l'écart avec le taux actuel est significatif ;</li>
<li>au premier emploi, pour éviter le taux neutre si vous savez que vous serez peu imposé.</li>
</ul>

<h2>Le solde de septembre</h2>
<p>Le prélèvement de l'année N repose sur des revenus anciens. La déclaration du printemps N+1 permet de calculer l'impôt exact, puis l'administration compare avec ce qui a été prélevé. En cas de trop-perçu, le remboursement arrive fin juillet. S'il manque de l'argent, le solde est prélevé en septembre, ou en quatre fois de septembre à décembre s'il dépasse 300 €.</p>
<p>Les réductions et crédits d'impôt (emploi à domicile, garde d'enfants, dons) ne sont pas pris en compte dans le taux. Une avance de 60 % est versée mi-janvier pour les dépenses récurrentes, et le reste lors du solde.</p>

<h2>Un exemple chiffré</h2>
<p>Un célibataire sans enfant déclare {fr(30000)} € de salaires nets imposables. Après l'abattement forfaitaire de 10 %, son impôt 2026 est d'environ {fr(r30)} €, soit un taux de prélèvement proche de {fr(r30/30000*100,1)} %. Chaque mois, sur un net imposable de {fr(2500)} €, environ {fr(2500*r30/30000)} € sont retenus. Pour faire le calcul avec votre situation, utilisez notre <a href="impot-sur-le-revenu.html">simulateur d'impôt sur le revenu</a>, puis lisez notre guide sur <a href="guide-tranches-impot-sur-le-revenu.html">les tranches d'imposition</a>.</p>""")

    # ---------------------------------------------------------------- tranches IR
    ex = [(25000,False,0),(40000,False,0),(60000,True,2)]
    exr = ""
    for s, cpl, enf in ex:
        i, rimp, parts = impot(s if not cpl else s/2, s/2 if cpl else 0, 0, cpl, enf)
        exr += f"<tr><td>{'Couple' if cpl else 'Célibataire'}{', '+str(enf)+' enfants' if enf else ''}</td><td>{fr(s)} €</td><td>{fr(parts,1)}</td><td>{fr(i)} €</td><td>{fr(i/s*100,1)} %</td></tr>"
    i40, r40, _ = impot(40000)
    add("guide-tranches-impot-sur-le-revenu",
        "Tranches d'impôt 2026 : comment marche vraiment le barème",
        "Barème progressif, taux marginal et taux moyen, quotient familial, décote : comprendre le calcul de l'impôt sur le revenu 2026 avec des exemples.",
        "impot-sur-le-revenu", "Calculer mon impôt", 7, f"""
<p class="lead">« Je vais passer dans la tranche supérieure, je vais gagner moins » : c'est l'idée reçue la plus tenace sur l'impôt. Elle est fausse. Voici comment fonctionne réellement le barème 2026, appliqué aux revenus de 2025.</p>

<h2>Le barème 2026</h2>
<div class="tablewrap"><table><thead><tr><th>Revenu imposable par part</th><th>Taux</th></tr></thead><tbody>
<tr><td>Jusqu'à 11 600 €</td><td>0 %</td></tr><tr><td>De 11 601 € à 29 579 €</td><td>11 %</td></tr>
<tr><td>De 29 580 € à 84 577 €</td><td>30 %</td></tr><tr><td>De 84 578 € à 181 917 €</td><td>41 %</td></tr>
<tr><td>Au-delà de 181 917 €</td><td>45 %</td></tr></tbody></table></div>

<h2>Chaque taux ne s'applique qu'à une tranche</h2>
<p>L'impôt est <b>progressif par tranche</b> : on découpe le revenu, et chaque morceau est taxé à son propre taux. Prenons un célibataire qui déclare {fr(40000)} € de salaires. Après l'abattement de 10 %, son revenu imposable est de {fr(r40)} € :</p>
<ul>
<li>les 11 600 premiers euros ne sont pas imposés ;</li>
<li>la part entre 11 600 € et 29 579 € est taxée à 11 %, soit {fr((29579-11600)*0.11)} € ;</li>
<li>la part au-delà, soit {fr(r40-29579)} €, est taxée à 30 %, soit {fr((r40-29579)*0.30)} €.</li>
</ul>
<p>Total : environ {fr(i40)} € d'impôt. Son <b>taux marginal</b> est de 30 % (le taux de sa dernière tranche), mais son <b>taux moyen</b> n'est que de {fr(i40/40000*100,1)} % de ses salaires. Une augmentation de 100 € ne lui coûtera que 27 € d'impôt (30 % de 90 € après abattement) : on ne perd jamais d'argent en gagnant plus.</p>

<h2>Le quotient familial</h2>
<p>Le revenu est divisé par le nombre de <b>parts</b> du foyer avant d'appliquer le barème : 1 part pour une personne seule, 2 pour un couple marié ou pacsé, une demi-part pour chacun des deux premiers enfants, puis une part entière à partir du troisième. Un parent isolé obtient une demi-part supplémentaire.</p>
<p>L'avantage procuré par les demi-parts liées aux enfants est plafonné : 1 807 € par demi-part en 2026. Ce plafond ne concerne que les foyers aux revenus élevés.</p>

<h2>La décote pour les petits impôts</h2>
<p>Si l'impôt brut est inférieur à 1 982 € (célibataire) ou 3 277 € (couple), une décote le réduit. Elle est égale à 897 € (ou 1 483 € pour un couple) moins 45,25 % de l'impôt brut. Enfin, un impôt inférieur à 61 € n'est pas mis en recouvrement.</p>

<h2>Quelques exemples</h2>
<div class="tablewrap"><table><thead><tr><th>Foyer</th><th>Salaires déclarés</th><th>Parts</th><th>Impôt 2026</th><th>Taux moyen</th></tr></thead><tbody>{exr}</tbody></table></div>
<p class="note">Salaires nets imposables, abattement de 10 % appliqué, sans réduction ni crédit d'impôt.</p>

<h2>Ce qui n'apparaît pas dans le barème</h2>
<p>Les réductions et crédits d'impôt (dons, emploi à domicile, frais de garde) viennent en déduction après le calcul. Les revenus du capital sont en principe taxés à part, avec la flat tax de 30 %. Pour faire le calcul complet avec votre situation, utilisez notre <a href="impot-sur-le-revenu.html">simulateur d'impôt sur le revenu</a> ; pour comprendre comment cet impôt est prélevé, lisez notre guide sur <a href="guide-prelevement-a-la-source.html">le prélèvement à la source</a>.</p>""")

    # ---------------------------------------------------------------- frais de notaire
    P = 250000
    d5, e5, c5, f5, t5 = notaire(P, 0.0631850)
    d45, _, _, _, t45 = notaire(P, 0.0580665)
    dn, en, cn, fn, tn = notaire(P, 0.00715)
    meub = 10000
    _, _, _, _, tm = notaire(P - meub, 0.0631850)
    add("guide-frais-de-notaire-explication",
        "Frais de notaire : à quoi servent-ils et comment les réduire",
        "Droits de mutation, émoluments, débours : la composition des frais de notaire en 2026, la différence entre ancien et neuf, et les moyens légaux de payer moins.",
        "frais-de-notaire", "Calculer mes frais de notaire", 6, f"""
<p class="lead">On les appelle « frais de notaire », mais le notaire n'en garde qu'une petite partie. Pour un appartement ancien à {fr(P)} €, l'acheteur paie environ {fr(t5)} € en plus du prix. Voici où va cet argent, et comment le réduire légalement.</p>

<h2>Ce que contiennent les frais de notaire</h2>
<div class="tablewrap"><table><thead><tr><th>Poste</th><th>Bénéficiaire</th><th>Ancien, {fr(P)} €</th></tr></thead><tbody>
<tr><td>Droits de mutation (taxe départementale, communale et frais d'assiette)</td><td>Département, commune, État</td><td>{fr(d5)} €</td></tr>
<tr><td>Émoluments du notaire (barème national, TVA incluse)</td><td>Notaire</td><td>{fr(e5)} €</td></tr>
<tr><td>Contribution de sécurité immobilière (0,10 %)</td><td>État</td><td>{fr(c5)} €</td></tr>
<tr><td>Débours et formalités (cadastre, urbanisme, état hypothécaire…)</td><td>Divers organismes</td><td>environ {fr(f5)} €</td></tr>
<tr><td><b>Total</b></td><td></td><td><b>{fr(t5)} €</b>, soit {fr(t5/P*100,1)} %</td></tr></tbody></table></div>
<p>Près de 80 % de la somme sont donc des <b>taxes</b>. Les émoluments du notaire sont fixés par un barème national dégressif : ils ne dépendent pas du notaire choisi, même si une remise de 20 % maximum est possible sur la part du prix qui dépasse 100 000 €.</p>

<h2>Pourquoi le taux dépend du département</h2>
<p>Depuis le 1er avril 2025, les départements peuvent porter leur taxe de 4,5 % à 5 % pendant trois ans. En 2026, la grande majorité l'a fait, ce qui porte les droits de mutation à environ 6,32 % du prix. Les <b>primo-accédants</b> qui achètent leur résidence principale ne paient pas cette hausse : dans notre exemple, ils économisent environ {fr(t5-t45)} €.</p>

<h2>Ancien ou neuf : un écart considérable</h2>
<p>Dans le neuf (logement de moins de cinq ans vendu pour la première fois), le prix inclut la TVA à 20 % et les droits de mutation tombent à environ 0,7 %. Les frais totaux sont alors d'environ {fr(tn)} € pour {fr(P)} €, soit {fr(tn/P*100,1)} % du prix, contre {fr(t5/P*100,1)} % dans l'ancien. Cet avantage est en partie compensé par un prix au mètre carré plus élevé.</p>

<h2>Trois moyens légaux de payer moins</h2>
<ul>
<li><b>Déduire le mobilier</b> : cuisine équipée, électroménager ou meubles vendus avec le logement peuvent être listés à part dans l'acte, et ne sont pas soumis aux droits de mutation. Avec {fr(meub)} € de mobilier justifié, les frais passent de {fr(t5)} € à environ {fr(tm)} €. Le montant doit rester réaliste : l'administration peut le contester.</li>
<li><b>Sortir les frais d'agence du prix</b> : quand ils sont à la charge de l'acheteur et mentionnés séparément, ils ne supportent pas les droits de mutation.</li>
<li><b>Négocier les émoluments</b> : la remise de 20 % sur la part au-dessus de 100 000 € reste rare, mais elle peut être demandée.</li>
</ul>

<h2>Quand les payer ?</h2>
<p>Un acompte est souvent demandé à la signature du compromis, et le solde est réglé à la signature de l'acte authentique. Les banques financent rarement ces frais : prévoyez-les dans votre apport. Pour connaître le montant exact pour votre achat, utilisez notre <a href="frais-de-notaire.html">simulateur de frais de notaire</a>, et lisez notre guide sur <a href="guide-acheter-son-premier-logement.html">les étapes d'un premier achat</a>.</p>""")

    # ---------------------------------------------------------------- premier achat
    add("guide-acheter-son-premier-logement",
        "Acheter son premier logement : les étapes, du budget aux clés",
        "Budget, apport, offre d'achat, compromis, prêt, acte authentique : les étapes d'un premier achat immobilier en 2026, avec les délais légaux à connaître.",
        "capacite-emprunt", "Calculer ma capacité d'emprunt", 8, f"""
<p class="lead">Entre la première visite et la remise des clés, il faut compter en moyenne trois à quatre mois. Voici les étapes d'un premier achat immobilier dans l'ordre, avec les délais que la loi vous garantit.</p>

<h2>1. Fixer son budget avant de visiter</h2>
<p>Votre budget dépend de trois éléments : vos revenus, votre apport et la durée du prêt. Les banques appliquent la règle du Haut Conseil de stabilité financière : les mensualités de tous vos crédits, assurance comprise, ne doivent pas dépasser <b>35 % de vos revenus nets</b>, sur 25 ans maximum. Notre guide sur <a href="guide-taux-endettement-35.html">le taux d'endettement</a> détaille ce calcul.</p>
<p>L'apport sert surtout à payer les <a href="guide-frais-de-notaire-explication.html">frais de notaire</a> et les frais de garantie : visez au moins 10 % du prix. Faites-vous ensuite établir une attestation de financement par votre banque ou un courtier : elle rend votre offre bien plus crédible auprès des vendeurs.</p>

<h2>2. Visiter avec méthode</h2>
<p>Au-delà du coup de cœur, vérifiez les points qui coûtent cher : le diagnostic de performance énergétique (un logement classé G ne peut plus être mis en location depuis 2025), la toiture, l'électricité, l'humidité. En copropriété, demandez les trois derniers procès-verbaux d'assemblée générale : ils révèlent les gros travaux votés ou à venir, et le montant des charges.</p>

<h2>3. Faire une offre d'achat</h2>
<p>L'offre se fait par écrit, avec un prix et une durée de validité (souvent une semaine). Si le vendeur l'accepte, la vente est en principe conclue sur le prix, mais l'acheteur ne s'engage vraiment qu'au compromis. Vous ne devez verser aucune somme à ce stade.</p>

<h2>4. Signer le compromis de vente</h2>
<p>Le compromis (ou promesse de vente) est signé chez le notaire ou l'agent immobilier, généralement deux à quatre semaines après l'offre. Il contient les <b>conditions suspensives</b>, en particulier l'obtention du prêt : si votre crédit est refusé dans le délai prévu, vous récupérez votre dépôt de garantie (habituellement 5 à 10 % du prix).</p>
<p>Après la signature, vous disposez d'un <b>délai de rétractation de 10 jours</b>, pendant lequel vous pouvez renoncer sans justification ni frais.</p>

<h2>5. Obtenir le prêt</h2>
<p>Vous avez en général 45 à 60 jours pour obtenir votre financement. Comparez au moins trois offres, en regardant le TAEG (qui inclut assurance, garantie et frais de dossier) plutôt que le seul taux nominal. L'assurance emprunteur peut être déléguée à un autre assureur et changée à tout moment depuis la loi Lemoine, ce qui permet souvent d'économiser plusieurs milliers d'euros.</p>
<p>Quand la banque vous envoie l'offre de prêt, la loi impose un <b>délai de réflexion de 10 jours</b> : vous ne pouvez pas l'accepter avant le onzième jour.</p>

<h2>6. Signer l'acte authentique</h2>
<p>La signature définitive a lieu chez le notaire, environ trois mois après le compromis. La banque verse les fonds au notaire, vous réglez le solde de l'apport et des frais, et vous recevez les clés. Faites une dernière visite du logement juste avant la signature pour vérifier son état.</p>

<h2>Les aides à connaître</h2>
<ul>
<li><b>Le prêt à taux zéro (PTZ)</b> : réservé aux primo-accédants sous conditions de ressources, il finance une partie de l'achat sans intérêts.</li>
<li><b>Le prêt Action Logement</b> : jusqu'à 30 000 € à taux réduit pour certains salariés du privé.</li>
<li><b>Les droits de mutation réduits</b> : les primo-accédants ne paient pas la hausse de 0,5 point votée par la plupart des départements.</li>
</ul>
<p>Pour estimer votre budget, commencez par notre <a href="capacite-emprunt.html">calculateur de capacité d'emprunt</a>, puis simulez vos mensualités avec le <a href="credit-immobilier.html">simulateur de crédit immobilier</a>.</p>""")

    # ---------------------------------------------------------------- endettement
    rev = 4000; mmax = rev*0.35
    def capital(m, taux, ans):
        i = taux/12; n = ans*12
        return m*(1-(1+i)**-n)/i
    c20 = capital(mmax*0.93, 0.036, 20); c25 = capital(mmax*0.93, 0.037, 25)
    add("guide-taux-endettement-35",
        "Taux d'endettement de 35 % : comment les banques le calculent",
        "La règle des 35 % du HCSF, le calcul du taux d'endettement, le reste à vivre et les exceptions : ce que regarde vraiment votre banque en 2026.",
        "capacite-emprunt", "Calculer ma capacité d'emprunt", 5, f"""
<p class="lead">C'est le premier chiffre que regarde votre banquier. Depuis 2022, le taux d'endettement maximal de 35 % n'est plus une simple habitude : c'est une norme que les banques doivent respecter, avec quelques exceptions.</p>

<h2>La règle du HCSF</h2>
<p>Le Haut Conseil de stabilité financière (HCSF) impose aux banques deux limites pour les crédits immobiliers :</p>
<ul>
<li>un <b>taux d'endettement de 35 % maximum</b>, assurance emprunteur comprise ;</li>
<li>une <b>durée de 25 ans maximum</b>, portée à 27 ans pour un achat dans le neuf ou avec travaux importants, quand la livraison décale le début des remboursements.</li>
</ul>
<p>Les banques peuvent déroger à ces règles pour 20 % de leurs nouveaux crédits chaque trimestre. Ces dérogations sont réservées en priorité aux résidences principales et aux primo-accédants, et vont souvent aux dossiers les plus solides (revenus élevés, gros apport).</p>

<h2>Comment le calculer</h2>
<p>Le taux d'endettement est le rapport entre vos charges de crédit et vos revenus nets mensuels avant impôt :</p>
<p><b>Taux d'endettement = (mensualités de tous les crédits ÷ revenus nets) × 100</b></p>
<p>Les revenus pris en compte sont les salaires nets (moyenne avec les primes régulières), les revenus d'indépendant (moyenne sur trois ans), et environ 70 % des loyers perçus. Les charges comprennent la mensualité du futur prêt, les crédits en cours (auto, consommation) et, le cas échéant, une pension alimentaire versée.</p>

<h2>Un exemple</h2>
<p>Un couple gagne {fr(rev)} € net par mois et n'a pas d'autre crédit. Sa mensualité maximale est de {fr(mmax)} €, assurance comprise. En réservant environ 7 % de cette somme à l'assurance, il peut emprunter environ <b>{fr(round(c20,-3))} € sur 20 ans</b> à 3,60 %, ou <b>{fr(round(c25,-3))} € sur 25 ans</b> à 3,70 %. Allonger la durée augmente la somme empruntée, mais aussi nettement le coût total du crédit.</p>

<h2>Le reste à vivre compte aussi</h2>
<p>Respecter les 35 % ne suffit pas toujours. Les banques regardent aussi le <b>reste à vivre</b> : ce qui reste chaque mois une fois le crédit payé. Avec 1 800 € de revenus, 35 % laissent 1 170 € pour vivre, ce qui peut sembler juste pour une famille. À l'inverse, avec 8 000 € de revenus, une banque peut dépasser 35 % dans le cadre des dérogations.</p>
<p>Elles regardent également la tenue des comptes (absence de découvert, capacité d'épargne), la stabilité de l'emploi (CDI hors période d'essai, ancienneté) et l'apport.</p>

<h2>Comment améliorer son dossier</h2>
<ul>
<li>Solder les petits crédits à la consommation avant la demande, ce qui libère de la capacité.</li>
<li>Déléguer l'assurance emprunteur : une assurance moins chère baisse la mensualité totale.</li>
<li>Augmenter l'apport, au moins pour couvrir les <a href="guide-frais-de-notaire-explication.html">frais de notaire</a>.</li>
<li>Montrer trois mois de comptes sans découvert et une épargne régulière.</li>
</ul>
<p>Pour connaître votre propre capacité, utilisez notre <a href="capacite-emprunt.html">calculateur de capacité d'emprunt</a>, puis lisez notre guide sur <a href="guide-acheter-son-premier-logement.html">les étapes d'un premier achat</a>.</p>""")

    # ---------------------------------------------------------------- rupture conventionnelle
    s = 2800; a1, a2 = 6, 14
    i1 = s*a1/4; i2 = s*(10/4 + (a2-10)/3)
    add("guide-rupture-conventionnelle",
        "Rupture conventionnelle : étapes, délais et indemnité",
        "Entretien, convention, délai de rétractation, homologation, indemnité minimum, chômage et fiscalité : la rupture conventionnelle expliquée pas à pas en 2026.",
        "indemnite-licenciement", "Calculer mon indemnité", 6, f"""
<p class="lead">La rupture conventionnelle permet à un salarié en CDI et à son employeur de se séparer d'un commun accord. Elle ouvre droit au chômage, contrairement à la démission. Voici comment elle se déroule et combien elle doit vous rapporter au minimum.</p>

<h2>Les conditions</h2>
<p>Elle ne concerne que les <b>contrats à durée indéterminée</b>. Aucune des deux parties ne peut l'imposer à l'autre : si votre employeur refuse, vous ne pouvez pas l'exiger, et inversement. Elle est possible pendant un arrêt maladie ou un congé maternité, à condition que le consentement soit libre.</p>

<h2>Les étapes et les délais</h2>
<ol>
<li><b>Un ou plusieurs entretiens</b> pour discuter du principe, de la date de départ et du montant de l'indemnité. Vous pouvez vous faire assister par un collègue ou un représentant du personnel.</li>
<li><b>La signature de la convention</b>, en ligne sur le site TéléRC du ministère du Travail. Chaque partie en garde un exemplaire.</li>
<li><b>Un délai de rétractation de 15 jours calendaires</b>, qui commence le lendemain de la signature. Chacun peut revenir sur son accord, sans justification.</li>
<li><b>La demande d'homologation</b> à l'administration (DREETS), qui dispose de 15 jours ouvrables pour répondre. Sans réponse, la convention est homologuée automatiquement.</li>
<li><b>La fin du contrat</b>, au plus tôt le lendemain de l'homologation, à la date fixée dans la convention.</li>
</ol>
<p>Entre le premier entretien et la fin du contrat, comptez donc au minimum cinq à six semaines.</p>

<h2>L'indemnité minimum</h2>
<p>L'indemnité de rupture conventionnelle ne peut pas être inférieure à l'indemnité légale de licenciement, ou à l'indemnité conventionnelle si votre convention collective prévoit davantage. Le minimum légal est de :</p>
<ul>
<li>1/4 de mois de salaire par année d'ancienneté pour les dix premières années ;</li>
<li>1/3 de mois par année au-delà de dix ans.</li>
</ul>
<p>Le salaire de référence est le plus favorable entre la moyenne brute des 12 derniers mois et celle des 3 derniers mois. Pour un salaire de {fr(s)} € brut, cela donne au minimum <b>{fr(i1)} € après {a1} ans</b>, et <b>{fr(i2)} € après {a2} ans</b>. Ce n'est qu'un plancher : le montant se négocie.</p>

<h2>Chômage et fiscalité</h2>
<p>La rupture conventionnelle ouvre droit à l'allocation chômage, mais pour une durée plus courte depuis le 1er septembre 2026 : 15 mois au maximum avant 55 ans et 20,5 mois à partir de 55 ans (contre 18, 22,5 ou 27 mois après un licenciement). Le montant, lui, est calculé comme d'habitude : estimez-le avec notre <a href="allocation-chomage.html">simulateur d'allocation chômage</a>. Le versement peut être différé si l'indemnité dépasse le minimum légal (différé dit « spécifique », jusqu'à 150 jours), en plus du délai d'attente de 7 jours et du différé lié aux congés payés non pris.</p>
<p>L'indemnité est exonérée d'impôt sur le revenu dans certaines limites, au minimum à hauteur de l'indemnité légale ou conventionnelle. Elle devient imposable si vous pouvez déjà percevoir une pension de retraite. Côté employeur, une contribution de 30 % s'applique sur la part exonérée de cotisations sociales.</p>

<h2>Bien négocier</h2>
<ul>
<li>Vérifiez votre convention collective : son barème est souvent plus favorable que la loi.</li>
<li>Calculez vos congés payés restants : ils sont payés en plus de l'indemnité.</li>
<li>Négociez la date de départ, qui détermine le début du chômage.</li>
</ul>
<p>Pour connaître le minimum auquel vous avez droit, utilisez notre <a href="indemnite-licenciement.html">calculateur d'indemnité de licenciement</a>.</p>""")

    # ---------------------------------------------------------------- jours ouvrés
    add("guide-jours-ouvres-ouvrables",
        "Jours ouvrés, ouvrables, calendaires : les différences",
        "Jours ouvrés, ouvrables, francs et calendaires : définitions, exemples et utilisation pour les congés payés, les préavis et les délais légaux.",
        "jours-ouvres", "Compter mes jours ouvrés", 4, """
<p class="lead">Un délai de « 15 jours » n'a pas la même durée selon qu'il compte en jours calendaires, ouvrables ou ouvrés. La différence peut décaler une date de plusieurs jours, et parfois faire perdre un droit. Voici comment les distinguer.</p>

<h2>Les quatre façons de compter</h2>
<div class="tablewrap"><table><thead><tr><th>Type de jour</th><th>Ce qui est compté</th><th>Par semaine</th></tr></thead><tbody>
<tr><td><b>Calendaires</b></td><td>Tous les jours, sans exception</td><td>7</td></tr>
<tr><td><b>Ouvrables</b></td><td>Tous les jours sauf le dimanche et les jours fériés chômés</td><td>6</td></tr>
<tr><td><b>Ouvrés</b></td><td>Les jours travaillés dans l'entreprise, le plus souvent du lundi au vendredi, hors jours fériés</td><td>5 en général</td></tr>
<tr><td><b>Francs</b></td><td>Jours entiers, sans compter le jour de départ ni celui d'arrivée</td><td>variable</td></tr>
</tbody></table></div>

<h2>Où chaque règle s'applique</h2>
<ul>
<li><b>Congés payés</b> : la loi compte 2,5 jours ouvrables par mois, soit 30 jours ouvrables (5 semaines) par an. Beaucoup d'entreprises comptent en jours ouvrés : 25 jours par an, ce qui revient au même.</li>
<li><b>Rétractation après une rupture conventionnelle</b> : 15 jours calendaires.</li>
<li><b>Homologation d'une rupture conventionnelle</b> : 15 jours ouvrables.</li>
<li><b>Rétractation d'un achat immobilier</b> : 10 jours calendaires après le compromis.</li>
<li><b>Préavis de démission ou de licenciement</b> : il se compte en mois ou en semaines calendaires, selon la convention collective.</li>
</ul>

<h2>Les jours fériés en France</h2>
<p>Le Code du travail prévoit onze jours fériés : 1er janvier, lundi de Pâques, 1er mai, 8 mai, Ascension, lundi de Pentecôte, 14 juillet, 15 août, 1er novembre, 11 novembre et 25 décembre. L'Alsace et la Moselle en ajoutent deux : le Vendredi saint et le 26 décembre.</p>
<p>Seul le 1er mai est obligatoirement chômé pour tous les salariés. Les autres le sont selon la convention collective ou l'usage de l'entreprise, et le lundi de Pentecôte est souvent la journée de solidarité, travaillée.</p>

<h2>Quand un délai se termine un week-end</h2>
<p>Pour la plupart des délais légaux, un délai qui expire un samedi, un dimanche ou un jour férié est prolongé jusqu'au premier jour ouvrable suivant. Vérifiez toutefois le texte qui fixe le délai : certains contrats prévoient leurs propres règles.</p>

<h2>Exemple</h2>
<p>Un congé du lundi 4 au vendredi 15 mai 2026 couvre 12 jours calendaires. Comme le 8 mai (vendredi) et l'Ascension (jeudi 14 mai) sont fériés, il ne compte que 8 jours ouvrés, et 9 jours ouvrables en ajoutant le samedi 9 mai. Pour faire ce calcul automatiquement, utilisez notre <a href="jours-ouvres.html">calculateur de jours ouvrés</a> ou le calculateur de <a href="jours-entre-deux-dates.html">jours entre deux dates</a>.</p>""")
    return G
