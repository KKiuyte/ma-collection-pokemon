# Ma Collection Pokémon — mémoire du projet

> Ce fichier est lu automatiquement par Claude Code. Il contient tout ce qu'il faut
> savoir pour reprendre le projet sans rien redécouvrir. **À jour au moment du passage
> depuis le chat vers Claude Code.**

## Qui, quoi

Application web **personnelle** de suivi d'une collection de cartes Pokémon, faite pour
et avec **Ariel** (francophone, débutant en code, sur Android). L'interface, les textes
et les échanges sont **en français**.

Attentes de travail (important) : avancer **une fonctionnalité à la fois**, tester avant
de livrer, être **honnête sur les limites** plutôt que sur-vendre, expliquer les étapes
clairement. Pas de jargon inutile. Quand une approche a un défaut, le dire.

## Nature technique — à lire avant de toucher au code

- L'application est **un seul fichier HTML autonome** : `public/index.html`. Tout y est
  (HTML, CSS dans un `<style>`, JS dans un `<script type="module">`). **Ce n'est pas**
  une application React/Vue/bundlée. Il n'y a **pas** d'étape de build, pas de `npm run`,
  pas de dépendances à installer pour l'appli elle-même.
- On édite donc **directement `public/index.html`**. (Historiquement il existait un
  doublon `ma-collection-pokemon.html` recopié vers `index.html` ; ce doublon est
  **supprimé** — il n'y a plus qu'un seul fichier source.)
- Les bibliothèques externes sont chargées par CDN à l'exécution : Firebase (gstatic
  v10.12.0) dans l'appli, et Tesseract.js (jsdelivr) dans la page de scan.

## Structure du dépôt

```
public/                 ← ce qui est déployé (le site)
  index.html            ← L'APPLICATION (fichier unique, source de vérité)
  manifest.json         ← PWA
  sw.js                 ← service worker (cache + hors-ligne)
  icon-192/512/maskable ← icônes PWA
  scan.html             ← PAGE PUBLIQUE de scan (2026-08-06), accessible via le bouton caméra
                           de l'en-tête d'index.html ; identifie une carte puis l'ajoute
                           directement à la collection (Firebase inclus, cf. section dédiée)
  test-scan.html        ← banc d'essai de la reconnaissance par photo (autonome, gardé pour
                           les campagnes de test — pas de lien depuis l'appli)
  vinted.html           ← PAGE PUBLIQUE « bonnes affaires PSA » (2026-09-05), autonome, pas
                           encore liée depuis l'appli ; lit vinted-psa.json (cf. section dédiée)
  vinted-psa.json       ← annonces Vinted de cartes PSA + enrichissement PSA (versionné,
                           produit par les scripts ci-dessous via GitHub Actions)
  psa-cache.json        ← cache des fiches PSA par n° de cert (versionné, se construit dans le temps)
  graded-value.html     ← PAGE PUBLIQUE « Et si elle était gradée ? » (2026-09-17) : lit le rapport
                           PRIVÉ Firestore graded_reports/{uid} (cf. section dédiée) ; pas de lien
                           depuis l'appli pour l'instant
  yugioh/               ← SECONDE APPLI « Ma Collection Yu-Gi-Oh! » (2026-11-02, voir section dédiée) :
                           index.html, manifest.json, sw.js, icônes, db.json (base de cartes) et
                           img/ (≈ 14 800 vignettes réhébergées, versionnées)
tools/
  ygo_build_db.py       ← construit public/yugioh/db.json + vignettes (API YGOPRODeck)
  build_hashes.py       ← génère les empreintes visuelles (à lancer en local, Python 3)
  scrape_vinted_psa.py  ← récupère les annonces Vinted « psa pokemon » → vinted-psa.json (stdlib)
  enrich_psa.py         ← OCR du n° de cert sur les photos + fiche PSA (Playwright) → enrichit
                           vinted-psa.json et psa-cache.json
  psa_client.py         ← client psacard.com COMPTE CONNECTÉ : séries, population, ventes par note
  psa_collection_value.py ← estimation « gradée » de la collection → Firestore graded_reports/{uid}
  psa-sets-map.json     ← correspondances série TCGdex → série PSA (versionné ; overrides manuels)
  cache/                ← caches de travail (git-ignoré)
archive/                ← obsolète, conservé volontairement (voir plus bas)
roadmap.md              ← feuille de route détaillée + notes
```

**Catalogue d'empreintes** (`public/catalogue-fr.json`, ~13 Mo) : le fichier lu par la page
de reconnaissance (`test-scan.html`). Il est **versionné dans Git** (donc déployé
automatiquement) — indispensable depuis le passage au déploiement auto GitHub, qui ne publie
que ce qui est dans Git. Il est **régénérable localement** avec `tools/build_hashes.py`
(Python 3 + `pillow numpy requests`). Les fichiers intermédiaires par série
`public/hashes-*.json` restent git-ignorés (seul le catalogue fusionné compte).

**Régénérer / améliorer le catalogue** (ex. ajouter des séries ou, plus tard, des langues
étrangères) :
```
python tools/build_hashes.py --all         # régénère toutes les séries dans ~/hashes
python tools/build_hashes.py --merge        # fusionne en ~/hashes/catalogue-fr.json
cp ~/hashes/catalogue-fr.json public/       # (Windows : copier vers public\)
git add public/catalogue-fr.json && git commit && git push   # déploie
```

## Infrastructure en ligne

- **Dépôt GitHub `KKiuyte/ma-collection-pokemon` : PUBLIC depuis le 2026-10-20** (choix d'Ariel).
  Raison : en privé, les workflows (scraper toutes les 3 h ≈ 23 min/passage, ≈ 90 min/jour)
  consommaient les 2 000 min/mois gratuites en ~20 jours (alerte 90 % le 2026-10-19) ; en
  public, les minutes Actions sur runners standard sont gratuites et illimitées. Conséquence :
  **tout ce qui est committé ou affiché dans les logs est lisible par n'importe qui** — jamais
  d'identifiant, de jeton ni de cookie dans le dépôt, les scripts ou les traces (l'historique a
  été vérifié propre avant la bascule : seuls des e-mails de contact y figurent).
- **Hébergement** : Firebase Hosting → https://ma-collection-pokemon.web.app/
  ⚠️ Quota de stockage Hosting (offre gratuite, 10 Go, toutes versions confondues) dépassé le
  2026-11-20 (429 `RESOURCE_EXHAUSTED`, chaque version ≈ 150 Mo × déploiements toutes les 3 h).
  Réglé le 2026-11-22 par Ariel : console → Hosting → Historique des versions → ⋮ → Paramètres
  de stockage des versions → **5 versions conservées**. Si le 429 revient, vérifier ce réglage.
- **Projet Firebase** : `ma-collection-pokemon`
  - apiKey `AIzaSyCiGgrj28Jrqn8jEGM9pWFsVhnfs-VKyiU` (clé publique, non secrète)
  - messagingSenderId `1058168439830`
  - appId `1:1058168439830:web:9b3c787f9286e888112137`
- **Auth** : Firebase Authentication — Google + email/mot de passe (activés).
- **Base** : Firestore, document `collections/{uid}` (chaque personne n'accède qu'à la
  sienne, via les règles de sécurité). Champs `cards` et `wishlist`.
- **Partage — étapes 1a, 1b-1, 1b-2, 2 et 3 faites** :
  - **Pseudo (1a)** : `users/{uid}` (`{pseudo, pseudoLower, email}`, profil public lisible par
    tout membre connecté) + registre `pseudos/{minuscule} = {uid}` (unicité insensible à la casse
    + recherche pseudo→compte). Réservation atomique par `runTransaction`. Reste géré dans
    « Mon compte » : affiché en lecture seule une fois défini, bouton **Modifier** → confirmation
    (`confirm()`) avant d'écraser un pseudo existant (`pseudoEditing`) — le tout premier réglage
    reste direct. `loadUserProfile()` retente une fois en cas d'échec réseau et distingue
    « profil pas encore vérifié » (`profileLoadFailed`) de « pas de pseudo », pour ne jamais
    proposer d'en recréer un par erreur sur un appareil neuf.
  - **Toute la gestion des accès (octroi, comptes autorisés, demandes) vit dans l'onglet
    « Partagé », pas dans « Mon compte »** — seul le pseudo reste dans « Mon compte ». L'onglet
    « Partagé » a 3 sous-onglets (`sharedSubTab`, variable locale à la vue, non persistée) :
    **Partages** (`renderSharedFeedPanel`, ex-contenu unique de `renderShared`), **Comptes
    partagés** (`renderShareGrantsPanel`, ex-octroi) et **Demandes d'accès**
    (`renderShareRequestsPanel`, reçues + envoyer une nouvelle demande). `renderShared()` est la
    coquille commune : sous-onglets + `#shareStatus` (retour des actions, équivalent de
    `#authStatus` mais pour cette vue) + délégation au panneau actif.
  - **Octroi côté propriétaire (1b-1)** : copies publiées par périmètre `shared_wishlist/{uid}` et
    `shared_trades/{uid}` = `{ owner, ownerPseudo, viewers:[uid…], data, updatedAt }`. Lisibles par
    le propriétaire ou une personne dans `viewers`. `SHARE_SCOPES` liste les périmètres (extensible
    à la collection complète). Autoriser/révoquer par pseudo dans l'onglet Partagé → Comptes
    partagés ; `saveCloud()` republie les copies (`refreshPublishedShares`) pour les garder à jour.
  - **Lecture seule côté destinataire (1b-2)** : sous-onglet Partages, requête
    `query(collection(db, s.col), where("viewers","array-contains", uid))` sur chaque périmètre de
    `SHARE_SCOPES` (`loadShared()`). Groupé par pseudo du propriétaire ; réutilise `cardButton`
    (souhaits, en grille) et le style `trade-row` (échanges, via le helper `tradeRow()`). Cliquer
    sur une carte ouvre la fiche habituelle — elle modifie TA collection à toi, jamais celle du
    propriétaire. Chargé une seule fois par connexion (`sharedLoaded`), bouton « Actualiser ».
  - **Demandes d'accès (2)** : collection `share_requests/{proprio}_{demandeur}_{périmètre}`
    (id déterministe — redemander après refus republie le même document). Le demandeur crée sa
    demande (`sendAccessRequest`) depuis le sous-onglet Demandes d'accès ; le propriétaire y voit
    ses demandes reçues (`loadShareRequests`) avec Accepter (réutilise `grantAccess`, puis supprime
    la demande) ou Refuser (supprime). Le demandeur voit ses demandes en attente (chips annulables).
  - **Suggestions d'échange automatiques (3)** : dans le sous-onglet Partages, `tradeSuggestions()`
    croise `sharedList` (déjà chargé) avec ta wishlist locale et `tradeEntries()` — aucune donnée
    supplémentaire stockée. Par personne : ses échanges partagés présents dans ta wishlist
    (« tu pourrais demander ») et tes doubles présents dans sa wishlist partagée (« tu pourrais
    proposer »).
  - **Règles de sécurité versionnées dans `firestore.rules`** — ⚠️ NON déployées par le workflow
    (hosting seulement) : à (re)publier à la main dans la console Firebase (Firestore → Règles) ou
    `firebase deploy --only firestore:rules` **à chaque modification de ce fichier**.
- **Données des cartes et prix** : API communautaire **TCGdex** (`https://api.tcgdex.net/v2/fr`).
  Rien n'est auto-hébergé.

## Synchronisation nuage — garde-fou et sauvegardes (2026-11-15)

