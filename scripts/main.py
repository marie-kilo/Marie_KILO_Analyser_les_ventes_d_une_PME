"""
main.py – Pipeline principal du projet Data Engineer
Ce script fait tout :
  1. Crée la base de données SQLite et ses tables
  2. Importe les données des fichiers CSV
  3. Analyse les ventes avec des requêtes SQL
  4. Stocke les résultats des analyses
"""

# On importe les librairies dont on a besoin
import os          # pour lire les variables d'environnement et créer des dossiers
import sqlite3     # pour parler à la base de données SQLite
import csv         # pour lire les fichiers CSV
import io          # pour transformer du texte en fichier lisible
import requests    # pour télécharger des fichiers depuis Internet
from datetime import datetime  # pour horodater les résultats

# ── Configuration ─────────────────────────────────────────────
# DB_PATH = le chemin vers le fichier de base de données
# os.getenv cherche une variable d'environnement appelée "DB_PATH"
# Si elle n'existe pas (ex: quand on lance sans Docker),
# on utilise "db/ventes.db" par défaut
DB_PATH = os.getenv("DB_PATH", "db/ventes.db")

# URLs des fichiers CSV sur Internet (fournis par le client)
# Si le client met ses fichiers en ligne, on peut les télécharger ici
URLS = {
    "produits": "https://raw.githubusercontent.com/your-org/your-repo/main/data/produits.csv",
    "magasins": "https://raw.githubusercontent.com/your-org/your-repo/main/data/magasins.csv",
    "ventes":   "https://raw.githubusercontent.com/your-org/your-repo/main/data/ventes.csv",
}

# Chemins locaux de repli
# Si les URLs ne fonctionnent pas, on lit les fichiers locaux dans data/
LOCAL_PATHS = {
    "produits": "data/produits.csv",
    "magasins": "data/magasins.csv",
    "ventes":   "data/ventes.csv",
}

# ── Partie 1 : Création de la base de données et des tables ───
def init_db(conn):
    """
    Cette fonction crée toutes les tables dans la base de données.
    Le mot clé IF NOT EXISTS est très important :
    si la table existe déjà, on ne la recrée pas (pas d'erreur, pas de perte de données)
    """

    conn.executescript("""

        -- Table produits
        -- Stocke les informations sur chaque produit vendu
        CREATE TABLE IF NOT EXISTS produits (
            id_reference   TEXT PRIMARY KEY,  -- l'identifiant unique du produit (ex: REF001)
            nom            TEXT NOT NULL,      -- le nom du produit (ex: Produit A)
            prix           REAL NOT NULL,      -- le prix unitaire (ex: 49.99)
            stock          INTEGER NOT NULL    -- la quantité en stock (ex: 100)
        );

        -- Table magasins
        -- Stocke les informations sur chaque magasin
        CREATE TABLE IF NOT EXISTS magasins (
            id_magasin         INTEGER PRIMARY KEY,  -- l'identifiant unique du magasin (ex: 1)
            ville              TEXT NOT NULL,         -- la ville du magasin (ex: Paris)
            nombre_salaries    INTEGER NOT NULL       -- le nombre d'employés (ex: 10)
        );

        -- Table ventes
        -- Stocke chaque vente réalisée
        -- C'est la table centrale qui fait le lien entre produits et magasins
        CREATE TABLE IF NOT EXISTS ventes (
            id             INTEGER PRIMARY KEY AUTOINCREMENT, -- id automatique (1, 2, 3...)
            date           TEXT NOT NULL,                     -- la date de la vente (ex: 2023-05-27)
            id_reference   TEXT NOT NULL,                     -- quel produit a été vendu
            quantite       INTEGER NOT NULL,                  -- combien d'unités vendues
            id_magasin     INTEGER NOT NULL,                  -- dans quel magasin

            -- Clés étrangères : elles relient cette table aux autres
            -- id_reference doit exister dans la table produits
            FOREIGN KEY (id_reference) REFERENCES produits(id_reference),
            -- id_magasin doit exister dans la table magasins
            FOREIGN KEY (id_magasin)   REFERENCES magasins(id_magasin),

            -- Contrainte anti-doublon :
            -- On ne peut pas avoir 2 fois la même vente
            -- (même date + même produit + même magasin)
            -- C'est ça qui empêche d'importer deux fois les mêmes données !
            UNIQUE (date, id_reference, id_magasin)
        );

        -- Table resultats_analyses
        -- Stocke les résultats de nos analyses SQL
        -- Comme ça on garde une trace de chaque analyse faite
        CREATE TABLE IF NOT EXISTS resultats_analyses (
            id              INTEGER PRIMARY KEY AUTOINCREMENT, -- id automatique
            analyse         TEXT NOT NULL,   -- le nom de l'analyse (ex: ca_total)
            dimension       TEXT,            -- le détail (ex: nom du produit, ville...)
            valeur          REAL NOT NULL,   -- le résultat en chiffres (ex: 5268.78)
            unite           TEXT DEFAULT 'EUR', -- l'unité (euros par défaut)
            date_calcul     TEXT NOT NULL    -- quand l'analyse a été faite
        );

    """)

    # On valide et sauvegarde les changements dans le fichier .db
    conn.commit()
    print("[DB] Tables créées (ou déjà existantes).")

    # ── Partie 2 : Lecture des fichiers CSV ───────────────────────

