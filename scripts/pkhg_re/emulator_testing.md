# Choix d'émulateur pour pkHG-Re (29 décembre 2026)

**Décision : conserver DeSmuME comme moteur principal des tests automatiques sur le cloud.** BizHawk/melonDS reste un candidat utile comme second émulateur pour le playtesting interactif sur un poste où il fonctionne.

## Comparaison fonctionnelle

| Critère | DeSmuME / py-desmume | BizHawk 2.11.1 / melonDS |
| --- | --- | --- |
| Tests existants hg-engine | Python, callbacks mémoire, import de save, partitions headless ; intégration native | Il faudrait adapter le runner et le protocole de résultats |
| Automatisation du gameplay | Python, frame stepping, inputs, savestates, mémoire | Lua/C#, TAStudio, outils visuels, savestates, mémoire |
| Linux sans GUI | SDL dummy, pas de serveur graphique nécessaire | EmuHawk/Mono WinForms nécessite une session graphique, même automatisée |
| État dans le cloud | Test opérationnel | Démarrage du frontend bloqué avant chargement de la ROM |

Sources : [README BizHawk](https://github.com/TASEmulators/BizHawk/tree/2.11.1), [release 2.11.1](https://github.com/TASEmulators/BizHawk/releases/tag/2.11.1), [hg-engine runner](https://github.com/BluRosie/hg-engine/blob/7ddbf007e2aac272b1e7abbd54c023acc4affe6f/scripts/run_tests.py).

## Vérification réelle

L'archive officielle Linux x64 de BizHawk 2.11.1 a été téléchargée et son SHA-256 vérifié. Mono 6.12, les assemblies WinForms et un serveur graphique virtuel ont été installés dans un répertoire local, sans droits root. `--help` fonctionne. L'ouverture de la ROM HeartGold fournie échoue cependant dans `BizHawk.Bizware.Input.IPCKeyInput.IPCThread` avec `System.Net.Sockets.SocketException: Access denied` lors de la création d'un `NamedPipeServerStream`. Le cloud interdit AF_UNIX et le frontend initialise ce canal sans option de désactivation documentée. Sources : [IPCKeyInput.cs](https://github.com/TASEmulators/BizHawk/blob/2.11.1/src/BizHawk.Bizware.Input/IPC/IPCKeyInput.cs), [OSTailoredKeyInputAdapter.cs](https://github.com/TASEmulators/BizHawk/blob/2.11.1/src/BizHawk.Bizware.Input/OSTailoredKeyInputAdapter.cs).

Il n'est donc pas possible de mesurer la vitesse, les savestates ou les callbacks de melonDS dans cet environnement actuel. Ne pas présenter son exécution comme validée.

## Probe portable pour un futur poste

`bizhawk_probe.lua` vérifie le système NDS, le domaine ARM9, 720 frames, un aller-retour savestate et une lecture/écriture/restauration à l'adresse de communication de test hg-engine. Utiliser uniquement une session de test et la ROM fournie/compilée. Créer un dossier de sortie privé, définir `PKHG_TEST_OUTPUT` vers son chemin absolu puis lancer `EmuHawk --lua=/chemin/bizhawk_probe.lua /chemin/test.nds`. Ce probe n'a pas encore pu être exécuté au-delà de l'initialisation du frontend.

DeSmuME et BizHawk ont des formats de savestate différents : ne pas migrer des savestates entre eux, utiliser les sauvegardes en jeu ou des fixtures spécifiques à l'émulateur.

## Résultat DeSmuME sur la ROM du pilote

Après restauration du patch source depuis Drive, compilation de test.nds réussie. Le script `test_desmume_smoke.py` exécute 720 frames de démarrage, sauvegarde un état, vérifie un replay de 60 frames identique, puis vérifie la lecture/écriture/restauration mémoire ARM9. Ces trois contrôles ont réussi en 3,87 secondes lors du test du 29 décembre. Ce temps n'est pas un benchmark comparatif de melonDS, puisque BizHawk n'a pas atteint le chargement du jeu.

Les archives des rencontres et du Pokédex régional du pilote (298 entrées) ont de nouveau passé le test binaire. Aucun changement aux données du jeu ni aux probabilités.