Vécu : Ariel ajoute des cartes sur son téléphone, son fils (même compte) ouvre l'appli sur le sien
avec une vieille copie locale et modifie une carte avant que la version en ligne soit chargée → sa
collection entière écrase celle du nuage (chaque `saveCloud()` envoie TOUT le document), puis le
téléphone d'Ariel reçoit cette version par `onSnapshot` : ajouts perdus (cf. aussi les 3 cartes
30e Anniversaire absentes du rapport gradé le 2026-11-04). Deux réponses :
1. **`syncState`** (`"pending"` → `"ready"` / `"failed"`) dans `index.html` : les ajouts/retraits,
   changements d'état/langue et souhaits de la fiche sont **bloqués** (`canEdit()`, boutons
   `disabled`, message `.syncnote`) tant que `syncFromCloud()` n'a pas chargé la version en ligne.
   `ready` aussi sans compte (rien à écraser) et à la déconnexion ; `failed` (hors-ligne) garde le
   blocage avec un bouton **Réessayer** (`retrySync()`), et `listenCloud()` débloque dès qu'une
   version serveur arrive (`fromCache` ignoré). Hors-ligne connecté = lecture seule, assumé.
   `window.__sync` (get/set) sert aux tests (`scratchpad/sync_gate_test.py`, 8 scénarios).
   ⚠️ L'appli Yu-Gi-Oh! a la même mécanique de sauvegarde entière et **n'a pas encore ce garde-fou**.
2. **Sauvegarde quotidienne** par `tools/psa_collection_value.py` (workflow `graded-value.yml`, avant
   tout calcul) : `collections_backup/{uid}/days/{AAAA-MM-JJ}` = `{cards, wishlist, updatedAt, savedAt,
   cards_count}`, purge après `BACKUP_KEEP_DAYS = 30` (ids triés = chronologie). Aucune règle Firestore
   ne couvre cette collection → inaccessible depuis l'appli (refus par défaut), seul le compte de
   service y écrit. **Restauration** : Actions → « Estimation gradée » → Run workflow → champ
   `restore` = la date ; `--restore` remet `collections/{uid}` et conserve l'état écrasé sous
   `{date}-avant-restauration-HHMM`. L'appli ouverte reçoit la restauration en direct. Testé avec un
   faux Firestore en mémoire (`scratchpad/backup_test.py`, 11 scénarios).