def fetch_csv(key):
    """
    Cette fonction lit un fichier CSV et retourne une liste de lignes.
    Elle essaie d'abord de le télécharger depuis Internet.
    Si ça échoue, elle lit le fichier local dans data/
    
    key = "produits", "magasins" ou "ventes"
    """

    # On récupère l'URL correspondante à la clé (ex: "produits")
    url = URLS.get(key, "")

    # On vérifie que c'est une vraie URL (pas notre URL factice "your-org")
    if url and not url.startswith("https://raw.githubusercontent.com/your-org"):
        try:
            # On essaie de télécharger le fichier depuis Internet
            # timeout=10 : on attend maximum 10 secondes
            resp = requests.get(url, timeout=10)

            # raise_for_status() déclenche une erreur si le téléchargement a échoué
            # (ex: erreur 404 = fichier introuvable)
            resp.raise_for_status()

            # Le contenu du fichier téléchargé (texte brut)
            content = resp.text
            print(f"[HTTP] {key} chargé depuis Internet")

        except requests.RequestException as e:
            # Si le téléchargement échoue pour n'importe quelle raison
            # on affiche l'erreur et on passe au plan B (fichier local)
            print(f"[HTTP] Échec pour {key} ({e}), utilisation du fichier local.")
            content = None
    else:
        # L'URL est factice, on passe directement au fichier local
        content = None

    # ── Plan B : lecture du fichier local ─────────────────────
    if content is None:
        # On récupère le chemin local (ex: "data/produits.csv")
        local = LOCAL_PATHS[key]

        # On ouvre et lit le fichier
        # encoding="utf-8-sig" gère les caractères spéciaux français (é, è, à...)
        with open(local, encoding="utf-8-sig") as f:
            content = f.read()
        print(f"[LOCAL] {key} chargé depuis {local}")

    # On transforme le texte brut en liste de dictionnaires
    # Chaque ligne du CSV devient un dictionnaire
    # Ex: {"Nom": "Produit A", "Prix": "49.99", "Stock": "100"}
    reader = csv.DictReader(io.StringIO(content))
    return list(reader)


# ── Partie 3 : Import des données dans la base ────────────────

def import_produits(conn):
    """
    Importe les produits depuis le CSV vers la table produits
    """
    # On récupère toutes les lignes du CSV produits
    rows = fetch_csv("produits")
    inserted = 0

    for r in rows:
        try:
            # INSERT OR IGNORE = on insère la ligne
            # Si elle existe déjà (même PRIMARY KEY), on l'ignore silencieusement
            conn.execute(
                "INSERT OR IGNORE INTO produits VALUES (?, ?, ?, ?)",
                (
                    r["ID Référence produit"],  # ex: REF001
                    r["Nom"],                   # ex: Produit A
                    float(r["Prix"]),           # ex: 49.99 (converti en nombre décimal)
                    int(r["Stock"])             # ex: 100 (converti en nombre entier)
                )
            )
            # changes() retourne 1 si une ligne a été insérée, 0 si ignorée
            inserted += conn.execute("SELECT changes()").fetchone()[0]

        except Exception as e:
            print(f"[WARN] produit ignoré : {e}")

    # On sauvegarde les changements
    conn.commit()
    print(f"[IMPORT] produits : {inserted} nouvelle(s) ligne(s) insérée(s).")


