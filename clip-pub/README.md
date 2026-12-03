# Clip publicitaire Z'Expert — 45 s (16:9)

Fichier final : `zexpert-clip-45s.mp4` (1920×1080, 30 i/s, H.264 + AAC).

## Déroulé
| Temps | Scène |
|---|---|
| 0–5,6 s | Place Stanislas (lent zoom) : « Votre projet immobilier mérite un expert. » |
| 5,6–12 s | Les problèmes sans courtier, rayés un par un |
| 12–16 s | « Et si un expert s'en occupait pour vous ? » puis apparition du logo |
| 16–25 s | La méthode en 4 cartes : analyse, +20 banques, négociation, suivi jusqu'aux clés |
| 25–32 s | Chiffres animés : 150+ dossiers, 48h, 0 € de frais |
| 32–38 s | Avis client vérifié (Stacy, 5 étoiles) |
| 38–45 s | Logo, étude gratuite / 48h / sans engagement, bouton + téléphone, mentions légales |

Les mentions obligatoires d'une publicité pour du crédit sont incluses à la fin
(« Un crédit vous engage… », ORIAS, RCS).

## Modifier puis refaire le rendu
Les sources sont dans `src/` :
- `clip.html` : l'animation (textes, couleurs, timings `data-in`). Ouvrez-le dans un navigateur pour l'aperçu en boucle.
- `music.py` : la nappe musicale (générée, sans droits d'auteur).
- `render.js` : rendu image par image avec Playwright + ffmpeg.

```bash
cd clip-pub/src
node render.js video_muette.mp4 30
python3 music.py musique.wav
ffmpeg -y -i video_muette.mp4 -i musique.wav -c:v copy -c:a aac -b:a 192k -shortest ../zexpert-clip-45s.mp4
```
