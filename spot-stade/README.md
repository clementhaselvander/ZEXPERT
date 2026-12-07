# Spot Z'Expert pour le stade (mi-temps) — essai n°1, 30 s

Fichier : `zexpert-spot-stade-30s.mp4` (1920×1080, 30 i/s, musique incluse).

| Temps | Plan (rushes IA) | Texte |
|---|---|---|
| 0–4,6 s | Stanislas descend de son piédestal | « Même Stanislas descend de son piédestal ! » |
| 4,6–10 s | Il traverse la place | « Votre projet immobilier ? On va chercher le meilleur taux » |
| 10–15 s | Il marche vers l'Arc Héré | « +20 banques mises en concurrence » |
| 15–20 s | Il passe les grilles dorées | « 0 € de frais » / « Réponse en 48h » |
| 20–25 s | Gros plan, bras tendu | « Le meilleur taux, c'est notre but ! » |
| 25–30 s | Signature | Logo, téléphone, mentions légales crédit |

## Refaire le rendu
Les rushes (non versionnés, trop lourds) vont dans `src/rushes/` sous les noms
`01_descend.mp4`, `02_marche_place.mp4`, `03_marche_arc.mp4`, `04_grilles.mp4`, `05_gros_plan.mp4`.

```bash
cd spot-stade/src
bash fond.sh
python3 musique.py musique.wav
node render.js ../zexpert-spot-stade-30s.mp4 musique.wav
```
`overlay.html` ouvert dans un navigateur montre l'aperçu (textes au-dessus de `fond.mp4`).

---

# Version 2 — `zexpert-spot-stade-v2-30s.mp4` (30,5 s, montage calé à 128 bpm)

| Temps | Plan | Texte |
|---|---|---|
| 0–3,75 s | Montage rapide de la place (vidéos téléphone) | « Place Stanislas · Nancy » / « C'est la mi-temps ! » |
| 3,75–6,1 s | Photo du piédestal, la caméra monte vers la statue (break musical) | « Stanislas a un message pour vous… » |
| 6,1–8,9 s | Photo : il pointe du doigt (reprise du beat) | « VOUS ! » / « Votre projet immobilier ? » |
| 8,9–12,2 s | IA : il descend du piédestal | « Il descend de son piédestal pour vous ! » |
| 12,2–15,9 s | IA : il traverse la place | « On va chercher le meilleur taux » |
| 15,9–19,2 s | IA : vers l'Arc Héré | « +20 banques mises en concurrence » |
| 19,2–22,5 s | IA : les grilles dorées | « 0 € de frais » / « Réponse en 48h » |
| 22,5–25,8 s | Photo gros plan, il pointe | « Le meilleur taux, c'est notre but ! » |
| 25,8–30,5 s | Arc Héré flouté | Logo, téléphone, mentions légales |

Rushes supplémentaires dans `src/rushes/` : `w1_hotel_ville.mp4`, `w2_gouvernement.mp4`, `w3_facade.mp4`,
`w4_arc_here.mp4`, `w5_carriere.mp4` et `photos/statue_{piedestal,pointe,gros_plan,dos}.jpg`.

```bash
cd spot-stade/src
python3 fond2.py
python3 musique.py musique2.wav musique2.json
OVERLAY=overlay2.html FOND=fond2.mp4 node render.js ../zexpert-spot-stade-v2-30s.mp4 musique2.wav
```

---

# Version 3 — `zexpert-spot-stade-v3-45s.mp4` (45 s, construite pour vendre)

Accroche → problème → solution → méthode → preuves → appel à l'action.

