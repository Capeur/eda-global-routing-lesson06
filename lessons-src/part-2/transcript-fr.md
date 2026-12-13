# Leçon 06, partie 2 — Front d'onde BFS, saut dur

## Slide 1 — Le routage labyrinthe
Le routage labyrinthe explore directement le graphe de GCells. Il lance une recherche en largeur depuis la GCell de départ jusqu'à la GCell d'arrivée. La première fois que la recherche atteint le but, le chemin trouvé est un plus court chemin faisable.

## Slide 2 — La règle du saut dur
La règle qui compte est le saut. Avant de s'étendre sur une arête, le labyrinthe lit l'usage courant de cette arête. Si l'usage est supérieur ou égal à la capacité, l'arête est ignorée. Elle n'est jamais traversée, même une seule fois.

## Slide 3 — Le front d'onde
Regardez le front d'onde s'étendre depuis E en GCell 1,0 vers F en 2,0. L'arête directe est saturée, donc la recherche en largeur l'ignore et passe par le haut. Les nœuds verts sont visités ; les croix rouges sont les arêtes ignorées.

## Slide 4 — Le détour
Le front d'onde atteint le but par 1,1, puis 2,1, puis 3,1, descend à 3,0, et revient à 2,0. Ce détour fait six GCells, mais chaque arête est faisable. Le labyrinthe préfère un chemin faisable plus long à un chemin plus court qui déborde.

## Slide 5 — Totaux séquentiels
Router les six nets séquentiellement avec le labyrinthe dépose l'usage au fur et à mesure. Sur le placement étalé, le résultat est un débordement total de deux, max un, sur deux arêtes. L-HV avait trois. Le labyrinthe n'est pas magique, mais il respecte la capacité.

## Slide 6 — Pause et prédiction
Vérification rapide. Si toutes les arêtes autour du but sont à capacité, que renvoie le routeur labyrinthe ? Un chemin au hasard, un chemin par une arête pleine, ou rien du tout ?
