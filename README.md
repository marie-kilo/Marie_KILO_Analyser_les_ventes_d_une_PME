# 📊 Analyse des ventes d'une PME
**Auteure :** Marie KILO  
**Date :** 2026  
**Technologies :** Python · SQLite · Docker

---

## 📋 Description du projet

Ce projet a été réalisé dans le cadre d'un brief Data Engineer.  
Il permet d'analyser la dynamique des ventes d'une PME dans le temps 
et dans l'espace, afin d'améliorer la prise de décision stratégique.

Le projet met en place une architecture en deux services Docker :
- Un service **Python** pour l'exécution des scripts
- Un service **SQLite** pour le stockage des données

---

## 🏗️ Architecture du projet

Marie_KILO_Analyser_les_ventes_d_une_PME/
│
├── scripts/
│   └── main.py            → Pipeline principal Python
│
├── data/
│   ├── produits.csv       → Données des produits
│   ├── magasins.csv       → Données des magasins
│   └── ventes.csv         → Données des ventes (30 jours)
│
├── db/                    → Dossier de la base de données
├── Dockerfile             → Image du service Python
├── docker-compose.yml     → Orchestration des 2 services
├── analyses.sql           → Requêtes SQL documentées
├── note_resultats.md      → Résultats des analyses
└── README.md              → Documentation du projet

---

## 🐳 Architecture Docker

Le projet utilise **2 services Docker** orchestrés par Docker Compose :

| Service | Image | Rôle |
|---|---|---|
| `db` | alpine:latest | Stockage SQLite persistant |
| `scripts` | python:3.11-slim | Exécution du pipeline Python |

Les deux services partagent un **volume Docker** commun pour 
accéder au fichier `ventes.db`.

---

## 🗄️ Schéma de la base de données

La base de données SQLite contient 4 tables :

produits                    magasins
─────────────────           ─────────────────────
id_reference (PK)           id_magasin (PK)
nom                         ville
prix                        nombre_salaries
stock
│                           │
└──────────┐ ┌──────────────┘
▼ ▼
ventes
─────────────────────
id (PK)
date
id_reference (FK)
quantite
id_magasin (FK)
│
▼
resultats_analyses
─────────────────────
id (PK)
analyse
dimension
valeur
unite
date_calcul

---

## 🚀 Installation et lancement

### Prérequis
- [Docker Desktop](https://www.docker.com/products/docker-desktop) installé et ouvert

### Étapes

**1. Cloner le projet depuis GitHub**
```bash
git clone https://github.com/ton-username/Marie_KILO_Analyser_les_ventes_d_une_PME.git
cd Marie_KILO_Analyser_les_ventes_d_une_PME
```

**2. Lancer le projet**
```bash
docker-compose up --build
```

**3. Relancer sans reconstruire**
```bash
docker-compose up
```

> ✅ Le système anti-doublon est intégré — tu peux relancer  
> autant de fois que tu veux, les données ne seront jamais importées en double !

---

## 📊 Résultats des analyses

### CA total sur 30 jours
| Indicateur | Valeur |
|---|---|
| **Chiffre d'affaires total** | **5 268,78 EUR** |

### Ventes par produit
| Produit | Quantité | CA (EUR) |
|---|---|---|
| Produit D | 21 | 1 679,79 |
| Produit E | 35 | 1 399,65 |
| Produit A | 24 | 1 199,76 |
| Produit B | 27 | 539,73 |
| Produit C | 15 | 449,85 |

### Ventes par région
| Ville | Quantité | CA (EUR) |
|---|---|---|
| Lyon | 21 | 1 059,79 |
| Marseille | 27 | 1 009,73 |
| Bordeaux | 19 | 829,81 |
| Paris | 20 | 799,80 |
| Nantes | 17 | 739,83 |
| Strasbourg | 11 | 579,89 |
| Lille | 7 | 249,93 |

---

## 🔧 Fonctionnalités clés

✅ **Import automatique** des données CSV  
✅ **Anti-doublon** — les ventes déjà importées sont ignorées  
✅ **Analyses SQL** — CA total, par produit, par région  
✅ **Stockage des résultats** dans la base de données  
✅ **Architecture Docker** — fonctionne sur tous les ordinateurs  

---

## 📁 Description des fichiers

### `scripts/main.py`
Pipeline principal qui :
1. Crée la base de données et les tables
2. Importe les données CSV (avec anti-doublon)
3. Exécute les analyses SQL
4. Stocke les résultats

### `Dockerfile`
Construit l'image Python 3.11 avec la librairie `requests`.

### `docker-compose.yml`
Orchestre les 2 services avec un healthcheck pour garantir 
que SQLite est prêt avant Python.

### `analyses.sql`
Contient les 3 requêtes SQL documentées :
- Chiffre d'affaires total
- Ventes par produit
- Ventes par région

---

## 👩‍💻 Auteure

**Marie KILO**  
Projet réalisé dans le cadre d'un brief Data Engineer