def import_magasins(conn):
    """
    Importe les magasins depuis le CSV vers la table magasins
    """
    rows = fetch_csv("magasins")
    inserted = 0

    for r in rows:
        try:
            conn.execute(
                "INSERT OR IGNORE INTO magasins VALUES (?, ?, ?)",
                (
                    int(r["ID Magasin"]),          # ex: 1
                    r["Ville"],                     # ex: Paris
                    int(r["Nombre de salariés"])    # ex: 10
                )
            )
            inserted += conn.execute("SELECT changes()").fetchone()[0]

        except Exception as e:
            print(f"[WARN] magasin ignoré : {e}")

    conn.commit()
    print(f"[IMPORT] magasins : {inserted} nouvelle(s) ligne(s) insérée(s).")


def import_ventes(conn):
    """
    Importe les ventes depuis le CSV vers la table ventes.
    C'est ici que la magie anti-doublon opère !
    Grâce à INSERT OR IGNORE + la contrainte UNIQUE,
    on n'importe jamais deux fois la même vente.
    """
    rows = fetch_csv("ventes")
    inserted = 0  # compteur de lignes ajoutées
    skipped = 0   # compteur de doublons ignorés

    for r in rows:
        try:
            conn.execute(
                """INSERT OR IGNORE INTO ventes (date, id_reference, quantite, id_magasin)
                   VALUES (?, ?, ?, ?)""",
                (
                    r["Date"],                      # ex: 2023-05-27
                    r["ID Référence produit"],      # ex: REF001
                    int(r["Quantité"]),             # ex: 5
                    int(r["ID Magasin"])            # ex: 1
                )
            )
            # Si changes() = 1 → ligne insérée
            # Si changes() = 0 → doublon ignoré
            delta = conn.execute("SELECT changes()").fetchone()[0]
            inserted += delta
            skipped  += (1 - delta)

        except Exception as e:
            print(f"[WARN] vente ignorée : {e}")

    conn.commit()
    print(f"[IMPORT] ventes : {inserted} insérée(s), {skipped} doublon(s) ignoré(s).")


    # ── Partie 4 : Analyses SQL ───────────────────────────────────

def run_analyses(conn):
    """
    Cette fonction exécute les 3 requêtes d'analyse demandées :
    - 4a : le chiffre d'affaires total
    - 4b : les ventes par produit
    - 4c : les ventes par région
    """

    # Dictionnaire qui va stocker tous les résultats
    # On le retourne à la fin pour pouvoir les sauvegarder
    results = {}

    # ── 4a : Chiffre d'affaires total ─────────────────────────
    # Le CA = quantité vendue × prix unitaire
    # SUM additionne toutes les ventes
    # ROUND arrondit à 2 décimales (comme des euros et centimes)
    # JOIN relie la table ventes à la table produits
    # pour pouvoir accéder au prix de chaque produit
    ca_total = conn.execute("""
        SELECT ROUND(SUM(v.quantite * p.prix), 2) AS chiffre_affaires_total
        FROM ventes v
        JOIN produits p ON v.id_reference = p.id_reference
    """).fetchone()[0]
    # fetchone()[0] = on prend la première (et unique) ligne, première colonne

    results["ca_total"] = ca_total
    print(f"\n── 4a. CA total : {ca_total} EUR")


    # ── 4b : Ventes par produit ────────────────────────────────
    # On regroupe les ventes par produit (GROUP BY)
    # Pour chaque produit on calcule :
    #   - la quantité totale vendue (SUM quantite)
    #   - le chiffre d'affaires (SUM quantite × prix)
    # ORDER BY 3 DESC = on trie par la 3ème colonne (CA) du plus grand au plus petit
    ventes_produit = conn.execute("""
        SELECT
            p.nom,                                      -- nom du produit
            SUM(v.quantite)                  AS quantite_totale,
            ROUND(SUM(v.quantite * p.prix), 2) AS ca
        FROM ventes v
        JOIN produits p ON v.id_reference = p.id_reference
        GROUP BY p.id_reference, p.nom
        ORDER BY ca DESC
    """).fetchall()
    # fetchall() = on récupère toutes les lignes du résultat

    results["ventes_par_produit"] = ventes_produit
    print("\n── 4b. Ventes par produit :")
    print(f"  {'Produit':<12} {'Qté':>6} {'CA (EUR)':>10}")
    for row in ventes_produit:
        # row[0] = nom, row[1] = quantité, row[2] = CA
        print(f"  {row[0]:<12} {row[1]:>6} {row[2]:>10}")


    # ── 4c : Ventes par région ─────────────────────────────────
    # Même logique que 4b mais on regroupe par ville (magasin)
    # Ici on fait un double JOIN :
    #   ventes → magasins (pour avoir la ville)
    #   ventes → produits (pour avoir le prix)
    ventes_region = conn.execute("""
        SELECT
            m.ville,                                    -- nom de la ville
            SUM(v.quantite)                  AS quantite_totale,
            ROUND(SUM(v.quantite * p.prix), 2) AS ca
        FROM ventes v
        JOIN magasins m ON v.id_magasin    = m.id_magasin
        JOIN produits p ON v.id_reference  = p.id_reference
        GROUP BY m.id_magasin, m.ville
        ORDER BY ca DESC
    """).fetchall()

    results["ventes_par_region"] = ventes_region
    print("\n── 4c. Ventes par région :")
    print(f"  {'Ville':<14} {'Qté':>6} {'CA (EUR)':>10}")
    for row in ventes_region:
        print(f"  {row[0]:<14} {row[1]:>6} {row[2]:>10}")

    return results


