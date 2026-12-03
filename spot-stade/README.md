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
