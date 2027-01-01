# pkHG-Re: pilot de progression

Base hg-engine : `7ddbf007e2aac272b1e7abbd54c023acc4affe6f`. La ROM source US fournie par Alex est stockée séparément dans son Drive ; SHA-1 attendu `4fcded0e2713dc03929845de631d0932ea2b5a37`. Ne jamais publier ni inclure rom.nds ou test.nds dans les sauvegardes du code.

## Convention de nommage

Utiliser les noms anglais du jeu dans les discussions, le code et la documentation (Morty, Gengar, Falkner, Violet City, Rare Candy, etc.). Éviter les traductions françaises des noms propres.

## Choix initiaux

- 60 FPS en combat uniquement, texte rapide, CS oubliables.
- Level cap actif côté moteur (0x416F), évolutions au plafond via Super Bonbon ; intégration scénaristique des badges à faire.
- Probabilités d'Aurora Crystal : herbe 8 x 10 %, 4 x 5 % ; surf/pêche 40/20/20/10/10 ; Éclate-Roc 70/30 ; Coup d'Boule 20/20/20/20/10/10.
- Les 5 sélecteurs Thumb sont testés exhaustivement avec Unicorn.

## Premier pilote

Modifier `early_routes.json` (routes 29–31, rencontres terrestres). Les 12 espèces d'une route restent disponibles à chaque période ; seuls leurs poids changent. Le générateur modifie uniquement les slots terrestres de ces trois routes, dérive les familles depuis Evolutions.c, conserve les neuf starters du Pokédex original en tête, puis insère les familles trouvées selon l'ordre de découverte du pilote et conserve le reste des 256 entrées originales à la fin.

`python scripts/pkhg_re/generate_early_routes.py` puis `python scripts/pkhg_re/generate_early_routes.py --check`.

Le registre `early_registry.json` délimite honnêtement le pilote : une première route de famille ne prouve pas l'accès immédiat à ses évolutions ni aux objets nécessaires. Les formes, les autres zones, les méthodes de rencontre non terrestres et les cartes de répartition du Pokédex (PokedexArea.c) restent hors du pilote. Le dex étendu doit encore être testé dans l'interface du jeu.

## Tests

Après `make -j9`, avec le venv hg-engine :

- `python scripts/pkhg_re/test_encounter_rates.py test.nds` (dépendance additionnelle `unicorn==2.1.4`)
- `python scripts/pkhg_re/test_early_routes.py test.nds` (ndspy)
- `python scripts/pkhg_re/test_desmume_smoke.py test.nds` (DeSmuME headless : démarrage, savestate, accès mémoire).
- Les rencontres et la consultation du Pokédex en jeu restent des tests distincts.

Le runner des battle tests upstream (`scripts/run_tests.py`) reste sur py-desmume et peut exécuter des partitions headless en parallèle. BizHawk 2.11.1/melonDS a été évalué séparément ; voir `emulator_testing.md`.

## Restauration après réinitialisation du cloud

Cloner le dépôt officiel BluRosie/hg-engine et checkout du commit de base ci-dessus. Appliquer le dernier fichier de sauvegarde `pkHG-Re-source-*.patch` du dossier sources de pkHG-Re avec `git apply`, après `git apply --check`. Chaque patch représente toutes les modifications depuis le commit de base : n'appliquer que le dernier, pas tous successivement. Mettre la ROM du Drive en lien ou copie privée dans le checkout, vérifier le SHA-1. Suivre la chaîne de build du README hg-engine ; les outils peuvent être installés localement sans droits root.
