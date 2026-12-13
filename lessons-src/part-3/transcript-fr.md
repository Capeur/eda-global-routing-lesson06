# Leçon 06, partie 3 — Quand le labyrinthe échoue, et la suite

## Slide 1 — Quand le labyrinthe échoue
Parfois aucun chemin faisable n'existe. Si chaque arête vers le but est à capacité, la file se vide sans atteindre le but. Le labyrinthe renvoie alors None, c'est-à-dire aucun chemin. Un routeur pratique retombe sur un motif et enregistre le débordement.

## Slide 2 — Saut dur contre pénalité douce
Certains moteurs anciens utilisent une pénalité douce : une arête saturée coûte plus cher, mais elle peut quand même être traversée. C'est l'ancien comportement, gardé seulement comme contraste. Notre labyrinthe canonique fait un saut dur, et c'est ce que demande le quiz.

## Slide 3 — Quand utiliser le labyrinthe
Utilisez d'abord les motifs ; ils sont instantanés. Quand les couloirs saturent, lancez le labyrinthe pour les contourner. Le rip-up et reroute vient plus tard, dans sa propre leçon. Le labyrinthe appartient à l'étape globale.

## Slide 4 — Nets multi-broches
Jusqu'ici chaque net de démo avait deux broches. Les vrais nets en ont plusieurs. La prochaine leçon construit un arbre en étoile depuis la GCell centrale de la boîte englobante. C'est la leçon sept, et le routage labyrinthe à deux broches n'en a pas besoin.

## Slide 5 — Récapitulatif
Pour récapituler : le routage labyrinthe est une recherche en largeur sur le graphe de GCells avec une règle. Ignorez toute arête dont l'usage est au moins égal à la capacité. On trouve un plus court chemin faisable, ou None quand il n'en existe pas. Prochaine étape : les arbres multi-broches dans la leçon sept.