| Temps | Plan | Message |
|---|---|---|
| 0–3,75 s | Montage de la place | « C'est la mi-temps ! » |
| 3,75–6,6 s | Piédestal (break musical) | « Stanislas a un message pour vous… » |
| 6,6–9,4 s | Il pointe du doigt | « VOUS ! Un projet immobilier ? » |
| 9,4–15 s | Place en noir et blanc | « Seul face aux banques ? » + 3 problèmes |
| 15–18,75 s | Il descend du piédestal | « Pas de panique… Z'Expert s'occupe de tout ! » |
| 18,75–28,1 s | Il traverse la place, l'Arc, les grilles | « On compare +20 banques », « On négocie votre taux & votre assurance », « On gère tout jusqu'à la signature » |
| 28,1–33,75 s | Place en haute définition | 150+ dossiers · 48h · 0 € · ★★★★★ |
| 33,75–37,5 s | Gros plan | « Le meilleur taux, c'est notre but ! » |
| 37,5–45 s | Signature | Logo, étude gratuite, téléphone, **QR code qui lance l'appel**, mentions légales |

```bash
cd spot-stade/src
python3 fond3.py
python3 musique.py musique3.wav musique3.json
OVERLAY=overlay3.html FOND=fond3.mp4 node render.js ../zexpert-spot-stade-v3-45s.mp4 musique3.wav
```
Le QR code (`src/qr_appel.png`) compose le 06 33 67 72 45 ; il peut pointer vers le site à la place.

---

# Version 4 — `zexpert-spot-stade-v4-45s.mp4` (45 s, charte « carte de visite »)

Motion design blanc / teal / jaune (cercles, pointillés, panneau diagonal), avec des plans réels insérés.

| Temps | Scène |
|---|---|
| 0–1,9 s | Vraie vidéo rue Héré : « Un projet immobilier ? » |
| 1,9–5,6 s | Logo Z'EXPERT, « Accompagne vos financements » |
| 5,6–13,1 s | **01 — Un montage de projet sur mesure** (fiche projet dont les curseurs se règlent) |
| 13,1–20,6 s | **02 — Un réseau bancaire dynamique** (réseau de banques qui se connecte, +20 banques partenaires) |
| 20,6–28,1 s | **03 — Un accompagnement de A à Z** (Stanislas qui marche + parcours Étude → Signature) |
| 28,1–35,6 s | **04 — Pour que ton prêt immobilier soit moins stressant… Appelle Vincent !** (break puis reprise, statue qui pointe, téléphone) |
| 35,6–45 s | Carte de visite : logo, 3 points forts, QR code « Scannez pour appeler Vincent », téléphone, mentions légales |

```bash
cd spot-stade/src
bash prep4.sh
python3 musique.py musique4.wav musique4.json
node render4.js ../zexpert-spot-stade-v4-45s.mp4 musique4.wav
```

---

# Version 5 — maquette calée sur la musique fournie (54,8 s)

Montage recalé sur « Gangsta's Paradise » (remix Naxsy), 92 bpm, joué depuis le début.
**La vidéo avec cette musique n'est pas versionnée (musique sous droits) ; ne pas diffuser sans licence.**

| Temps | Musique | Scène |
|---|---|---|
| 0–7,8 s | intro | Accroche en vrais plans : « Acheter à Nancy ? » · « Banques. Taux. Assurance. Dossiers… » (un mot par temps) · « Un vrai casse-tête ? » |
| 7,8–10,4 s | | Logo Z'EXPERT |
| 10,4–20,9 s | | 01 — Un montage de projet sur mesure |
| 20,9–31,3 s | montée | 02 — Un réseau bancaire dynamique |
| 31,3–39,1 s | | 03 — Un accompagnement de A à Z |
| 39,1–41,75 s | creux avant le drop | « Pour que ton prêt immobilier soit moins stressant… » |
| 41,75–47 s | **drop** | Plan IA (Higgsfield) : Stanislas se tourne et pointe le spectateur — « Appelle Vincent ! » |
| 47–54,8 s | | Carte de visite, QR code, téléphone, mentions légales |

```bash
cd spot-stade/src
bash prep4.sh && bash prep5.sh
CLIP=clip5.html node render4.js ../MAQUETTE-v5.mp4 musique.wav
```
`clip5.html` réutilise les scènes de la v4 en remappant le temps (table `SEGS`).
Le plan IA est dans `src/hf/statue_pointe_hf.mp4`.

## Version 6 — « Le match du crédit » (motion design, 54,8 s)

