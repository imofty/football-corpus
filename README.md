
# football corpus

un projet python qui collecte et organise des documents liés au football depuis hacker news et arxiv.

## installation

installer les dépendances nécessaires :

```bash
pip install -r requirements.txt
```

## utilisation

lancer le programme :

```bash
python main.py
```

au premier lancement, le programme récupère les données depuis les api de hacker news et arxiv, puis les sauvegarde localement dans `data/football_corpus.tsv`.

lors des lancements suivants, les données sont chargées directement depuis ce fichier, sans interroger les api.

pour récupérer de nouvelles données, sélectionner l'option `5` dans le menu principal.

## fonctionnalités

- collecte de documents depuis hacker news et arxiv
- gestion des documents et des auteurs
- sauvegarde et chargement du corpus
- statistiques sur les documents et les auteurs
- interface en ligne de commande

## version 2 — TD6 et TD7

- recherche textuelle et concordancier (options 6 et 7)
- statistiques du vocabulaire, TF et DF (option 8)
- moteur de recherche TF-IDF et similarité cosinus (option 9)

Les matrices sont construites manuellement avec NumPy et SciPy, sans scikit-learn.

Tests : `python -m unittest -v test_search`.

### Assistance utilisée

ChatGPT a aidé à produire le code de nettoyage textuel, les méthodes d'analyse du corpus, le moteur TF-IDF, les tests et l'intégration au menu pour les TD6 et TD7. Le binôme doit relire et valider ces ajouts.
