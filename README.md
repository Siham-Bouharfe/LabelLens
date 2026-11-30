# LabelLens

LabelLens est un prototype Python qui explore une idée : rendre les étiquettes de produits cosmétiques et textiles plus faciles à comprendre, en affichant les sources et les limites des informations.

## Avancement actuel

- Interface web en français, responsive.
- Serveur HTTP écrit en Python standard (pas de framework ni dépendance à installer).
- Base SQLite initialisée automatiquement dans `data/labellens.sqlite3` à partir de `data/references.json`.
- Recherche locale d’un premier échantillon d’ingrédients cosmétiques et de fibres textiles, avec une source par entrée.
- Recherche par code-barres reliée à l’API Open Beauty Facts.
- Ajout de photo et aperçu local dans l’interface.

**Ce qui n’est pas encore fait :** OCR/lecture de l’image, synchronisation complète et périodique d’un catalogue, couverture exhaustive des ingrédients et fibres, et interprétation de sécurité. Les notices de référence sont un petit échantillon de démonstration ; elles ne constituent pas une évaluation médicale ou réglementaire du produit.

## Lancer le projet

Python 3.9 ou plus récent suffit. Depuis la racine :

```bash
python app.py
```

Ouvrir ensuite http://127.0.0.1:8000. La base SQLite est créée et actualisée au premier lancement.

## Sources de données

- **Cosmétiques (produits)** : [Open Beauty Facts](https://world.openbeautyfacts.org/), consulté par code-barres via son [API produit](https://openbeautyfacts.github.io/openfoodfacts-server/api/). Les fiches sont contributives et leur complétude varie.
- **Cosmétiques (noms et contexte)** : [CosIng, Commission européenne](https://single-market-economy.ec.europa.eu/sectors/cosmetics/cosmetic-ingredient-database_en). La Commission précise que CosIng est informatif et sans valeur juridique ; la présence d’un ingrédient dans l’inventaire ne signifie pas qu’il est autorisé.
- **Textiles** : [Règlement (UE) n° 1007/2011, annexe I](https://eur-lex.europa.eu/eli/reg/2011/1007/oj), qui fixe les dénominations des fibres textiles en UE.

Le référentiel local `data/references.json` est volontairement réduit et pédagogique. Les descriptions sont des résumés simplifiés et ne remplacent pas les textes sources.

## API locale

- `POST /api/search` avec `{"category":"cosmétique","text":"Aqua, Glycerin"}` : cherche dans le référentiel SQLite.
- `GET /api/beauty/{code_barres}` : interroge Open Beauty Facts.

## Arborescence

- `app.py` : serveur local et routes JSON.
- `database.py` : initialisation et interrogation SQLite.
- `data/references.json` : petit référentiel sourcé de démarrage.
- `data/labellens.sqlite3` : base SQLite utilisée par l’application.
- `index.html`, `style.css`, `backend.css`, `script.js` : interface.