Concept : votre projet immo est mené « 0 – 1 » par les banques ; le coach Z'Expert déroule sa tactique
(sur mesure → réseau de +20 banques → de A à Z) et marque sur le drop de la musique (41,75 s) :
« BUUUT ! », 1 – 0, puis « Appelle Vincent », le 06 33 67 72 45, un QR code d'appel et la signature avec les mentions légales.

```bash
cd src
CLIP=clip6.html PFX=v6 node render4.js --stills 4,24.5,42.6,51 /tmp/stills   # captures de contrôle
CLIP=clip6.html node render4.js ../MAQUETTE-v6-match-du-credit.mp4 musique5.wav
```
La vidéo n'est pas committée, car elle contient une musique sous droits.

## Version 7 — le film IA habillé (54,8 s)

Le film IA fourni (construction → rendez-vous → clés → emménagement) est gardé dans l'ordre et étiré de 4 %,
pour que son dernier plan tombe pile sur le drop (41,75 s). Il est habillé à la charte : logo, accroche, les 3 phrases,
+20 banques, étude gratuite / 48h / sans engagement. Ensuite viennent « Appelle Vincent » avec le QR code, puis la signature et les mentions légales.

```bash
cd src
./prep7.sh                       # images du film -> frames7/v (rushes/v7_film.mp4)
CLIP=clip7.html node render4.js ../MAQUETTE-v7-film-habille.mp4 musique5.wav
```

## Version 8 — le film place Stanislas habillé (54,8 s)

Même traitement que la v7, appliqué au film « Spot_ZExpert_V1_travail » (place Stanislas, la statue qui pointe et fait « appelle-moi »).
Les bandeaux opaques sont calés pour masquer les sous-titres incrustés dans la source, et le logo couvre celui d'origine.

```bash
cd src
./prep8.sh                       # images du film -> frames8/v (rushes/v8_place.mp4)
CLIP=clip8.html node render4.js ../MAQUETTE-v8-place-stanislas.mp4 musique5.wav
```

## Version 9 — place Stanislas, version courte de 45 s

Le film de la v8 est remonté : vue aérienne → grilles → opéra → arc, puis **les 3 plans de la statue enchaînés**
(pigeons → elle pointe → « appelle-moi »), de 20,6 s à 36,5 s. On passe ensuite à l'écran « Appelle Vincent » (36,5 s), puis à la signature sur le drop (41,75 s).
La musique part du début du morceau, avec un fondu à 45 s. Les bandeaux se relaient sans interruption pour masquer les sous-titres incrustés.

```bash
cd src
./prep9.sh                       # montage -> frames9/v + musique9.wav (45 s)
CLIP=clip9.html node render4.js ../MAQUETTE-v9-place-stanislas-45s.mp4 musique9.wav
```

## Version 10 — zoom Terre → place Stanislas (45 s)

Identique à la v9, sauf que les 8 premières secondes (la vue aérienne en time-lapse) sont remplacées par un zoom IA :
l'espace → la France → les nuages → la Lorraine → Nancy → la place Stanislas, avec un « boum » à l'atterrissage (7 s).
Le zoom a été généré par Higgsfield Seedance 2.5, avec `hf/start_terre.png` comme première image et `hf/end_place_aerienne.jpg`
(image extraite du film d'origine) comme dernière image ; le résultat est `hf/zoom_terre_place.mp4`.

```bash
cd src
./prep10.sh                      # zoom + montage -> frames10/v (musique9.wav : voir prep9.sh)
CLIP=clip10.html node render4.js ../MAQUETTE-v10-zoom-terre-45s.mp4 musique9.wav
```

## Version 11 — zoom mixte IA + satellites (45 s)

L'ouverture combine le 1er zoom IA (l'espace → la France → les nuages, `hf/zoom_terre_place.mp4`) et de vraies images satellites
(sortie des nuages → la Lorraine → Nancy → la place vue du ciel, `hf/zoom_sat.mp4`, généré par `src/zoom_sat.py`
à partir de Sentinel-2 cloudless 2016 by EOX, CC BY 4.0, et des orthophotos IGN, Licence Ouverte). Le résultat est `hf/zoom_mix.mp4` (`src/zoom12.sh`).
Suivent 1 s de la vraie vue aérienne de la place (le « boum »), puis le montage de la v9. La mention des sources s'affiche pendant la partie satellite.
Chiffre « +10 banques » ; le site zexpert-courtage.com est affiché sous chaque numéro de téléphone.

