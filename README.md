# Détecteur de langue : fɔ̀ngbè, français ou anglais ?

Un petit modèle de NLP qui lit une phrase et indique si elle est écrite en **fɔ̀ngbè (fon)**, en **français** ou en **anglais**.

C'est un projet d'apprentissage, construit étape par étape, de la collecte des données jusqu'à une démo en ligne.

> **État du projet :** phases 0 à 5 terminées ✅ · phase 6 (démo en ligne) en cours

## Résultats en bref

Évaluation sur 180 phrases jamais vues pendant l'entraînement :

| Méthode | Score global | Fon avec tons | Fon sans tons (WhatsApp) | Français | Anglais |
|---|---|---|---|---|---|
| Règles écrites à la main (phase 3) | 78,3 % | 96,7 % | 23,3 % | 86,0 % | 88,9 % |
| **Modèle Naive Bayes (phase 4)** | **99,4 %** | 100 % | **96,7 %** | 100 % | 100 % |

Sur 17 phrases pièges (mélanges de langues, mots isolés, noms propres) : **15 bonnes réponses** (88 %). Voir les [limites](#limites).

---

## Pourquoi ce projet ?

Le fɔ̀ngbè est parlé par plusieurs millions de personnes au Bénin, mais il reste très peu présent dans les outils numériques. Avant de traiter une langue (traduction, analyse de sentiment…), un système doit d'abord savoir **la reconnaître**, y compris dans la vraie vie : messages WhatsApp sans tons, phrases mêlant fon et français, mots isolés.

---

## Les données (`data/`)

| Fichier | Contenu |
|---|---|
| `phrases_propres.csv` | **Jeu utilisé pour l'entraînement** : 900 phrases (300 fon, 300 français, 300 anglais), vérifiées en phase 2 |
| `phrases.csv` | Jeu assemblé en phase 1, avant les vérifications de la phase 2 |
| `pieges.csv` | 22 phrases difficiles (mélanges fon-français, mots isolés, noms propres), réservées à l'évaluation : elles ne servent jamais à l'entraînement |
| `fon_zenodo_300.csv` | 300 phrases en fon relues et validées |
| `tatoeba_fr_300.csv` | 300 phrases en français relues et validées |
| `tatoeba_en_300.csv` | 300 phrases en anglais relues et validées |

Colonnes de `phrases.csv` et `phrases_propres.csv` : `texte`, `langue` (`fon`, `fr`, `en`), `source`.
Colonnes de `pieges.csv` : `texte`, `langue_attendue` (`fon`, `fr`, `en`, `mixte`, `inconnu`), `type`.

### Phase 1 : collecte et préparation

1. **Collecte** : phrases tirées au hasard dans deux corpus ouverts (voir [SOURCES.md](SOURCES.md)).
2. **Relecture manuelle**, phrase par phrase :

   | Langue | Phrases relues | Rejetées | Validées |
   |---|---|---|---|
   | Fon | 347 | 47 | 300 |
   | Français | 334 | 34 | 300 |
   | Anglais | 364 | 64 | 300 |

   Motifs de rejet : fautes, phrases incompréhensibles, noms propres dominants, sujets sensibles, mélanges de langues.

   *Relecture du fon par un locuteur natif ; relecture du français et de l'anglais assistée par IA, puis validée manuellement.*

3. **Correction de caractères** : 35 phrases en fon utilisaient des caractères d'apparence identique mais différents (`ε` grec au lieu de `ɛ`, `ð` au lieu de `ɖ`). Elles ont été corrigées, et tout le texte a été normalisé en Unicode NFC.
4. **Versions « WhatsApp »** : 150 des 300 phrases en fon ont été converties **sans tons ni lettres spéciales** (`ɔ → o`, `ɛ → e`, `ɖ → d`), comme on écrit souvent sur un téléphone. Elles sont repérables par la source `zenodo_4432712_simplifie`. Sans elles, le modèle risquerait d'apprendre seulement que « ɔ = fon ».

### Phase 2 : exploration et vérifications

**Contrôles de qualité, tous réussis :**

| Contrôle | Résultat |
|---|---|
| Lignes vides | 0 |
| Doublons (en ignorant les majuscules) | 0 |
| Même phrase avec deux langues différentes | 0 |
| Caractères suspects restants (`ε`, `ð`, `Ð`) | 0 |
| Phrases pièges présentes dans le jeu d'entraînement | 0 |
| Équilibre des classes | 300 / 300 / 300 |

**Biais repérés**, c'est-à-dire des raccourcis que le modèle pourrait apprendre à la place de la langue :

| Biais | fon | français | anglais | Risque |
|---|---|---|---|---|
| Longueur moyenne | 20 caractères | 39 caractères | 37 caractères | « phrase courte = fon » |
| Phrases de moins de 15 caractères | 97 | 6 | 5 | idem |
| Majuscule en début de phrase | 0 % | 100 % | 99 % | « pas de majuscule = fon » |
| Ponctuation finale (`.` `!` `?`) | 0 % | 100 % | 99 % | « pas de ponctuation = fon » |
| Présence de `ɔ`, `ɛ` ou `ɖ` | 130 / 300 | 0 | 0 | « ɔ = fon », atténué par les versions WhatsApp |

Le biais de ponctuation a été mesuré en phase 3, puis neutralisé en phase 4 (voir plus bas).

**Point ouvert, non bloquant :** pour le ton montant, 23 phrases en fon utilisent la brève (`ă`, `ĭ`, `ŭ`, `ɔ̆`) et une seule le caron (`ǔ`). La forme correcte reste à confirmer auprès de locuteurs du fon. Les deux formes étant absentes du français et de l'anglais, ce point n'affecte pas la détection de langue. Le prétraitement conserve les tons tels quels.

### Phase 3 : détecteur à base de règles (score de référence)

Avant d'utiliser l'apprentissage automatique, des règles ont été écrites à la main pour obtenir un **score de référence** : le modèle de la phase 4 devait faire mieux.

- **v1** : une phrase contenant `ɔ`, `ɛ` ou `ɖ` est en fon ; une phrase contenant *the*, *is*, *and* ou *you* est en anglais ; sinon, elle est en français.
- **v2** : on compte les mots typiques de chaque langue (listes d'une vingtaine de mots en français et en anglais, d'une quinzaine en fon) et on choisit la langue qui en a le plus. Sans aucun mot reconnu, la phrase est classée en fon.

Les règles s'appliquent après un prétraitement (minuscules, ponctuation retirée, tons conservés).

| Version (sur les 900 phrases) | Score global | Fon avec tons | Fon WhatsApp | Français | Anglais |
|---|---|---|---|---|---|
| Règles v1 | 63,1 % | 86,7 % | 0 % | 100 % | 46,0 % |
| Règles v2 | **82,2 %** | 98,7 % | 40,7 % | 87,7 % | 89,3 % |

**Le biais de la ponctuation, confirmé :** sur le texte brut, la seule règle « pas de ponctuation finale → fon » distingue le fon des deux autres langues dans **99,7 %** des cas, sans rien connaître de la langue. C'est pourquoi la ponctuation est retirée avant toute détection.

**Principales limites des règles :** le fon sans lettres spéciales n'est reconnu que dans 40,7 % des cas ; sans tons, des mots fon comme `do`, `we`, `un`, `le` ou `de` s'écrivent comme des mots anglais ou français ; couvrir la langue demanderait des centaines de mots ajoutés à la main.

### Phase 4 : modèle d'apprentissage automatique

**Méthode :**

1. **Découpage** : 80 % des phrases pour l'entraînement (720), 20 % pour le test (180), avec `random_state=42`. Le découpage est stratifié par **corpus** et non par langue, pour garantir autant de fon avec tons (30) que de fon WhatsApp (30) dans le test.
2. **Prétraitement** (fonction `normaliser`) : normalisation Unicode NFC, minuscules, ponctuation remplacée par des espaces, **tons conservés**.
3. **Vectorisation** : `CountVectorizer(analyzer="char", ngram_range=(1, 3))`. Chaque phrase est découpée en groupes de 1 à 3 caractères, espaces compris.
4. **Classifieur** : `MultinomialNB` (Naive Bayes), dans un `Pipeline` scikit-learn.

**Résultats sur le jeu de test (180 phrases jamais vues) :**

| Méthode (sur les 180 phrases de test) | Score global | Fon avec tons | Fon WhatsApp | Français | Anglais |
|---|---|---|---|---|---|
| Règles v2 | 78,3 % | 96,7 % | 23,3 % | 86,0 % | 88,9 % |
| **Naive Bayes** | **99,4 %** | 100 % | **96,7 %** | 100 % | 100 % |

Le score des règles passe de 82,2 % à 78,3 % parce qu'il est ici calculé sur les mêmes 180 phrases que le modèle, et non sur les 900. Comparer deux méthodes n'a de sens que sur les mêmes phrases.

**Matrice de confusion** (lignes : vraie langue ; colonnes : langue prédite) :

|  | prédite fon | prédite fr | prédite en |
|---|---|---|---|
| **vraie fon** | 59 | 1 | 0 |
| **vraie fr** | 0 | 57 | 0 |
| **vraie en** | 0 | 0 | 63 |

Une seule erreur : `un ma se ne` (fon WhatsApp) prédite en français.

**Autres réglages essayés** (sur le même jeu de test) : `Count (1, 2)` 98,9 % · `Count (1, 3)` 99,4 % · `Count (2, 4)` 98,9 % · `TfidfVectorizer (1, 3)` 98,3 %. Les écarts représentent 1 à 2 phrases : le réglage le plus simple, `Count (1, 3)`, a été conservé.

**Biais de ponctuation neutralisé :** une même phrase avec ou sans point final reçoit exactement les mêmes probabilités.

Le modèle est sauvegardé dans `modele.joblib` (scikit-learn 1.6.1).

### Phase 5 : analyse des erreurs

Le modèle a été testé sur les 22 phrases de `pieges.csv`, jamais vues pendant l'entraînement.

- **Phrases avec une seule bonne réponse (fon, fr ou en) :** 15 bonnes réponses sur 17 (88 %).
- **Les deux erreurs viennent du mélange de langues :**
  - « Le meeting est cancel » (français) → prédit anglais (84 %) ;
  - « Bonjour patron, a fɔn ganji à ? » (fon) → prédit français (100 %).

| Famille de pièges | Phrases | Bonnes réponses |
|---|---|---|
| Mélange de langues | 11 | 9 |
| Nom propre | 4 | 4 |
| Phrase trop courte | 1 | 1 |
| Fon sans tons | 1 | 1 |

**Expérience :** en raccourcissant la phrase « Bonjour patron, a fɔn ganji à ? », la réponse redevient « fon » dès qu'on retire « Bonjour » ou « patron ». C'est la partie la plus longue de la phrase qui l'emporte.

---

## Limites

1. **Mélange de langues.** Le modèle attribue une seule langue à toute la phrase. Il additionne les indices de chaque langue, et la partie la plus longue l'emporte, même si le cœur du message est en fon. « Bonjour patron, a fɔn ganji à ? » est ainsi classée en français à 100 %. Corriger ce problème demanderait de détecter la langue mot par mot, ce qui dépasse ce projet.
2. **Textes très courts.** Avec un ou deux mots, il y a trop peu d'indices. « Ok » est classé fon à 67 %. Le modèle répond quand même, car il ne peut pas dire « je ne sais pas ».
3. **Noms propres.** Les données ne contiennent aucun nom de lieu. Seuls, « Bohicon » et « Abomey » sont classés en anglais à 100 %, « Ouidah » en français à 99 %. Le modèle juge seulement la forme des lettres.
4. **Trop de certitude.** Le modèle affiche souvent 100 % de confiance, même quand il se trompe ou quand aucune réponse n'est possible. Une probabilité élevée ne veut pas dire que la réponse est sûre.
5. **Trois langues seulement.** Un texte en goun, en yoruba ou dans une autre langue sera forcément classé fon, français ou anglais.
6. **Données faciles et peu nombreuses.** Le jeu de test compte 180 phrases, dont 30 en fon WhatsApp : une erreur fait perdre 3,3 points sur ce groupe. Les pièges ne contiennent qu'une phrase de fon sans tons. Les 99,4 % ne garantissent pas les mêmes résultats sur de vrais messages.
7. **Correction non testée.** L'ajout de phrases mêlant les langues à l'entraînement, puis la comparaison avant / après, reste à réaliser.

---

## Structure du dépôt

```
detecteur-langue-fon/
├── data/                   # données (voir ci-dessus)
├── 00_bases_python.ipynb   # phase 0 : bases de Python
├── 01_collecte.ipynb       # phase 1 : collecte, relecture, assemblage
├── 02_exploration.ipynb    # phase 2 : exploration, contrôles, repérage des biais
├── 03_regles.ipynb         # phase 3 : détecteur à base de règles (score de référence)
├── 04_modele.ipynb         # phase 4 : modèle Naive Bayes, évaluation, sauvegarde
├── 05_erreurs.ipynb        # phase 5 : test sur les phrases pièges, analyse des erreurs
├── requirements.txt        # bibliothèques Python et leurs versions
├── SOURCES.md              # sources et licences des données
├── LICENSE                 # licence du code (MIT)
└── README.md
```

---

## Feuille de route

| Phase | Contenu | État |
|---|---|---|
| 0 | Bases de Python | ✅ |
| 1 | Collecte et validation des données | ✅ |
| 2 | Exploration, contrôles de qualité et repérage des biais (pandas) | ✅ |
| 3 | Un premier détecteur avec des règles écrites à la main (score de référence) | ✅ |
| 4 | Un modèle d'apprentissage automatique (scikit-learn) | ✅ |
| 5 | Analyse des erreurs, y compris sur les phrases pièges | ✅ |
| 6 | Démo en ligne (Gradio, Hugging Face Spaces) | ⏳ |
| 7 | Bilan, limites et présentation du projet | ⏳ |

---

## Reproduire les résultats

- `01_collecte.ipynb` documente toute la collecte. Les séances 1 et 2 comprennent une **relecture manuelle** : leur résultat est publié dans `data/` (fichiers `*_300.csv`).
- La séance 3 (assemblage) est reproductible à partir de ces fichiers.
- `02_exploration.ipynb` est entièrement reproductible : il lit `data/phrases.csv` et `data/pieges.csv`, puis produit `data/phrases_propres.csv`.
- `03_regles.ipynb` est entièrement reproductible : il lit `data/phrases_propres.csv` et calcule les scores des règles v1 et v2.
- `04_modele.ipynb` est entièrement reproductible grâce à `random_state=42` : il lit `data/phrases_propres.csv`, entraîne le modèle et produit `modele.joblib`.
- `05_erreurs.ipynb` charge `modele.joblib` et teste les phrases de `data/pieges.csv`.
- Les fichiers bruts de Tatoeba (`*.tsv.bz2`) ne sont pas publiés à cause de leur taille. Ils se téléchargent sur https://tatoeba.org/fr/downloads

> **Note :** les notebooks ont été exécutés dans Google Colab, avec les fichiers dans Google Drive. Pour les relancer ailleurs, adapter la variable `DOSSIER` au chemin du dossier `data/`.

Outils : Python, pandas, scikit-learn 1.6.1, joblib, matplotlib, Google Colab. Les versions sont indiquées dans `requirements.txt`.

---

## Licences

- **Code** (notebooks) : MIT, voir [LICENSE](LICENSE).
- **Données** (dossier `data/`) : [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
  Les phrases proviennent de corpus sous licences CC BY (voir [SOURCES.md](SOURCES.md)). La sélection, la relecture et les corrections sont l'œuvre de Francis Dick ACCROMBESSY. Toute réutilisation doit citer ce dépôt **et** les sources d'origine.

---

## Auteur

**Francis Dick ACCROMBESSY**, développeur Full Stack et technicien support IT, Bohicon (Bénin)
GitHub : [@francisdick](https://github.com/francisdick)
