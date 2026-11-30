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