# ── Partie 5 : Stockage des résultats ─────────────────────────

def store_results(conn, results):
    """
    Sauvegarde les résultats des analyses dans la table resultats_analyses.
    Comme ça on garde une trace de chaque analyse avec sa date.
    """

    # On récupère la date et l'heure actuelles
    # Ex: "2024-03-28T14:30:00"
    now = datetime.now().isoformat(timespec="seconds")

    # On prépare toutes les lignes à insérer dans un tableau
    rows_to_insert = []

    # Le CA total (une seule ligne)
    rows_to_insert.append(("ca_total", "TOTAL", results["ca_total"], "EUR"))

    # Les ventes par produit (une ligne par produit)
    for nom, qte, ca in results["ventes_par_produit"]:
        rows_to_insert.append(("ventes_par_produit", nom, ca, "EUR"))

    # Les ventes par région (une ligne par ville)
    for ville, qte, ca in results["ventes_par_region"]:
        rows_to_insert.append(("ventes_par_region", ville, ca, "EUR"))

    # executemany = insère toutes les lignes d'un coup (plus rapide)
    conn.executemany(
        """INSERT INTO resultats_analyses
           (analyse, dimension, valeur, unite, date_calcul)
           VALUES (?, ?, ?, ?, ?)""",
        [(a, d, v, u, now) for a, d, v, u in rows_to_insert]
    )

    conn.commit()
    print(f"\n[STORE] {len(rows_to_insert)} résultat(s) enregistré(s) dans la base.")


# ── Point d'entrée ─────────────────────────────────────────────
# Ce bloc s'exécute quand on lance "python main.py"
# Il appelle toutes les fonctions dans l'ordre

if __name__ == "__main__":
    print("=" * 50)
    print("  Pipeline Data Engineer – démarrage")
    print("=" * 50)

    # On crée le dossier db/ s'il n'existe pas encore
    os.makedirs(
        os.path.dirname(DB_PATH) if os.path.dirname(DB_PATH) else ".",
        exist_ok=True  # pas d'erreur si le dossier existe déjà
    )

    # On ouvre la connexion à la base de données
    # Si le fichier ventes.db n'existe pas encore, SQLite le crée automatiquement
    conn = sqlite3.connect(DB_PATH)

    try:
        # On appelle chaque fonction dans l'ordre logique
        init_db(conn)          # 1. Créer les tables
        import_produits(conn)  # 2. Importer les produits
        import_magasins(conn)  # 3. Importer les magasins
        import_ventes(conn)    # 4. Importer les ventes
        results = run_analyses(conn)   # 5. Analyser
        store_results(conn, results)   # 6. Sauvegarder les résultats

    finally:
        # On ferme toujours la connexion à la fin
        # même si une erreur s'est produite
        conn.close()

    print("\n[DONE] Pipeline terminé avec succès !")