3. **Journal + écriture carte par carte (2026-12-15, v42)** — Ariel : « j'ai ajouté des cartes tout à
   l'heure et elles n'apparaissent plus ». Deux failles restaient malgré `syncState` : (a) un ajout
   fait en réseau faible n'était qu'en file d'attente **en mémoire** (pas de persistance Firestore) ;
   appli fermée avant l'envoi → à la réouverture `syncFromCloud()` remplaçait la copie locale par la
   version en ligne, ajout perdu sans message ; (b) `scan.html` passait `cloudReady` à vrai même si
   la lecture en ligne échouait, puis envoyait la collection ENTIÈRE depuis sa copie locale.
   Réponse, même code dans `index.html` et `scan.html` (à garder aligné) : clé localStorage
   `collection_pokemon_pending` = `{c:{idCarte: n°}, w:{idCarte: n°}}`, remplie par `markPending()` à
   chaque ajout/retrait/état/langue/souhait, vidée par `clearPending()` seulement quand le serveur a
   confirmé. `saveCloud()` n'envoie plus que ces cartes (`updateDoc` + `new FieldPath("cards", id)` —
   les ids contiennent des points, ex. `sv03.5-001`, d'où `FieldPath` — et `deleteField()` pour un
   retrait) ; `saveCloud(true)` = document entier, réservé au 1er envoi (rien en ligne, ou
   `not-found`) et au choix explicite « garder la locale ». `mergeRemote()` adopte la version en
   ligne en gardant la valeur locale des cartes au journal, puis elles sont renvoyées (aussi au
   retour du réseau / de l'appli au premier plan, `flushPending()`). Testé avec un faux Firestore
   partagé entre deux « appareils » (`scratchpad/sync_journal_test.py`, 18 vérifications).
   **v43, même jour — la vraie cause chez Ariel : stockage local saturé.** Après la v42 il ajoute une
   carte depuis « À compléter », ferme, rouvre : disparue. Le cache des fiches
   (`collection_pokemon_meta`, ~2 100 caractères par carte, jamais purgé) grossit à chaque master
   set compté ; vers 2 400 fiches il remplit les ~5 M de caractères du localStorage, et tous les
   `setItem` suivants échouent **en silence** (`catch {}`) : collection pas enregistrée, journal pas
   écrit, donc rien envoyé en ligne. Reproduit en test. Réponse : `setCritical()` pour la collection,
   les souhaits et le journal (en cas d'échec, supprime le cache des fiches et réessaie ; repli en
   mémoire `pendingMem` pour que l'envoi parte quand même) ; `persistMeta()` plafonné à `META_MAX`
   (1,5 M de caractères : possédées puis récentes en entier, le reste réduit à versions + rareté
   avec `t = 0`) ; `hydrateMeta()` réduit un cache hérité trop gros. Règle : **aucun cache ne doit
   pouvoir empêcher d'enregistrer la collection**, et un `catch {}` sur une écriture vitale est interdit.
   **v45 (2026-12-23) — scan** : Ariel scanne une carte, l'ajoute, ne la retrouve pas. Cause non
   observée sur son téléphone, deux défauts corrigés : (a) `confirmAdd()` de `scan.html` attendait
   l'envoi en ligne (jusqu'à 4 s) sans aucune réaction du bouton → l'écran « ajoutée » s'affiche
   maintenant tout de suite, avec l'état de l'envoi (`#doneSync` : « Envoi en ligne… », « Enregistrée
   en ligne. », ou « Pas encore envoyée… ») et un verrou anti double appui ; (b) retour à l'appli
   par le bouton Retour : le navigateur peut ressortir `index.html` de sa mémoire (bfcache) avec la
   collection d'avant le scan → `pageshow` (`persisted`) relit le stockage local (`reloadLocal()`)
   puis relance `syncFromCloud()` ; l'évènement `storage` fait de même pour un autre onglet.
   `window.__scanTest.add(carte)` et `window.__test.has(id)` servent aux tests (26 vérifications).
   ⚠️ Un appareil resté sur une version < v42 envoie encore la collection entière : chaque
   téléphone doit accepter la mise à jour. ⚠️ L'appli Yu-Gi-Oh! n'a ni garde-fou ni journal.

## Modèle de données

```js
// owned : cartes possédées, PAR VERSION, chaque exemplaire ayant son propre état/langue (+ t = date d'ajout, depuis la v44)
owned[idCarte] = { v: { "Normale":     [ {cond, lang, t}, {cond, lang} ],
                        "Reverse Holo": [ {cond, lang} ], ... } }
// wishlist : liste de souhaits, par carte
wishlist[idCarte] = true
```

- Versions possibles (libellés FR) : `Normale`, `Reverse Holo`, `Holo`, `1re édition`, `Promo`.
- `CONDITIONS = [Neuve, Excellent, Très bon, Bon, Moyen, Mauvais]`
- `LANGUAGES = [Français, Anglais, Japonais, Allemand, Italien, Espagnol, Chinois, Autre]`
- Chaque **exemplaire** d'une version est un objet indépendant `{cond, lang}` dans un tableau —
  deux exemplaires « Normale » de la même carte peuvent avoir un état et une langue différents.
  La quantité affichée est simplement `tableau.length`.
- La fonction **`migrate()`** convertit automatiquement les anciens formats de données
  (nombre seul, `{qty,cond,lang}` groupé, ou déjà en tableau) vers ce format par exemplaires.
  Elle est appliquée au chargement local ET aux données venues de Firestore. **Ne pas la
  casser** : d'anciennes collections en dépendent.
- Une carte est « possédée » si son entrée existe avec ≥ 1 version (≥ 1 exemplaire). Quand on
  retire le dernier exemplaire d'une version, la version disparaît ; quand il ne reste plus
  aucune version, on **supprime** l'entrée `owned[id]`.

## TCGdex — points clés

- La **liste légère** des cartes (`/cards`, `/sets/{id}`) ne contient que
  `id / localId / name / image`. **Ni versions, ni rareté, ni prix.**
- Versions, rareté et **prix** nécessitent une requête **par carte** : `/cards/{id}`.
  On met donc ces infos en cache local (clé `collection_pokemon_meta`, TTL 24 h).
- **Prix** (champ `pricing` de `/cards/{id}`) : Cardmarket en € (priorité, marché
  européen) et TCGplayer en $ (repli). Règles fines dans `priceForVariant()` :
  - carte à version unique → le prix « de base » Cardmarket lui revient ;
  - Reverse Holo d'une carte **sans** Holo distincte → prix `-holo` Cardmarket (€) ;
  - **`variants_detailed` exploité (2026-08-05)** — `detailedCardmarketPrice()`, essayé en
    priorité avant le repli ci-dessous. Vérifié sur plusieurs cartes réelles de l'API (pas
    seulement lu dans la doc) : le tableau `{type, size, variantId, pricing}` de `/cards/{id}`
    donne un prix Cardmarket **propre à chaque produit distinct** — utile quand une carte a
    une version Holo vendue comme un produit à part (idProduct différent de Normale/Reverse).
    Piège découvert en creusant : le `type` d'une entrée ne dit pas quel champ lire à
    l'intérieur — une entrée `"reverse"` reste **toujours** le parallèle brillant du produit
    auquel elle appartient (ce produit peut être celui de Normale OU celui de Holo selon la
    carte), donc ses propres champs `avg`/`trend` décrivent l'AUTRE version de ce même
    produit, jamais Reverse Holo elle-même — d'où l'usage systématique du suffixe `-holo`
    pour elle, alors que `normal` et `holo` sont chacun la version de base de leur produit
    (partagé ou dédié) et utilisent directement leurs propres champs. Confirmé par comparaison
    directe : sur `swsh4-25`, Holo a son propre `idProduct` (avg 8.61 €) alors que Normale et
    Reverse partagent le même produit (avg 2.49 € / avg-holo 3.53 €) ; sur `swsh3-25`
    (Heatran, sans version Normale), Holo et Reverse partagent un seul produit où c'est cette
    fois `avg` qui vaut pour Holo (0.31 €) et `avg-holo` pour Reverse (0.77 €) — la règle
    « `reverse` = toujours `-holo` » tient dans les deux cas, contrairement à une règle qui
    se serait basée sur la présence d'une version Normale.
  - Cache : `variantsDetailedByCard[cardId]`, persisté dans `collection_pokemon_meta` (clé
    courte `d`), même cycle de vie que `variantCache`/`pricingByCard` (TTL 24 h).
  - Si l'entrée correspondante est absente ou sans prix (ex. `variantId:"generated"` sans
    `pricing` du tout, observé sur certaines cartes), repli intact sur l'ancienne logique
    (`-holo` du prix de base, ou TCGplayer) — donc pour une carte avec Holo distincte, le
    cas Reverse Holo qui retombait avant sur TCGplayer $ (« Cardmarket ne distingue pas les
    deux ») ne devrait plus quasiment jamais s'y retrouver, mais le repli reste utile en
    sécurité pour les entrées incomplètes.
  - **Bug corrigé au passage** (indépendant de `variants_detailed`) : les clés TCGplayer
    utilisées pour Holo/Reverse Holo étaient `"holo"`/`"reverse"`, alors que l'API renvoie
    en réalité `"holofoil"`/`"reverse-holofoil"` — ces deux variantes retombaient donc
    silencieusement sur le prix TCGplayer de la version **Normale** au lieu du bon
    sous-objet, depuis l'écriture initiale de `priceForVariant()`. Corrigé.
  - ⚠️ **Décalage observé entre le dépôt source et l'API publique** : pour une carte toute
    récente (`me04-007`, série sortie 22/05/2026), le dépôt GitHub public
    (`tcgdex/cards-database`, `data/{Série}/{Set}/{numéro}.ts`) listait déjà la version
    Reverse Holo, mais `/cards/{id}` (et `variants_detailed`) ne la renvoyait pas encore —
    `variants.reverse` restait à `false` pour toute la série (`cardCount.reverse: 0`).
    Décidé de ne rien coder côté appli (2026-08-03) : c'est un délai de publication TCGdex,
    pas un manque permanent ni un bug d'ici — se corrige tout seul quand ils republient
    l'API. S'est reproduit avec « Règne Delta » (`me06`, sortie 06/11/2026 : variantes
    ajoutées au dépôt source le 15/11, API toujours à `reverse: 0` le 17/11). **Réponse
    livrée le 2026-11-17 (v36)** : dans la fiche carte, bloc replié « Il manque une version ? »
    (`<details class="extra-versions">`, affiché dès que `variantCache` est chargé et qu'une
    version de `VARIANT_ORDER` manque) → chips `.extra-version` ; un clic range la version dans
    `extraVariants[id]` (Set, **mémoire de session seulement**), `variantsFor()` l'ajoute à la
    liste avec l'étiquette `.vtag` « non référencée » et son formulaire état+langue s'ouvre.
    Une fois l'exemplaire confirmé, la version vit dans `owned[id].v` comme les autres (donc
    persistée et synchronisée) ; retirer le dernier exemplaire l'oublie aussi côté
    `extraVariants`. Sans prix tant que TCGdex ne la référence pas (`priceForVariant` fait
    comme avant). Chips désactivées pendant la synchro (`canEdit()`). **v37** : « 1re édition » et
    « Promo » ne sont proposées que pour les blocs `base` (Gym et promos Wizards compris) et
    `neo`, ou si le bloc est inconnu (`setBlockById` vide) ; `loadBlocks()` re-rend la fiche
    ouverte à l'arrivée des blocs. `window.__test` (`openCard(id)`, `blockOf(sid)`) sert aux
    tests. Testé en headless (`scratchpad/extra_version_test.py`, 17 scénarios, API
    `/cards/{id}` simulée, me06 et base1).
  - **Prix des « 1re édition » (2026-12-23, v52)** — avant, la 1re édition reprenait le prix de la
    version illimitée (Lugia `neo1-9` : 309 € affichés). `firstEditionPrice()` : (1) entrée de
    `variants_detailed` dont `stamp` contient 1re édition / 1st-edition ET dont le produit
    Cardmarket diffère de celui de la carte → sa cote en € (Set de Base : Dracaufeu 3 096 €,
    Pikachu 171 €) ; (2) sinon TCGplayer `1st-edition-holofoil` / `1st-edition` / `1st-edition-normal`,
    **`marketPrice` seulement** (ventes ; `midPrice` est un prix d'annonce, 6 750 $ sur `neo4-107`
    sans aucune vente) → cote en $ (Neo, Rocket, Gym…) ; (3) sinon prix de la version illimitée
    avec `note` « cote illimitée, faute de mieux ». `note` est affichée à côté du prix (`.vnote`).
    ⚠️ Ce sont des cotes de cartes surtout **anglaises** (le produit séparé du Set de Base est la
    « sans ombre » anglaise) : pas de cote propre aux « Édition 1 » françaises. Porté dans
    `scan.html` (`pricesOf`) et `tools/psa_collection_value.py` — trois copies à garder alignées.
    La valeur totale mélange donc davantage de $ (comptés à part, comme avant).
  - **Autres sources de prix — recherche du 2026-12-23** (pays/langue, 1re édition, gradées ; demande
    d'Ariel). Lu dans les docs, pas encore testé avec une clé : **PokeTrace** (`api.poketrace.com/v2`,
    en-tête `X-API-Key`, recherche par `cardmarket_ids` = notre `idProduct` TCGdex) est la seule à
    donner France × langue française (annonces Cardmarket actives, pas des ventes) + gradées par
    note ; gratuit = 100 req/jour, US et cartes brutes seulement ; Pro 19,99 $/mois pour l'Europe et
    les gradées. Gratuits : CardTrader (offres par langue/pays, jeton de COMPTE à ne jamais exposer),
    PokemonPriceTracker (gradées, 100 crédits/jour, eBay US), TCGCSV (1re édition en $, sans clé,
    sans CORS). Rien de gratuit et fiable pour un prix « carte française » par version ; PCA absente
    partout ; `tcgdex/price-history` abandonné (juin 2025). Aucune clé dans la page : passer par un
    script planifié qui publie un JSON. **En cours** : `tools/price_probe.py` + workflow manuel
    « Sonde prix (manuel) » (`price-probe.yml`), qui attend le secret `POKETRACE_API_KEY` (clé
    gratuite à créer par Ariel) pour vérifier la liaison sur 5 cartes ; journaux publics, la clé
    n'est jamais affichée. **1er essai avec la clé d'Ariel (2026-12-23)** : la recherche par
    `cardmarket_ids` répond 403 `UPGRADE_REQUIRED` (« EU market data requires a Pro plan ») → la
    sonde cherche d'abord par `tcgplayer_ids` (`variants_detailed[].thirdParty.tcgplayer` de TCGdex).
    Les journaux d'Actions ne sont PAS lisibles sans connexion, même dépôt public : Ariel les lit
    avec `gh run view <id> --log` sur sa machine « maison » (où `gh` est connecté).
    **Résultat du gratuit (même jour)** : 5 cartes sur 5 retrouvées par `tcgplayer_ids` (une fiche par
    variante) ; prix en $ PAR ÉTAT (DAMAGED … NEAR_MINT) chez TCGplayer et eBay US avec nombre de
    ventes ; population de gradation (total, taux de 10, par note) ; `gradedOptions` liste les notes
    existantes mais AUCUN prix gradé ; `cardmarketId` vide et `markets.EU = {available:false,
    reason:"plan"}`. Qualité inégale : 1re éditions incohérentes entre sources (Dracaufeu 500 $
    TCGplayer / 5 215 $ eBay ; Lugia 161 $ / 2 056 $), « sans ombre » étiquetée Unlimited. Limite de
    rafale : ~1 requête / 2 s. Rien intégré dans l'appli ; France et gradées = Pro, non testé.
    **Sonde CardTrader** (`tools/cardtrader_probe.py`, même workflow, entrée `source` = `cardtrader`
    par défaut ou `poketrace`) : attend le secret `CARDTRADER_TOKEN` (jeton de COMPTE d'Ariel, jamais
    affiché, pas plus que `/info` ni les pseudos vendeurs). Écrite de mémoire (doc en 403 d'ici),
    défensive : affiche les champs réellement reçus, puis les offres groupées par langue × pays
    vendeur × état. **Résultat avec le jeton d'Ariel (2026-12-23)** : 5 cartes sur 5 retrouvées par
    `card_market_ids` du modèle (`/blueprints/export?expansion_id=`, extension trouvée par son nom
    anglais TCGdex) ; `/marketplace/products?blueprint_id=` renvoie TOUTES les offres (76 à 497), en
    EUR, avec `properties_hash` (`condition`, `pokemon_language`, `first_edition`, `pokemon_reverse`,
    `signed`), `graded` (booléen seul : ni note ni société) et `user.country_code`. La LANGUE change
    fort le prix (Dracaufeu Set de Base « Slightly Played » : it 400 €, en 696 €, fr 750 €) et une
    1re édition française apparaît (920 €, Played). Mais place de marché surtout italienne : offres
    en français rares (4 sur 144 pour Dracaufeu, 0 pour Lugia, 1 sur 410 pour une commune récente),
    vendeurs en France quasi absents → pas de « prix France » ; prix d'annonce avec aberrations
    (16 630 €, 20 000 €). Rien intégré ; piste : indication « offres en français » sur les cartes
    de valeur, via un script planifié écrivant un rapport privé (jamais le jeton dans la page).
- Regroupement des séries par **bloc/génération** via `/series` et `/series/{id}`.

## ⚠️ Pièges connus (déjà rencontrés — ne pas refaire)

1. **CSS : le bloc `@media` doit être en FIN de feuille de style.** À priorité égale,
   la dernière règle gagne. Une media-query placée avant la règle de base `.grid` était
   silencieusement écrasée → le responsive ne s'appliquait pas. Toute règle responsive
   va après les règles de base.
2. **PWA : incrémenter `VERSION` dans `public/sw.js` à CHAQUE déploiement** (`"v3"` → `"v4"`…, v52 le 2026-12-23 ; l'appli Yu-Gi-Oh! a son propre `public/yugioh/sw.js`, « y1 »…).
   Sinon l'ancienne version reste en cache chez les utilisateurs. Un bandeau
   « Nouvelle version disponible » gère la bascule côté client.
3. **Service worker et navigation** : ne PAS renvoyer `index.html` pour toute navigation
   (ça masquait `test-scan.html`). Le repli sur l'accueil ne doit se faire que **hors-ligne**.
4. **Cache navigateur tenace (corrigé)** : le service worker mettait bien à jour son
   `VERSION`, mais son étape d'installation utilisait `caches.addAll()` — un simple `fetch()`
   qui pouvait renvoyer la page déjà présente dans le **cache HTTP du navigateur**, recachant
   ainsi l'ANCIENNE page sous le nouveau numéro de version. D'où le besoin de tester en
   navigation privée (aucun cache HTTP à contourner). Corrigé par deux changements : (1)
   `sw.js` fetch chaque fichier avec `{ cache: "reload" }` pour forcer le réseau ; (2)
   `firebase.json` envoie `Cache-Control: no-cache` sur les `*.html` et `sw.js` (le navigateur
   revalide toujours avant d'utiliser une copie en cache). La navigation privée ne devrait
   plus être nécessaire pour voir une mise à jour — si le problème revient, vérifier que ces
   deux points n'ont pas été défaits.
5. **Empreintes visuelles : le calcul Python (`tools/build_hashes.py`) et le calcul
   JavaScript (`test-scan.html`) doivent être identiques OCTET POUR OCTET.** Ils utilisent
   un moyennage par blocs sans interpolation (`box_resize`) et des arrondis harmonisés
   (`round`, pas de troncature). Toute modification d'un côté doit être répercutée et
   revérifiée de l'autre.

## Vinted / PSA — système « bonnes affaires » (2026-09-05, Option B)

But : repérer sur Vinted les cartes Pokémon gradées **PSA** vendues sous leur valeur.
Demandé par Ariel. PSA choisi (pas PCA) car marché plus liquide. Chaîne en 3 temps,
tournant dans **`.github/workflows/scrape-vinted-psa.yml`** (**⏸ cron désactivé le
2026-11-22** à la demande d'Ariel, qui n'utilise pas la page : ses déploiements toutes les 3 h
avaient rempli le quota de stockage Firebase Hosting — 429 `RESOURCE_EXHAUSTED` depuis le 20/11 ;
reste lançable par `workflow_dispatch`), qui déploie Firebase lui-même (un commit via `GITHUB_TOKEN` ne
redéclenche pas `deploy.yml`).

1. **`tools/scrape_vinted_psa.py`** (stdlib seule) → `public/vinted-psa.json`.
   Lit la **page catalogue HTML** de Vinted (rendue serveur) : `/api/v2/` est bloquée
   par DataDome, la page HTML non. Motifs regex sur les tuiles `product-item-id-…`.
   Garde les annonces dont le titre contient « PSA ». Extrait id, lien, titre, marque,
   état, prix, prix total, photo, grade (1-10), n° de carte si présent.
2. **`tools/enrich_psa.py`** (requests, pillow, numpy, rapidocr-onnxruntime, playwright,
   **playwright-stealth**) :
   - **OCR du n° de cert** (8-9 chiffres) sur les photos `f800` de chaque annonce
     (RapidOCR, recadrages `top`/`upband` × échelles 2 et 3, **vote** entre lectures).
     ~80 % de réussite sur les annonces qui montrent le label. Bien meilleur que l'OCR
     des numéros de carte (le cert PSA est noir sur blanc, police fixe).
   - **Fiche PSA (depuis le 2026-09-23) : compte connecté, tRPC `researchJourney.*`**
     (`psa_client.PsaSession`, même session que l'estimation gradée ; `_trpc()` encode
     l'entrée en base64 comme l'API des prix). Trois appels par cert, aucun quota, aucune
     page /cert : `getCertDetails {certNumber, department:"PSA", funkoLookup:false}` →
     subject, brand, cardNumber, variety, year, grade « MINT 9 », gradeValue, **specId** ;
     `getPopulationSummary {specId, department:"psa"}` → `grade10…grade1_5{totalCount}`
     (pop = note du cert, pop_higher = somme au-dessus) ; `getSpecDetails` → set +
     `populationUrl`. Puis **estimation = ventes PSA** (`price_summary(spec_id)`) : moyenne
     à la note du cert sur 6 mois (sinon 12), ≥ 3 ventes ; « confiance » recalculée d'après
     le nb de ventes (≥ 20 High, ≥ 8 Moderate, sinon Low) pour garder la règle `deal`.
     Vérifié contre l'ancienne page : pop 31 918 vs 31 616 (a grossi), 126,7 $ vs
     121 $ « PSA Estimate ». Champs ajoutés : `spec_id`, `source`, `sales`, `sales_months`,
     `priced_at` (fiche sans estimation reprise le lendemain). 💡 Astuce de découverte :
     un nom de procédure inconnu → NOT_FOUND ; une entrée incomplète → le **schéma
     attendu** en clair (c'est comme ça que `funkoLookup` a été trouvé).
     ⚠️ **Connexion PSA depuis GitHub Actions — vraie cause trouvée le 2026-10-05**
     (`tools/psa_diag.py` + workflow manuel `psa-diag.yml`, 3 runners). Ce n'était PAS
     « Cloudflare un jour sur deux » : (1) le critère de succès de `_login_flow` avait un
     second test (« le titre n'est plus Sign In ») qui se déclenchait sur une page de
     redirection transitoire → faux « connexion PSA OK » sans cookie `accessToken`, d'où
     les « connecté mais la session n'est pas acceptée » (11 passages sur 16, 2 jours de
     suite pour `graded-value`) ; seul `accessToken` fait foi désormais. (2) En partant
     directement de `app.collectors.com/signin?b=psa&r=…`, l'étape de retour
     `psacard.com/login/collectorsid` répond 307 → `handlebrandtokenredirect` →
     `/unauthredirect` → formulaire e-mail vide (refus silencieux) sur les IP de runner ;
     en partant de **`psacard.com/myaccount`** (qui pose ses cookies puis redirige vers
     Collectors), la même étape répond → `/login/collectorsid/finalize` et la session
     est bonne, `requests` compris : 3 runners sur 3, là où l'entrée directe échouait 3
     sur 3. `SIGNIN` = /myaccount, `SIGNIN_DIRECT` = l'ancienne (2e essai seulement).
     `PSA_TRACE=1` affiche la chaîne de redirections (URL sans paramètres : le dépôt et
     ses logs sont publics, ne jamais tracer de jeton). Autre constat du diagnostic : une
     fois connecté, **toute navigation** vers une page psacard.com reçoit le challenge à
     case à cocher (même depuis chez Ariel), mais l'API tRPC répond à `requests`.
     **2e chemin (jeton, sans session)** : API publique officielle
     `api.psacard.com/publicapi/cert/GetByCertNumber/{n}` (`authorization: bearer`,
     100 appels/jour, swagger `/publicapi/swagger.json`, pas de prix). Jeton généré par
     Ariel et posé en secret `PSA_API_TOKEN`, MAIS le compte répond 403 « Access to this
     API is limited to approved customers » : PSA n'approuve pas les comptes grand public
     automatiquement (demande à `collectors-apis@collectors.com` si un jour utile). Le code
     est prêt si l'accès s'ouvre.
     **3e chemin (repli)** : page `psacard.com/cert/{n}/psa` en Chromium
     headless + playwright-stealth, parse du flux RSC (Subject, Item Grade, « PSA
     Estimate » + confiance, « PSA Population »/« PSA Pop Higher »). **Bloqué depuis le
     2026-09-22** : challenge Cloudflare **à case à cocher**, même connecté, depuis les IP
     GitHub ET depuis chez Ariel (3 runs annulés à 35 min, vérifié par capture d'écran) —
     alors que l'API des prix répond toujours. Gardé au cas où PSA relâche ; s'arrête
     après 2 blocages consécutifs (20 s max par page).
   - **Calcul bonne affaire** : `ratio = prix_€ / (est_$ × taux_USD→EUR)`. Marquée
     `deal` si `ratio ≤ 0.80` ET confiance `High` ou `Moderate`. Taux via
     frankfurter.app (repli open.er-api.com), caché ~20 h.
   - **Cache `public/psa-cache.json`** : `{_meta:{fx…}, items:{<idVinted>:{cert,…}},
     certs:{<cert>:{Subject,…,est_usd,confidence,checked_at}}}`. Carte/grade d'un cert =
     permanents ; estimation re-vérifiée après `CERT_TTL_DAYS=30`. Une annonce sans cert
     lisible n'est pas re-tentée avant `OCR_RETRY_DAYS=10`. **Versionné** → le cache
     survit aux runs et se construit dans le temps.
   - Brides par passage : `--max-ocr` (défaut 40 ; **100** dans le workflow) et
     `--max-lookups` (défaut 20 ; **100** dans le workflow, ~6 s par fiche via la session ; GitHub ne lance en pratique que ~4 passages/jour sur les 8 planifiés).
     ⚠️ **Volume constaté (2026-09-23)** : Vinted reçoit ~1 000 annonces PSA/jour et la
     page ne montre que les ~230 plus récentes ; entre deux passages de 6 h il ne restait
     que 0-26 annonces en commun → avec 30 OCR × 4 passages/jour, 200/233 annonces
     affichées n'avaient jamais été lues (« cert. non lu » = jamais tenté, pas un échec
     d'OCR, qui réussit ~77 %). D'où : OCR ~10 s/annonce, 100 par passage **toutes les
     3 h** (`timeout-minutes: 55`), et les annonces **les plus chères d'abord**.
   - La phase PSA est enveloppée d'un `try` : quoi qu'il arrive côté PSA, les certs lus
     par l'OCR sont écrits et committés (avant, un run tué par le timeout perdait tout).
   - ⚠️ **DataDome côté Vinted** : à 100 pages d'annonce par passage, les 403 arrivent
     après ~30 pages en 5 min (1er run à 100 : 68 refus). Réponse : 3 s entre annonces,
     pause 60 s puis 120 s au refus, arrêt de la phase au 3e refus consécutif **sans rien
     écrire dans le cache** (les annonces non lues sont reprises au passage suivant).
   - `--no-psa` = OCR seul (pas besoin de Playwright). `--limit N` pour tester.
3. **`public/vinted.html`** lit `vinted-psa.json` : grille avec badge grade, ligne PSA
   (estimation €, pastille ratio verte/ambre/grise, confiance), surlignage vert des
   `deal`, bascule « Bonnes affaires », tris (dont « Affaires d'abord » et « Ratio »),
   lien vers la fiche PSA. Style/thème repris de l'appli. **Pas encore de lien depuis
   l'en-tête d'`index.html`** (comme `test-scan.html`) — à ajouter quand validé par Ariel.

⚠️ **Deux fichiers dupliquent la logique de reconnaissance** au total dans le projet
(`scan.html`/`test-scan.html` pour les cartes ; `enrich_psa.py` est indépendant mais
son OCR de chiffres suit les mêmes leçons). Toute leçon OCR se répercute.

⚠️ **Scraper Vinted + ventes PSA par compte = contraire aux CGU** (la fiche par cert passe
désormais par l'API officielle, elle, autorisée). Usage perso, faible volume, cache 30 j.
Assumé. Le blocage Cloudflare « même avec stealth » redouté ici est arrivé le 2026-09-22
(voir « Fiche PSA » ci-dessus) ; la réponse a été l'API officielle, pas un proxy.

⚠️ **Bruit connu** : des annonces de bourrage de mots-clés (« psa pca tcg ») montrent
parfois un slab PSA d'une autre carte (vu : un cert de carte de foot). L'OCR lit ce
cert ; la fiche PSA récupérée ne correspond pas à l'annonce. Sans conséquence (pas de
`deal` Pokémon faussé) mais à garder en tête si on resserre plus tard.

**Accès depuis l'appli (2026-09-18)** : **easter egg** — appui long (1,2 s) sur la Pokéball de
l'en-tête d'`index.html` ouvre un petit menu (`#eggMenu`) vers `vinted.html` et
`graded-value.html`. Volontairement non découvrable (Ariel veut garder ces pages pour lui
tant qu'elles ne sont pas « officielles »). Pas de lien visible ailleurs.

**Non encore fait / à décider** : lien visible dans l'en-tête ; filtrage du bruit ;
ajouter au précache du service worker ; ajout direct à la wishlist depuis la page.

⚠️ **Bug vécu (2026-09-09 → 17)** : Vinted a changé le nom de fichier des photos (numérique →
hexadécimal) ; `RE_F800` ne matchait plus rien et l'OCR échouait silencieusement 8 jours
(953 entrées `no_photo` à note vide). Si `cert lu` s'effondre, vérifier d'abord ce motif.

## « Et si elle était gradée ? » — estimation de la collection via PSA (2026-09-17)

But (demande d'Ariel) : pour ses cartes au-dessus d'un seuil (10 €), estimer ce qu'elles
vaudraient gradées, d'après les **vraies ventes PSA**, avec une décote « gradée en France ».
Page dédiée, séparée de l'appli (choix d'Ariel).

**Accès PSA — ce qui a été vérifié le 2026-09-17** : la recherche par nom, les prix et le
rapport de population sont derrière une **connexion** (compte PSA gratuit d'Ariel,
identifiants dans `~/.psa.env` en local — jamais dans le dépôt — et secrets GitHub
`PSA_EMAIL`/`PSA_PASSWORD`). Une fois connecté, TOUT passe par `requests` + cookies (Cloudflare
accepte le cookie `cf_clearance`) ; seule la connexion elle-même demande Chromium + stealth.
- Index : `/pop/tcg-cards/156940` (années) → `/pop/tcg-cards/{année}/{id}` (séries, rendu serveur).
  Nommage : « Pokemon Sword & Shield Silver Tempest », « Pokemon Jtg EN-Journey Together »,
  « Pokemon Mew FR-151 » (code de langue avant le tiret), « Pokemon French » = Set de Base FR
  1999, « Pokemon Game » = Set de Base EN. Séries FR modernes : rares (151 en 2024…).
- Population : `POST /Pop/GetSetItems` {headingID, categoryID:156940, length:500} → toutes les
  cartes d'une série, `SpecID` + `Grade1..Grade10`. Les **Reverse sont des lignes à part**
  (« Venonat-Reverse Foil », même `CardNumber`).
- Ventes : `GET /api/psa/trpc/researchJourney.getPriceSummary?batch=1&input={"0":"<base64 de
  {"json":{specId,department:"psa",salesSummaryType:"GRADES",gradingType:"ALL",
  qualifiers:"NON_QUALIFIERS",timeRange:N}}>"}` → par note : quantity, averagePrice,
  latestPrice. **`timeRange` = nombre de mois** (0 = toutes époques ; ≥ 30 ≈ tout).
- La page de cert publique affiche une « PSA Estimate » ≈ moyenne 6 mois.
- **Turnstile interactif (2026-09-18)** : selon l'IP (et après beaucoup d'activité), les pages
  « pop » (`/pop/...`, `/Pop/GetSetItems`) reçoivent un challenge **à case à cocher**,
  infranchissable en headless — alors que l'**API des prix répond toujours**. D'où :
  index des séries versionné (`tools/psa-sets-index.json`, 60 j) et population par série
  versionnée (`tools/psa-pop/{id}.json`, champs allégés, 30 j), tous deux **conservés même
  périmés** si PSA refuse ; `alive()` teste l'API des prix, pas les pages pop ; si `requests`
  est refusé après connexion, les requêtes passent par le navigateur resté ouvert
  (`use_browser`, fetch dans la page) ; une carte en échec = statut `psa_error`, le run continue.
  Le workflow committe ces caches. Un run sans cache pour une nouvelle série peut donc
  échouer sur cette série jusqu'à ce qu'une IP « propre » passe (le lendemain, en général).
- **Pièges Cloudflare appris en testant (6 essais)** : (1) la connexion n'est réussie que quand
  le cookie `accessToken` ET le `cf_clearance` de **psacard.com** sont posés — l'URL reste un
  moment sur `/signin` et les cookies `collectors.com` seuls donnent des 403 ; (2) sur
  `/Pop/GetSetItems`, envoyer des en-têtes « complets » (Origin, Content-Type, Accept)
  DÉCLENCHE le challenge — garder `X-Requested-With` + `Referer` seulement ; (3) un 403
  « Just a moment » isolé arrive même avec une session valide → attendre et réessayer
  avant de se reconnecter ; détecter le challenge sur `<title>Just a moment`, pas ailleurs.

**⏸ Depuis le 2026-11-22, le passage quotidien ne fait plus que la sauvegarde** (`--backup-only`) :
PSA refusait la session depuis le 17/11 (« connecté mais la session n'est pas acceptée » — l'API
des prix ne répond plus `salesSummary`, cause non diagnostiquée) et Ariel n'utilise pas la page.
Estimation lançable à la main : Run workflow, case `estimate`. Plus de déclenchement sur `push`.

**Pipeline `tools/psa_collection_value.py`** (workflow `graded-value.yml`, 1×/jour 05:41 UTC) :
collection Firestore (SDK Admin, compte de service `github-deploy@…` avec rôle Cloud Datastore
User ; uid retrouvé par `users.email == PSA_EMAIL`) → TCGdex FR+EN par carte (nom, numéro,
set, prix Cardmarket par version — **port Python de `priceForVariant()`**, à garder aligné avec
index.html) → éligibles = prix € ≥ seuil ET état Neuve→PSA 10 / Excellent→PSA 9 → série PSA
(`match_set`, mémorisé dans `tools/psa-sets-map.json`, entrée manuelle `{"psa_id","psa_name"}`
prioritaire) dans la langue de la carte puis anglaise (**repli EN aussi si la carte manque dans
la série FR** ; `proxy_lang:"EN"`) → ligne de population (`find_row` : numéro + Reverse/non +
nom EN) → ventes sur `--months` (6), repli 12 puis 0, **première fenêtre avec ≥ MIN_SALES=3
ventes** (sinon `thin:true`) → `est_eur = moyenne × fx`, `est_eur_france = × (1 − décote 0.15)`.
**Notes 10, 9 et 8 conservées pour chaque carte** (`psa.grades`, l'API les renvoie d'un coup) ;
si la note visée n'a aucune vente, l'estimation principale prend la note inférieure la plus
haute qui en a (`psa.grade_used` ≠ `target_grade`, signalé sur la page). Seuil gardé à 10 €
(choix d'Ariel, 2026-09-18) : avec sa collection (410 cartes) ≈ 6 lignes éligibles.
Rapport écrit dans `graded_reports/{uid}` (règle Firestore : lecture propriétaire, écriture
interdite côté client — **à publier à la main dans la console**). `--owned-json` + `--dry-run
--out` pour tester sans Firestore. Testé le 2026-09-17 sur un échantillon (Lugia V ST 361 € →
PSA 10 ≈ 992 €, 911 ventes/6 mois).

**Page `public/graded-value.html`** : Firebase (config publique, session partagée avec l'appli),
lit le rapport, totaux, filtres note/texte, tri gain/ratio/prix, badges « via EN » et « peu de
ventes », listes repliées des non chiffrées (sans vente / carte absente / série absente), et depuis le
2026-11-04 la liste **« Au-dessus du seuil dans l'appli, mais écartées avant PSA »** (`report.excluded`,
motifs `cond` = état autre que Neuve/Excellent, `usd` = prix connu seulement en $ TCGplayer, `cumul` =
prix unitaire sous le seuil mais valeur cumulée de la carte ≥ seuil — l'appli affiche le cumul). Ajoutée
parce qu'Ariel voyait 8 cartes > 10 € dans l'appli et 3/4 dans la page, sans explication possible : les
lignes écartées n'étaient que comptées dans le log du workflow (illisible sans jeton, dépôt public ou
pas). Le rapport ne se régénère qu'au passage quotidien (ou « Run workflow » à la main).

⚠️ Limites assumées : PSA = surtout cartes anglaises (une carte FR moderne est estimée via sa
version EN) ; la décote 15 % est une hypothèse ; contraire aux CGU PSA (usage perso, ~1 run/jour,
caches 7 j). Le classificateur de Claude Code bloque les scripts qui se connectent à PSA :
règle locale `Bash(/home/kiuyte/ma-collection-pokemon/.venv/bin/python3:*)` dans
`.claude/settings.local.json` (git-ignoré) ; la commande doit COMMENCER par ce chemin (pas de
`cd` devant) et ne pas écrire de cookies hors espace de travail.

## Ma Collection Yu-Gi-Oh! — seconde appli, `public/yugioh/` (2026-11-02)

Demande d'Ariel : « dupliquer l'appli pour les cartes Yu-Gi-Oh, scan rapide + collection avec prix ».
Décisions prises ensemble : **même dépôt, même projet Firebase (un seul compte pour les deux
applis), dossier séparé** avec sa propre PWA (`manifest.json`, `sw.js` de portée `/yugioh/`,
`VERSION` « y1 », « y2 »… à incrémenter indépendamment de celui de Pokémon) et sa propre
collection Firestore **`ygo_collections/{uid}`** (règle ajoutée dans `firestore.rules` — ⚠️ à
publier à la main dans la console, comme toujours). Accès depuis l'appli Pokémon : menu easter egg
(appui long sur la Pokéball). Lien retour : bouton ⊙ dans l'en-tête de l'appli Yu-Gi-Oh!.

**Étape 1 livrée (noyau)** : parcourir les sets, recherche, fiche carte, ajout d'exemplaires par
impression avec prix, Ma collection (groupée par set, à plat pour un tri par prix), Statistiques
(progression par set, répartition par rareté, cliquables), souhaits, compte + synchro, thème,
bouton Retour Android (même mécanique que Pokémon). **Étape 2 livrée le même jour : scan en
direct** (voir ci-dessous). **Étape 3** : échange / partage si utile.

**Scan en direct (2026-11-02, bouton caméra de l'en-tête, intégré dans `index.html`, pas de page à
part)** — demande d'Ariel : « l'appareil photo direct dans l'application avec un cadre, sans prendre
la photo puis recadrer ». Caméra arrière en `getUserMedia` dans un overlay plein écran (`#scanOverlay`,
z-index 45, SOUS la fiche carte à 50 : la fiche s'ouvre par-dessus la caméra et la fermer reprend la
lecture), cadre au format carte (`.scan-frame`), petite zone `.scan-zone` en bas à gauche du cadre
= là où **toute carte Yu-Gi-Oh! porte son passcode à 8 chiffres** (même numéro dans toutes les
langues = l'identifiant de la base ; les images de l'API, elles, sont des répliques qui écrivent
« Replica » à cet endroit). Boucle `scanTick()` : découpe de la zone (+ marge, `scanZoneRect()` tient
compte du `object-fit: cover`), gris = **canal max(R,V,B)** (pas la luminance : texte noir sur
bordure violette/bleue) puis **binarisation par seuil local** (moyenne de voisinage via image
intégrale, noir si < 0,86 × moyenne − 4 ; polarité auto par la moyenne, 2e essai en polarité
inverse) — la binarisation globale de Tesseract déraillait dès qu'une zone claire (bord de la boîte
de texte) entrait dans la découpe et ne lisait plus que « 1 » ; les **longs traits horizontaux
(> 15 % de la largeur) et verticaux (> 60 % de la hauteur)** sont ensuite effacés de l'image binaire
(bords de boîte de texte, de carte, de pochette). OCR Tesseract.js 5 (chargé à la demande, modèle
`eng`, **liste blanche `0123456789`, PSM 11 « texte épars », `user_defined_dpi` 300** — ⚠️ les PSM 6
et 7 lisaient « 01 » sur une bande pourtant propre dès qu'un reste de bord ou le « 1st Edition » en
contour y figurait ; 11 lit 46986414 à 97 %), puis `scanMatch(text, fuzzy)` : toutes les fenêtres
de 8 chiffres du texte lu, la première qui est une carte connue gagne — **la base sert de somme de
contrôle** ; sinon **une erreur tolérée** (chiffre remplacé, manqué ou en trop) si une seule carte
correspond (signalé « 1 chiffre corrigé » et dans la fiche). Zone passcode large (54 % × 9 % du
cadre, v « y4 ») : l'alignement n'a plus besoin d'être précis. **Code d'édition** (`readSetCode`,
zone pointillée `#scanCodeZone` à droite sous l'illustration, 48 % × 7 % à 68,5 % de hauteur) lu
juste après un passcode reconnu : deux passes OCR (PSM 7 puis 11, lettres+chiffres), texte
normalisé (O→0, I→1) comparé par **distance d'édition** à chaque code connu de la carte décliné
avec les marques de langue (`LOBFR005`, `LOBEN005`, `LOB005`…) ; accepté si ≤ 2 erreurs et qu'un
seul set de la carte atteint ce score → la fiche s'ouvre avec **seulement les impressions de ce
set** (+ celles déjà possédées), les autres derrière « Voir les N autres » ; sinon « Code
d'édition non lu », toutes les impressions. Demandé par Ariel après son 1er vrai scan réussi : la
fiche lui proposait 15 impressions. Anti-rebond par carte (`recentScan`, 4 s comptées depuis la
fermeture de la fiche). Saisie manuelle sous la vidéo : 8 chiffres → fiche (correspondance exacte
seulement), autre chose (ex. `LOB-FR005`, vieilles cartes sans passcode) → ferme le scanner et
lance la recherche. Le scanner est un écran de l'historique (`scan` dans `navSnapshot`). ⚠️ Pièges
vécus : une lecture OCR encore en vol quand on ferme le scanner ou qu'une fiche est ouverte ne
doit rien rouvrir (test `scanLoop` / `openCard` APRÈS l'`await`) ; `scanCanvas` est partagé, ne
jamais lancer deux découpes en parallèle (`window.__scanPause` suspend la boucle pour un
diagnostic). **Fiche carte (y4)** : ajout d'un exemplaire **en un seul geste** (Neuve · Français ·
Illimitée, ou langue/édition du précédent ; à ajuster sur la ligne), plus de formulaire
préalable ; champ **« Filtrer les N impressions »** (code, set, rareté) dès que la carte en a
plus de 6 ; quand un contexte est donné (set affiché, scan), seules ses impressions sont listées. Testé de bout en bout en headless avec une **caméra factice** Chromium
(`--use-file-for-fake-video-capture` + y4m où l'on dessine une carte à bordure violette avec un
petit passcode au bon endroit, `scratchpad/ygo_scan_test.py`, 12 scénarios ; Chrome sert le fichier
à la taille demandée par les contraintes) : reconnaissance en ~1,4 s chargement compris.
**1er essai réel d'Ariel (2026-11-02, v « y2 ») : échec sur plusieurs cartes.** Captures analysées :
(1) pour remplir le cadre (78 vw) le téléphone est à ~5 cm, sous la distance mini de mise au point →
flou ; (2) en 1080p le passcode fait ~12 px de haut, et noir sur bordure violette (carte Fusion
secret rare sous pochette). Réponse (« y3 ») : capture **4K demandée** (`width/height ideal
3840×2160`, on ne lit qu'une petite zone, chaque pixel compte), `tuneCamera()` = **zoom ×2** et
`focusMode: continuous` via `applyConstraints` quand `getCapabilities()` les expose (le zoom permet
de rester à ~10 cm), **bouton lampe torche** si `torch` disponible, bande cible 160 px de haut,
seuil local ci-dessus, et un **aperçu en bas de l'écran** (`#scanPeek` = bande binarisée envoyée à
l'OCR + « lu : … ») pour viser et diagnostiquer. À revalider avec de vraies cartes. Pas de lecture du code
d'impression (ex. `LOB-FR005`, à droite sous l'illustration) pour l'instant : la fiche liste les
impressions, Ariel choisit. `window.__scanDebug()` renvoie la zone découpée et le dernier texte lu
(diagnostic).

**Source de données : API communautaire YGOPRODeck** (`db.ygoprodeck.com/api/v7/`, gratuite, sans
clé, ≤ 20 req/s). Ses règles, respectées : stocker les données localement et **ne jamais afficher
ses images en direct** (blocage d'IP). D'où `tools/ygo_build_db.py` :
- `public/yugioh/db.json` (~3,5 Mo, servi gzippé, chargé une fois au démarrage, réseau d'abord
  avec repli cache dans le SW) : `rar[]`, `sets[] {c,n,d,k}`, `cards[] {id, n (FR), en, t, ty,
  eur (Cardmarket, version la moins chère), usd (TCGplayer carte), s:[[code EN, idx rareté, prix $
  TCGplayer de l'impression, idx set]], im:[ids d'images, illustrations alternatives comprises]}`.
  11 661 cartes sur 14 653 ont un nom FR (sinon nom anglais). Pas de textes de carte (économie
  de 4 Mo). 547 cartes sans aucune impression connue.
- `public/yugioh/img/{id}.webp` : **14 825 vignettes réhébergées, versionnées dans Git** (168 px
  de large, q70, ~130 Mo au total — la source `cards_small` fait 268 px, 320 Mo en q78, trop
  lourd). Images **anglaises uniquement** (l'API n'a pas d'images FR). Choix assumé : Git plutôt
  qu'un second site Hosting (le déploiement Firebase étant un instantané complet, des images
  générées hors Git auraient été effacées par le déploiement du scraper Vinted toutes les 3 h).
  Conséquence : la fiche carte (image à 50 % de largeur) est un peu floue sur écran haute densité.
- Workflow **`.github/workflows/ygo-db.yml`** (lundi 04:41 UTC + manuel) : rebuild db.json (prix),
  vignettes des nouvelles cartes, commit, déploiement Firebase lui-même.

**Modèle de données** (différent de Pokémon, pas de migration commune) :
`owned[passcode] = { v: { "<code normalisé>|<rareté>": [ {cond, lang, ed}, … ] } }`,
`wishlist[passcode] = true`. Une « version » est une **impression** (set + rareté) ; chaque
exemplaire a son état, sa langue et son **édition** (`1re édition` / `Illimitée` / `Inconnue`,
défaut Illimitée). **Code normalisé** = `normCode()` : on retire les lettres de langue entre le
tiret et le numéro (`LOB-EN005`, `LOB-E005`, `LOB-005` et la carte française `LOB-FR005` →
`LOB-005`) ; l'API ne connaît que les codes anglais/américains, la langue de l'exemplaire est
portée par `lang`. Dans `buildIndex()`, les impressions d'une carte sont regroupées par
(code normalisé, rareté, set) ; le prix du groupe est celui de la version `-EN` si elle existe
(la plus proche de la carte française), sinon le premier prix connu ; `≈` devant le prix = repli
sur le prix TCGplayer de la carte (impression sans cote propre). Limite connue : une réédition
qui reprend le même code et la même rareté dans un autre set (ex. LOB 25th Anniversary) partage la
clé de stockage avec l'original.

**Prix** : TCGplayer (marché américain, en $) par impression, **convertis en € avec le taux du
jour** (`api.frankfurter.dev` — l'ancien domaine `.app` redirige sans en-tête CORS, ne pas
l'utiliser depuis le navigateur ; repli `open.er-api.com` ; cache 20 h dans `ygo_fx`) ; sans taux,
affichage en $. Cardmarket € disponible seulement au niveau carte (version la moins chère), affiché
dans la fiche. Même limite qu'en Pokémon : pas de prix € par version.

**Vues / UI** : onglets Set · Ma collection · Statistiques ; sélecteur de set groupé par année
(sets ayant ≥ 1 carte, plus récent d'abord ; le dernier set ouvert est mémorisé, `ygo_last_set` ;
au 1er lancement, le plus récent ayant ≥ 10 cartes). Recherche : nom FR/EN, **passcode** (3 à 8
chiffres), **code d'impression** (`LOB-FR005` accepté, préfixe accepté). Vignette : anneau or =
possédée dans ce set, anneau violet = possédée dans un autre set seulement. Fiche : impressions
possédées d'abord, puis celle du set affiché (`.vcard.here`), puis par date ; 6 affichées, le reste
sur « Voir les N autres impressions ». Testé en headless (`scratchpad/ygo_test.py`, 33 scénarios),
pas encore sur le téléphone d'Ariel. SW « y4 » le 2026-11-02 (scan v3 : zone large, lecture floue, code d'édition, ajout en un geste).

## Déploiement

**Automatique depuis fin juillet 2026** : chaque `git push origin main` déclenche un
déploiement Firebase Hosting via GitHub Actions (`.github/workflows/deploy.yml`). Suivre
la progression sur https://github.com/KKiuyte/ma-collection-pokemon/actions.

1. Incrémenter `VERSION` dans `public/sw.js` si `index.html` ou `sw.js` a changé.
2. `git add`, `git commit`, `git push origin main`.
3. Vérifier en navigation privée sur https://ma-collection-pokemon.web.app (cache tenace).

Le workflow s'authentifie via un compte de service GCP (`github-deploy@ma-collection-pokemon.iam.gserviceaccount.com`,
rôle `roles/firebasehosting.admin`), dont la clé est dans le secret GitHub `FIREBASE_SERVICE_ACCOUNT`.
Si l'authentification échoue, régénérer une clé (`gcloud iam service-accounts keys create`) et la
poser avec `gh secret set FIREBASE_SERVICE_ACCOUNT --repo KKiuyte/ma-collection-pokemon`.

**Dépannage manuel** (si GitHub Actions est indisponible) : Cloud Shell → `cd ~/collection` →
uploader les fichiers modifiés (menu ⋮ → Upload) → `mv -f ~/index.html ~/sw.js public/` →
`firebase deploy --only hosting`. Piège connu : le navigateur renomme les téléchargements
(`index(1).html`), vérifier `ls -lt ~/*.html` avant tout `mv`.

## État d'avancement

Voir `roadmap.md` pour le détail. En résumé :

**Fait** : navigation par série/bloc, recherche (nom, numéro « 074/159 », globale),
filtres, tri, rareté, **versions de carte** avec **exemplaires individuels** (état/langue
propres à chaque copie), liste de souhaits, **prix par version**, **valeur totale** de la
collection (cache 24 h), compte + synchro Firebase temps réel, **PWA** complète (installable,
hors-ligne, bouton d'installation, mise à jour), **mode sombre**, bouton retour en haut,
**statistiques** (progression par bloc, répartition par rareté — les ajouts récents restent
à faire), **liste d'échange** (doubles regroupés par version), **déploiement continu**
(GitHub Actions), **système « bonnes affaires PSA »** (`public/vinted.html` + scripts
`tools/*_psa.py` + workflow dédié — voir section « Vinted / PSA » plus haut ; page pas
encore liée depuis l'appli).

**Scan de carte par photo — intégré dans l'appli mais pas encore testé en conditions réelles**
(voir tout en bas de cette section pour l'état actuel : `public/scan.html`) :
- Approche **gratuite, locale** : empreinte visuelle (grille 12×12, chromaticité
  r/(r+g+b),g/(r+g+b) insensible à l'éclairage) + **lecture du numéro par OCR** (Tesseract.js).
- Idée maîtresse : le **numéro imprimé** « 074/159 » restreint le champ (le total /159
  cible la série par correspondance exacte du `cardCount.official`), l'**empreinte tranche**.
- Résultats mesurés sur une série : ~67 % en 1er (communes 88 %, holos 67 %, full art 43 %).
  La marge distingue bien vrai/faux (~0.012 vs ~0.002) → un **seuil de confiance ~0.005**
  permet de dire « je ne reconnais pas » plutôt que de proposer faux.
- OCR : exiger le motif complet `nombre/nombre`, modes PSM ['6','11','7','4'] SANS arrêt
  anticipé, SANS liste blanche de caractères (sinon les lettres deviennent des chiffres
  parasites), langue 'fra', corrections de confusions (O→0, S→5, B→8, Z→2).
- **Retour d'Ariel après test réel** : l'OCR lit mal des numéros pourtant lisibles à l'œil nu.
  Le mode « lecture complète ou rien » gaspillait toute information dès qu'un seul chiffre
  était mal lu, forçant un repli sur l'image seule *sur tout le catalogue*.
- **Ajouté (non testé en conditions réelles) — lecture partielle par confiance** : si la
  lecture complète échoue, on exploite la confiance par caractère de Tesseract
  (`data.blocks[].paragraphs[].lines[].words[].symbols[].confidence`, seuil `CONF_THRESHOLD = 60`)
  pour construire un motif à trous (ex. `0?4/159`). Les totaux connus (petit ensemble via
  `setOfficial`) et les numéros de série sont filtrés par ce motif AVANT l'empreinte visuelle,
  qui ne tranche plus que parmi les candidats restants au lieu de tout le catalogue. Logique
  testée unitairement (fonctions pures) mais **jamais essayée avec de vraies photos** — la
  structure `data.blocks`/`symbols` de Tesseract.js n'a pas pu être vérifiée en conditions
  réelles depuis cet environnement (pas d'appareil photo). Le diagnostic affiché à l'écran
  (`ocrInfo`) indique si le détail par caractère était disponible ou non.
- **Campagne de test réelle (2026-08-05, 25 cartes, sur téléphone)** :
  - 1re position : 18/25 (72 %) — top 3 : 22/25 (88 %)
  - Marge moyenne quand c'est juste : 0.0078 — quand c'est faux : 0.0013 (bonne séparation,
    confirme le seuil ~0.005 envisagé)
  - Numéro lu et exploité (lecture complète ou partielle) : 19/25 (76 %)
  - Par type : communes/peu communes 8/11 (73 %), holos/reverse 6/6 (100 %,
    net progrès vs 67 % du 1er test — probablement grâce à la lecture partielle par confiance),
    full art/SIR 4/8 (50 %, toujours le point faible malgré un léger mieux vs 43 %)
  - Le top 3 (88 %) est nettement plus fiable que le 1er choix seul (72 %) → piste à retenir
    si on intègre un jour : proposer 3 candidates à confirmer plutôt qu'une seule réponse.
  - **Décision d'intégration pas encore prise** — résultats notés, à rediscuter plus tard.
- **Troisième couche ajoutée (2026-08-05, non testée en conditions réelles) — OCR du nom** :
  en plus du numéro (bas de carte) et de l'empreinte visuelle, `test-scan.html` lit maintenant
  aussi le **nom en haut de la carte** (`readName()`/`extractName()`), pensé pour combler le
  point faible des full art (empreinte peu fiable sur fond très chargé, mais le nom reste
  lisible). Bande de crop `cropRectName()` : haut de carte, largeur limitée à 68 % pour éviter
  le bloc PV/type à droite ; mots à une lettre et « PV »/« HP » filtrés (`NAME_NOISE`) car ils
  débordent parfois sur la bande. Comparaison floue par distance d'édition normalisée
  (`nameSimilarity()`, accents/casse ignorés) contre `c.t` du catalogue (déjà présent, aucune
  régénération du catalogue nécessaire). Toggle Lire/Ne pas lire dans l'UI de test
  (`nameZoneOn`, on par défaut).
  - **Algorithme en cascade** (numéro → nom → image), chaque étage **réduisant** l'ensemble de
    candidats plutôt que de trancher seul, pour qu'une erreur d'un seul OCR n'élimine pas la
    bonne carte : `narrowByName(pool, nameGuess)` ne garde que les candidats à ≤ 0.15 du
    meilleur score de similarité (`NAME_SIM_THRESHOLD = 0.45` sous lequel on ne fait pas
    confiance au nom lu). Appliqué (a) pour départager quand le numéro (lecture complète ou
    motif partiel) laisse plusieurs candidats, et (b) en repli seul quand aucun numéro n'est
    exploitable — nouveau mode « nom » symétrique du mode « motif partiel ».
  - Journal de test étendu : `byName` suit si le nom a effectivement été exploité, comme
    `byNum` pour le numéro ; récapitulatif affiche désormais « Nom lu et exploité : X/Y ».
    Badge visuel bleu (`.badge.nam`) distinct du badge vert du numéro.
  - ⚠️ **Non testé avec de vraies photos** (pas d'appareil photo depuis cet environnement) —
    seulement vérifié par relecture + `node --check` sur le script extrait, et par un test
    unitaire de `nameSimilarity()`/`narrowByName()` avec des chaînes fabriquées (confirmé :
    une lecture bruitée « oracaufeu ex » distingue toujours correctement « Dracaufeu ex » de
    « Dracaufeu » et « Dracaufeu V » dans un mini-catalogue). La bande de crop (haut de carte,
    marge droite pour éviter les PV) est une **première estimation géométrique**, pas calibrée
    sur de vraies cartes — à ajuster selon les résultats du prochain test réel.
  - Double le nombre d'appels OCR par scan (numéro + nom) : la reconnaissance sera plus lente.
    Pas un problème pour la page de test, à surveiller si intégré dans l'appli.
- **Intégré dans l'appli (2026-08-06) — `public/scan.html`, page publique** : bouton caméra
  dans l'en-tête d'`index.html` (`#scanBtn`, à côté du thème/compte) → `scan.html`. Reprend le
  pipeline validé ci-dessus (empreinte + numéro + nom, cascade numéro→nom→image) mais réécrit
  pour un usage réel, pas un banc d'essai :
  - **Plus de choix manuel lire/pas lire** : le numéro est tenté bas-gauche puis bas-droite
    automatiquement (`readNumberBothZones()`, ne tente la 2e bande que si la 1re n'a rien donné
    — évite de systématiquement doubler le temps de lecture), le nom est toujours lu.
  - **Résultat affiché** : 1 seule carte en grand si le numéro/nom-narrowed et l'image seule
    tombent sur la même carte (`agree`, avec un lien « pas la bonne carte » qui révèle 2
    autres possibilités) ; jusqu'à 3 cartes à choisir sinon. Aucun signal exploitable → 3
    candidates par l'image seule (jamais de résultat unique sur l'image seule : on demande
    toujours confirmation dans ce cas, contrairement à `test-scan.html` qui l'affichait via un
    seuil de marge).
  - **Ajout direct à la collection** : sélectionner une carte ouvre un petit formulaire
    version/état/langue (identique à celui de la fiche carte dans `index.html`, versions
    récupérées via `/cards/{id}`), puis écrit dans les **mêmes données** que l'appli
    (`localStorage` clés `collection_pokemon_v1`/`collection_pokemon_wishlist` + Firestore
    `collections/{uid}` si connecté). Bouton « Scanner une autre carte » pour enchaîner.
  - ⚠️ **Piège de cohérence identifié et traité** : `onLogin()` dans `index.html` ne redemande
    confirmation avant de remplacer la collection locale par celle du cloud que sur une
    connexion *interactive* — une session déjà ouverte (cas courant) remplace **sans prévenir**
    dès que les deux diffèrent. Une page de scan qui écrirait juste dans `localStorage` sans
    toucher Firestore risquerait donc de voir la carte fraîchement ajoutée silencieusement
    écrasée à la prochaine ouverture de l'appli. `scan.html` importe donc son propre Firebase
    (même config, non secrète), récupère la version cloud la plus fraîche **avant** d'ajouter
    quoi que ce soit (`onAuthStateChanged` → `getDoc` → fusion), et le bouton « Ajouter » reste
    désactivé (`cloudReady`) tant que cette fusion n'est pas terminée — pour ne jamais pousser
    un `owned` obsolète par-dessus un changement fait depuis un autre appareil.
  - **Scan en direct, sans clic (2026-12-23, v48)** — demandes successives d'Ariel le même jour :
    « sans recadrer », puis « juste une photo et le cadrage se fait seul », puis « rapide, ne plus
    passer par l'appareil photo qui ajoute des clics ». État final dans `scan.html` :
    - **`detectCard(source, iw, ih)`** repère la carte par ses CONTOURS : image réduite à 240 px,
      images intégrales des gradients signés par canal, recherche du rectangle (rapport 0,68 /
      0,716 / 0,75) dont les **quatre côtés ont un contraste intérieur−extérieur de même signe sur
      un même canal** (bande large ±3 px) ; calage fin ±3 px ; puis poussée de chaque côté vers
      l'extérieur (≤ 10 % / 7,5 %) si ≥ 3 côtés trouvent une arête nette, car le meilleur rectangle
      est souvent le cadre intérieur de la carte ; `sure` = côtés nets, carte droite (`straight`),
      proportions et surface plausibles. Deux versions abandonnées, à ne pas refaire : comparaison
      de couleur au fond (v47 : bord gris sur table grise → seul l'intérieur vert était trouvé, 4
      photos d'Ariel sur 5 ratées) ; somme des arêtes sans contrainte de signe (un bord de table
      voisin attirait un côté) ; plafonner la force des arêtes ruine tout (2/14).
    - **Direct** : `startLive()` à l'arrivée sur la page (`getUserMedia`, caméra arrière, mise au
      point continue), `liveLoop()` passe `detectCard` sur la vidéo toutes les ~150 ms, rectangle
      vert `#liveBox` sur la carte ; 3 repérages concordants (`rectIou` > 0,8, donc carte immobile)
      → `liveCapture()` : vraie photo par `ImageCapture.takePhoto()` (2,5 s max) re-détectée, à
      défaut l'image vidéo avec le cadre déjà connu → `showPhoto()` → identification automatique
      (`autoGo`). Caméra coupée pendant le résultat, rouverte par « Scanner une autre carte » et
      « Reprendre ». « Prendre une photo » / « Depuis mes fichiers » restent en secours (cadrage
      automatique aussi, cadre orange ajustable si la carte n'est pas trouvée).
    - Voile gris sur toute la page après une photo : l'ombre du cadre orange débordait de `#stage`
      (`overflow:hidden` ajouté).
    - Mesures (`scratchpad/autocrop_test.py`, `scratchpad/live_auto_test.py`, caméra factice
      Chromium rejouant les photos) : cadrage 12/14 (9 synthétiques + 5 photos d'Ariel
      reconstituées depuis ses captures d'écran ; les 4 photos droites IoU ≥ 0,96) ; en direct,
      repérage ≈ 2 s, identification ≈ 1 à 1,5 s sur PC, bonne carte proposée 3/4 (la 4e : numéro
      mal lu sur une image basse définition). **Limites** : carte penchée (> ~4°) ou sur une pile
      non gérée (pas de redressement ; un cas synthétique à 6° est cadré faux en se disant sûr) ;
      `takePhoto()` et la vitesse n'ont pas été vérifiés sur un vrai téléphone.
    - **v49, même jour (retours d'Ariel après essai réel : « ça marche bien, les cartes sont bien
      identifiées »)** : (1) la photo (`#captureCard`) est masquée dès que l'analyse démarre, le
      résultat tient à l'écran sans défiler — ⚠️ la géométrie du cadre doit être lue AVANT de
      masquer (masquée, tailles = 0 → `getImageData` plantait) ; (2) pied de résultat permanent
      (`resultFooter()`) : « Scanner une autre carte » (rouvre le direct, plus besoin de passer par
      « Prendre une photo » qui ouvre l'appareil photo) et « Recadrer la photo à la main » ;
      (3) **prix dans les résultats**, demandé pour scanner en magasin avant d'acheter :
      `fetchCardData()` (cache par visite) + `pricesOf()` = port de `priceForVariant()` /
      `detailedCardmarketPrice()` d'`index.html` (**à garder aligné**), affiché par version dans
      `.price-slot` (carte reconnue et chaque candidate), avec « Tu l'as déjà ×N ». Mêmes limites
      de prix que l'appli (« 1re édition » reprend le prix de base, Cardmarket = moyenne du marché).
    - **v50, même jour — cadre guide + déclenchement à un appui** (Ariel en magasin : carte sous
      protège-carte avec étiquette de prix sur le bas, reflets, carte de biais → repérage raté ou
      faux). `#liveGuide` (pointillés, 80 % de la hauteur, 63:88, `guideRect()`) : le déclenchement
      automatique exige en plus `rectIou(détection, guide) > 0,4` ; sinon on aligne la carte dans
      le cadre et « Identifier maintenant » (ou un appui sur l'image, `liveManual()`) découpe le
      guide dans l'image vidéo, sans détection. `window.__scanDbg` = dernières lectures OCR.
      Mesuré : carte nette avec étiquette sur le numéro (synthétique, alignée ou décalée de 3 %) →
      « Dracaufeu Radieux » proposé en 1er **grâce au nom** (numéro illisible), prix 20,29 € ; la
      vraie photo d'Ariel reconstituée depuis sa capture (basse définition) → nom illisible, échec :
      non concluant. **Limites restantes** : pas de redressement de perspective (carte de biais =
      à tenir à peu près en face) ; étiquette ou reflet sur le NOM + numéro caché = image seule,
      peu fiable.
    - **v51, même jour — cartes de biais** (Ariel : « si on n'est pas bien perpendiculaire ça ne
      marche pas ») : **`detectQuad()`** remplace `detectCard()` comme repérage principal (photo et
      direct). Arêtes de l'image réduite (240 px) → transformée de Hough guidée par la direction
      du gradient (±5°) → ≤ 22 droites → quadrilatères formés de 2 droites « verticales » + 2
      « horizontales » (écart d'angle ≤ 24°, rapport 0,58–0,86, haut/bas dans un rapport ≤ 1,33),
      notés par le contraste intérieur−extérieur de même signe sur les 4 côtés, puis poussée vers
      l'extérieur (cadre intérieur → vrai bord). **`warpCard()`** redresse (homographie de Heckbert,
      échantillonnage bilinéaire, sortie 63:88 jusqu'à 1408 px de haut) et c'est l'image redressée
      qui part à l'identification (`showPhoto` → `FULL`). En direct, polygone vert `#livePoly`
      (SVG) ; stabilité = coins bougeant de < 3,5 % sur 3 passes. `detectCard()` reste en repli.
      Mesuré (`scratchpad/quad_test.py`) : 6 synthétiques (droite, rotation 12° et 25°, perspective
      haut / côté / mixte) coins à ≤ 3,5 % ; les 4 photos droites d'Ariel IoU 0,83–0,95 ; **sa photo
      de Manternel penchée à ~20° sur une pile est redressée correctement** ; en direct (caméra
      factice) 4 cartes sur 4 proposées, Cryptéro compris. Reste faux : la carte du magasin sous
      étiquette (le repérage prend l'illustration et se dit sûr) → bouton « Identifier maintenant ».
      Carte tournée de plus de ~45° non gérée (les familles de droites s'inversent).
    `test-scan.html` n'a ni le direct ni le cadrage automatique.
  - `test-scan.html` **conservé tel quel**, pas de lien depuis l'appli : reste le banc d'essai
    pour continuer à mesurer la précision (dernier chiffre connu : 72 % en 1er / 88 % en top 3,
    campagne du 2026-08-05, avant l'ajout de la couche nom ci-dessus). Les deux fichiers
    dupliquent le même cœur de reconnaissance (empreinte/OCR) — **toute correction ou réglage
    faite dans l'un doit être répercutée dans l'autre**, même piège que `build_hashes.py`.
  - `scan.html` ajouté au précache du service worker (`APP_FILES` dans `sw.js`) pour ouvrir
    instantanément même en connexion faible ; `catalogue-fr.json` reste chargé à la demande
    (13 Mo, jamais précaché).
  - ⚠️ **Rien de tout ça n'a été testé dans un vrai navigateur** (pas d'appareil photo ni
    d'outil Chrome connecté depuis cet environnement) — vérifié uniquement par relecture et
    `node --check` sur les scripts extraits. Premier vrai test à faire par Ariel sur son
    téléphone : cadrage de la photo, temps de reconnaissance réel (jusqu'à ~11 appels Tesseract
    dans le pire cas — numéro illisible des deux côtés + nom), et surtout que l'ajout à la
    collection se reflète bien dans l'appli principale après un scan.

**Décidé, non retenu** : publication sur les stores (obstacle des 12 testeurs 14 j pour
Google Play ; App Store très difficile + connexion Google KO en webview ; risque de
propriété intellectuelle Nintendo).

## archive/ — à ne PAS supprimer

- `worker-sync.js` : ancien Worker Cloudflare (synchro par code, remplacé par Firebase).
  **Conservé** car il resservira d'intermédiaire si on branche un service de
  reconnaissance payant (la clé d'API ne doit jamais être dans la page web).
- `ma-collection-pokemon.jsx` : tout premier prototype React (Claude Design), jamais
  utilisé. L'appli n'a jamais été en React.

## Conventions de code

- Français pour l'UI, les commentaires et les messages.
- Pas de framework, pas de build. Rester en HTML/CSS/JS simple et lisible.
- CSS : palette beige/orange (variables CSS en tête de `<style>`), formatage sobre.
- Tester la logique avant de livrer (le projet a été construit en validant chaque étape).

## Interface — points de structure

- **Navigation par onglets** : une seule variable `view` (`"set"` | `"collection"` | `"stats"`
  | `"trade"`) pilote la vue affichée, et `render()` synchronise la classe `.on` des onglets
  `#viewTabs`. Il n'y a plus de booléens séparés par vue (`collectionView`/`statsView`/…) :
  ne pas les réintroduire, un seul état évite les combinaisons impossibles.
  Les onglets restent sur **une ligne** avec défilement horizontal (`overflow-x:auto`,
  `white-space:nowrap`) — un onglet supplémentaire défilera au lieu de casser la mise en page.
- **Icônes** : petites SVG inline, construites par `svgIco(paths, cls)` à partir du
  dictionnaire `ICONS`. Trait fin, `stroke="currentColor"` → la couleur est héritée du parent,
  donc compatible clair/sombre sans règle supplémentaire. Plus d'emoji dans les commandes
  (ils rendaient différemment selon l'OS) ; ♡/♥ sont conservés car porteurs de sens et colorés.
- **États vides / erreurs** : passer par `emptyMsg(icon, html)` pour garder icône + texte
  cohérents. La hauteur minimale qui les centre verticalement est **réservée au desktop**
  (`@media (min-width:821px)`) : sur mobile le panneau empilé occupe déjà le haut de l'écran,
  et centrer dans 360 px de plus poussait le texte sous la ligne de flottaison.
- **Statistiques** : les noms de blocs passent à la ligne (pas de troncature `…`). Sous 560 px,
  `grid-template-areas` fait passer la barre de progression **sous** le nom, qui récupère toute
  la largeur. Toute modification de `.stat-row` / `.stat-block-summary` doit garder les deux
  jeux d'aires cohérents (desktop en ligne, mobile empilé).
- **Filtre Rareté à choix multiples (2026-10-20)** : `rarityFilter` est un **tableau** de raretés
  (`[]` = toutes), une carte passe si elle a l'une d'elles (OU). UI = `<details id="rarityBox">`
  (résumé stylé `.ctrl-select` : « Toutes les raretés » / le nom / « 3 raretés ») + liste de cases
  `#rarityList` (44 raretés dans l'API, trop pour des puces), bouton « Toutes les raretés » en tête,
  repli au clic ailleurs. Cache `rarityCache["série|rareté"]` par couple : `rarityMissing()` /
  `rarityReady()` / `ensureRarityIdsForSets()` (une requête `/cards?rarity=…&id=série-` par couple
  manquant). `setRarityFilter(list)` / `resetRarityFilter()` synchronisent état + cases + résumé.
- **Master set (2026-11-26, v38)** : sous la progression de la série (`#master`, `renderMaster()`),
  compte **chaque version** (Normale, Reverse Holo, Holo…) et pas seulement chaque carte. Total =
  versions référencées par TCGdex (`variantCache`) + versions possédées non référencées ; détail des
  manquantes par version. Les versions demandent une requête `/cards/{id}` par carte : bouton
  « Compter le master set » (`computeMaster()`, par lots de 6, échecs réseau signalés + réessayer),
  puis affichage direct grâce au cache 24 h. Puce **« À compléter »** (`filter = "incomplete"`, vue
  Série seulement, `missingVersions()`). Avertissement si aucune Reverse n'est référencée pour la série
  (retard TCGdex sur les séries récentes, cf. me04/me06). Testé en headless (API et Firebase simulés,
  12 vérifications), pas encore sur le téléphone d'Ariel.
  **Versions « hors booster » exclues (2026-12-13, v39, demande d'Ariel)** : TCGdex liste comme
  versions des tirages vendus à part de la série — chez Cardmarket les produits « xCRI » à côté de
  « CRI » (vécu sur Goupelin `me04-013` : « Normale » = Rare mate de deck à 3,44 €, + une Holo
  tamponnée avant-première à ~45 € fondue dans « Holo »). `isExtraVersion(id, nom)` : dans
  `variants_detailed`, aucune entrée de ce type ne partage `pricing.cardmarket.idProduct` de la carte
  ; dans le doute → version du set. ⚠️ v41 : le `stamp` ne tranche que si l'identifiant produit
  manque — la 1re règle écartait tout tampon et déclarait hors booster la série 30e Anniversaire
  entière (toutes ses cartes sont tamponnées `30th-anniversary`, vécu par Ariel le 2026-12-13). Sondé sur 14 séries (Base → Méga-Évolution) : 0 à 5
  versions écartées par série. Ces versions ne comptent ni dans le total ni dans les possédées du
  master set, ni dans « À compléter » ; ligne « N versions hors booster non comptées » ; étiquette
  `.vtag` « hors booster » dans la fiche (elles restent ajoutables). Limites : Cosmos Holo et autres
  tirages que TCGdex ne référence pas restent invisibles ; une Holo tamponnée possédée est rangée et
  cotée comme la Holo du set. **v40, même jour : exclues aussi du set classique** — `ownedInSet(id)`
  (≥ 1 exemplaire d'une version non hors booster) remplace `owned[id]` pour la progression de la série,
  les puces Possédées/Manquantes, l'anneau et la coche de la grille (le badge ×N reste) et la
  progression par bloc des Statistiques ; `ensureOwnedMeta()` charge la fiche détaillée des cartes
  possédées de la série affichée (sans elle, la carte compte, dans le doute). Le compteur d'en-tête et
  la valeur gardent toute la collection. Testé en headless (`scratchpad/master_extra_test.py`, 11
  vérifications).
- **Derniers ajouts (2026-12-22, v44, demande d'Ariel après la perte d'ajouts)** : chaque exemplaire
  ajouté porte sa date `t` (ms) — `copyEntry(cond, lang, t)`, dans `index.html` ET `scan.html` ;
  `migrate()` la conserve (⚠️ ne pas la retirer : `migrate()` reconstruit chaque exemplaire). Tri
  « Derniers ajouts » (`sortBy = "recent"`, `lastAdded(id)` = date la plus récente de la carte) :
  liste à plat comme le tri par prix, cartes sans date à la fin, comptées dans l'indice. Date
  affichée dans la fiche (`.copy-date`). Les exemplaires ajoutés avant la v44 n'ont pas de date, et
  un appareil resté sur une version antérieure l'efface des cartes qu'il réécrit. Testé en headless
  (`scratchpad/recent_test.py`, 6 vérifications).
- **Tri par prix = liste à plat (2026-10-20)** : dans `renderGrouped()` (Ma collection, recherche),
  un tri `price-*` saute le regroupement par série et affiche une seule grille triée globalement
  (« · classées par prix » dans l'indice) — demandé par Ariel pour voir les plus chères en premier.
  Les autres tris gardent les sections par série (le numéro n'a de sens que dans une série).
- **Statistiques → Collection par rareté (2026-10-20)** : chaque ligne de « Répartition par rareté »
  est un `<button class="stat-row stat-link">` → `showCollectionByRarity(nom)` (onglet Collection,
  puce Toutes, cette seule rareté cochée). « Rareté inconnue » reste une ligne inerte (pas
  filtrable : ce sont les cartes dont les infos ne sont pas encore chargées).
- **Bouton Retour Android (2026-10-20)** : l'appli vit dans l'historique du navigateur. Chaque
  écran (onglet, série, début de recherche, fiche carte, fenêtre compte, sous-onglet Partagé) est
  une entrée (`navPush()` AVANT de changer l'état) ; `render()` garde l'entrée courante à jour
  (`navReplace()` = `history.replaceState(navSnapshot())`). `popstate` → `navApply(st)` rejoue
  l'écran (ferme fiche/compte, rétablit vue, série — via `fetchSetCards()`, recherche, filtres, tri,
  raretés ; rouvre la fiche via `findCard()`). Fermer la fiche ou la fenêtre compte par la croix
  fait `history.back()` (même chemin que le bouton Retour) ; les flèches ◀ ▶ de la fiche
  **remplacent** l'entrée. Entrée **garde** `{app:1, guard:true}` posée sous l'écran de départ par
  `navInit()` : y arriver affiche « Appuie encore sur Retour pour quitter » 2 s, puis repose
  l'écran ; un 2e appui dans les 2 s quitte vraiment. ⚠️ Piège vécu : au 1er chargement le
  service worker recharge la page (`controllerchange`) → `navInit()` repose une garde par-dessus
  l'ancienne, il fallait 3 appuis ; d'où le test `history.state.app` : lors d'un rechargement on
  reprend l'entrée en place. Testé en headless (18 scénarios, `scratchpad/back.py`), pas encore
  sur le téléphone d'Ariel.
- **Photo anglaise si la française manque (2026-10-20)** : `cardImage(c)` → `{base, en}` ;
  `cardImgUrl(c, size)`. Adresse EN = `assets.tcgdex.net/en/{bloc}/{série}/{localId}` (bloc via
  `setBlockById`, rempli par `loadBlocks()` qui re-rend la vue Série si des cartes n'ont pas de
  photo FR). Vérifié sur l'API le 2026-10-20 : motif exact pour 20 886/20 886 cartes EN ;
  3 826 cartes FR sans photo, 2 186 récupérables ainsi, ~1 640 sans rien (404 → `fallbackOnError`
  remet `.noimg` et retire le badge). Badge `.langbadge` « EN » en bas à droite de la vignette et
  sur l'image de la fiche (`.modal-pic`, grille en ligne image + badge dans la même cellule ; la
  largeur est bornée par le conteneur, pas par un max-height sur l'image, sinon la cellule est
  plus large que l'image). Utilisé par la grille, la fiche, les lignes Échange et Partagé ;
  `scan.html` n'est pas concerné.
- **Commandes contextuelles par onglet** : `syncControls()` (appelée dans `render()`) n'affiche
  que les commandes qui **agissent réellement** sur l'onglet courant — jamais de commande visible
  mais sans effet. Deux familles distinctes dans la colonne de gauche : **Navigation** (recherche toujours
  présente ; le bloc sélecteur de série + progression `#serieField` n'apparaît que sur `set`,
  car il montrerait sinon la progression d'une seule série sans rapport avec la vue d'ensemble ;
  l'indice `#navHint` s'affiche hors `set`) et **Filtres de la vue** (`#filterSection` : rareté + tri). Règles : les puces
  Possédées/Manquantes n'existent que sur `set` ; `collection` ne garde que Toutes + Souhaits ;
  la rareté agit sur `set`, la recherche et `collection` ; le tri sur `set` + `collection` ;
  `stats`/`trade` masquent puces + rareté + tri (ne restent que Navigation + Valeur estimée).
  Si le `filter` courant n'est plus disponible dans la vue, `syncControls()` le ramène à `"all"`.
  ⚠️ Piège : les conteneurs masqués via l'attribut `hidden` qui ont un `display` explicite
  (`.filters`, `.ctrl-section`, `.ctrl-hint`) ont besoin d'une règle `[hidden]{display:none}`,
  sinon le `display` l'emporte et l'élément reste visible.
