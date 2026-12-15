# Auto Service PRO : médias des publications

Ce dépôt public héberge les vidéos publiées chaque jour sur TikTok, Instagram, YouTube et X.
Il ne contient ni le code de l'application ni aucune clé.

- `kit/` : le modèle de vidéo, les 14 sujets (`themes.json`) et les scripts de fabrication.
- `media/AAAA-MM-JJ/` : la vidéo du jour (`video.mp4`) et ses textes (`post.json`).

Fabriquer le post d'un jour : `python3 -I kit/make_day.py AAAA-MM-JJ`
