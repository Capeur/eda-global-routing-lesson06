# Leçon 06, partie 1 — Des motifs au labyrinthe

## Slide 1 — Les motifs débordent
Bienvenue après les leçons de routage par motifs. Les routes en L et en Z sont rapides, mais elles sont aveugles à la congestion. Sur cette petite puce, plusieurs nets peuvent s'empiler sur la même arête de GCell. Quand cela arrive, le routeur par motif fait déborder l'arête.

## Slide 2 — Le graphe de GCells
Le routage global travaille sur une grille grossière de GCells. Notre puce jouet fait douze sur huit unités, découpée en quatre fois deux GCells. Les GCells voisines partagent une arête, et chaque arête a une capacité de deux. Dix arêtes au total.

## Slide 3 — Placement étalé
Six cellules sont sur le placement étalé. A et C sont dans la colonne de gauche, B et D à droite. E et F sont au milieu, et chaque borne tombe dans une seule GCell, dessinée ici comme un nœud du graphe.

## Slide 4 — Couloirs partagés
Router le net A vers B avec un motif en L suit la rangée du bas. Le net à quatre broches réutilise les mêmes couloirs plus tard. L'arête du bas au milieu porte alors un usage de trois pour une capacité de deux. C'est du débordement, montré en rouge.

## Slide 5 — Totaux en L
Le routage séquentiel L-HV des six nets laisse un débordement total de trois sur le placement étalé. L-VH en laisse un. Les motifs seuls ne réparent pas un couloir chaud, car ils ne regardent jamais l'usage en direct.

## Slide 6 — La question
Quand une route par motif heurte une arête saturée, que doit faire le routeur ? Retenez cette pensée. Le routeur labyrinthe a une réponse.