```bash
cd src
python3 zoom_sat.py /tmp/zoomsat /tmp/tuiles && ffmpeg -framerate 30 -i /tmp/zoomsat/%04d.jpg -c:v libx264 -crf 16 -pix_fmt yuv420p ../hf/zoom_sat.mp4
./zoom12.sh && ./prep11.sh
CLIP=clip11.html node render4.js ../MAQUETTE-v11-zoom-mix-45s.mp4 musique9.wav
```

## Version 12 — transition plus fluide vers la place Stanislas (45 s)

Même spot que la v11 ; seule la transition « Nancy vue du ciel → place Stanislas » change :
- le segment satellite est re-rendu par `src/zoom_plonge.py` (3,8 → 7,83 s) : la vue tourne de 25° pour s'aligner sur l'axe
  hôtel de ville → statue → arc Héré (celui du plan drone), ralentit au-dessus de la ville puis **accélère** (plongeon),
  bascule de 30° vers l'avant, avec un flou de vitesse progressif ; la statue finit à la place qu'elle occupe dans le plan drone ;
- les couleurs se réchauffent progressivement vers celles du plan drone (`src/grade_plonge.py`) ;
- la coupe tombe à 7,83 s, sur le temps fort (début de mesure), avec un flash court ;
- zoom IA et plan drone sont à leur vitesse d'origine (pas d'étirement) ; la suite du montage est celle de la v11.

```bash
cd src
TUILES=/tmp/tuiles ./prep12.sh   # plongeon + intro + plan drone + reste de la v11 -> frames12/v
CLIP=clip12.html node render4.js ../MAQUETTE-v12-transition-place-45s.mp4 musique9.wav
```

### Version 12 + signature HVD Web (48 s)

Le spot v12 complet (45 s), puis la signature HVD Web de 3 s (`src/rushes/hvd_outro.mp4`, non versionnée),
avec un fondu de 0,4 s ; la musique continue sous la signature (son propre de la signature non utilisé).

```bash
cd src
./outro12.sh                     # -> ../MAQUETTE-v12-signature-48s.mp4 (nécessite la v12 rendue)
```

### Version 6 mise à jour + signature HVD Web (57,8 s)

`clip6.html` : « +10 banques », site zexpert-courtage.com sous chaque numéro, QR code retiré de la carte de visite finale
(il reste sur l'écran « Appelle Vincent »). Puis la signature HVD Web de 3 s, fondu de 0,4 s, musique prolongée sous la signature.

```bash
cd src
CLIP=clip6.html node render4.js ../MAQUETTE-v6-match-du-credit.mp4 musique5.wav
./outro6.sh                      # -> ../MAQUETTE-v6-signature-57s.mp4 (morceau dans rushes/gangstas_paradise.mp4)
```

### Version 6 en 50 s (avec signature)

`clip6b.html` = `clip6.html` avec un remappage du temps : 3 mesures entières sont retirées
(la 2ᵉ mesure de « Il vous faut un coach », la mesure « Voici sa tactique » et la dernière mesure de la carte finale).
La musique démarre 2 mesures plus tard dans le morceau, si bien que le terrain et le drop (« BUUUT », 36,53 s) restent calés.
Durée : 46,96 s + 3 s de signature = 49,96 s.

```bash
cd src
./outro6b.sh                     # -> ../MAQUETTE-v6-50s-signature.mp4 (et ../MAQUETTE-v6-50s-sans-signature.mp4)
```

### Version 5 en 50 s (avec signature)

`clip5b.html` = `clip5.html` avec « +10 banques », le site zexpert-courtage.com et le QR code sous le numéro sur l'écran
« Appelle Vincent ! », le site sur la carte finale (QR code retiré de la carte). Pour tenir en 50 s, la phrase « 01 montage sur mesure »
passe de 4 à 2 mesures (animations accélérées) et la carte finale perd sa dernière mesure ; la musique démarre 2 mesures plus tard
(le drop reste à 36,53 s). Durée : 46,96 s + 3 s de signature = 49,96 s.

```bash
cd src
./outro5b.sh                     # -> ../MAQUETTE-v5-50s-signature.mp4 (et ../MAQUETTE-v5-50s-sans-signature.mp4)
```

### Version 1 (30 s) remise à jour + signature HVD Web (33,2 s)

`overlay1b.html` = `overlay.html` avec « +10 banques », le site zexpert-courtage.com et un QR code « Scannez pour appeler Vincent »
sur l'écran final (bloc texte recentré à gauche). Musique : Gangsta's Paradise à partir de 21,75 s, si bien que le drop
tombe à 20 s, sur « Le meilleur taux, c'est notre but ! ». Puis la signature HVD Web (3 s), la musique continue dessous.

```bash
cd src
./outro1b.sh                     # -> ../MAQUETTE-v1-30s-signature.mp4 (et ../MAQUETTE-v1-30s-sans-signature.mp4)
```

## Version 13 — « Nancy en vrai » (47 s + signature = 50 s)

Reprise du spot n°1 (Stanislas descend de son piédestal), allongé et calé sur Gangsta's Paradise **depuis le début** (92 bpm) :
- 0 – 10,4 s : 4 plans réels de Nancy (vidéos téléphone, `src/rushes/nancy/`, non versionnées), 1 mesure chacun :
  « Nancy. » / « Ses places, ses rues… » / « Ici, tout le monde a un projet. » / « Acheter, construire, investir… » ;
- 10,4 – 37,2 s : l'histoire de la v1 recalée sur les mesures (« +10 banques ») ;
- 37,2 – 41,75 s : la statue qui pointe (film place Stanislas), « Pour que ton prêt immobilier soit moins stressant… » ;
- 41,75 s (drop) : la statue fait « appelle-moi » — « Appelle Vincent ! », numéro, site, QR code, mentions légales ;
- puis la signature HVD Web (3 s).

```bash
cd src
./fond13.sh                      # fond vidéo -> fond13.mp4
./outro13.sh                     # -> ../MAQUETTE-v13-nancy-50s-signature.mp4 (et la version 47 s sans signature)
```

### Version 7 en 50 s (avec signature)

`clip7b.html` = `clip7.html` avec « +10 banques », le site sous chaque numéro, le QR code retiré de la carte finale
(il reste sur l'écran « Appelle Vincent »). Pour tenir en 50 s, l'ouverture (chantier + maison terminée, 6 mesures) est jouée
1,5 fois plus vite (4 mesures, titres recalés sur les temps) et la carte finale perd sa dernière mesure ; la musique démarre
2 mesures plus tard (drop à 36,53 s). Durée : 46,96 s + 3 s de signature = 49,96 s.

```bash
cd src
./outro7b.sh                     # -> ../MAQUETTE-v7-50s-signature.mp4 (et ../MAQUETTE-v7-50s-sans-signature.mp4)
```

### v7 50 s — correction du plan pochette (gratuit)
- `src/fix7_pochette.sh` : remplace le plan qui buguait (pochette qui saute + camembert « escargot », temps v7 18,1–26,0 s) par les seules images propres du film : la pochette fermée au ralenti (~0,58x), puis l'image figée, avec un zoom avant lent sur tout le plan. Les images d'origine sont sauvegardées dans `src/frames7/orig/`.
- À relancer après `prep7.sh`, puis `outro7b.sh` → `MAQUETTE-v7-50s-signature.mp4`.
- Les essais Higgsfield (Seedance 2.0 Mini, `ESSAIS-pochette-V1-V2.mp4`) ne sont pas retenus.
