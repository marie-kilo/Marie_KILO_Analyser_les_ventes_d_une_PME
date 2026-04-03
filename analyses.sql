-- ============================================================
-- analyses.sql
-- Requêtes d'analyse des ventes – Brief Data Engineer
-- ============================================================
-- Ce fichier contient les 3 requêtes SQL demandées.
-- Tu peux les exécuter une par une pour voir les résultats.
-- ============================================================


-- ── 4a. Chiffre d'affaires total ─────────────────────────────
-- On multiplie la quantité vendue par le prix unitaire
-- pour chaque vente, puis on additionne tout (SUM)
-- ROUND arrondit à 2 décimales (centimes)
SELECT
    ROUND(SUM(v.quantite * p.prix), 2) AS chiffre_affaires_total_EUR
FROM ventes v
-- JOIN relie la table ventes à la table produits
-- pour pouvoir accéder au prix de chaque produit
JOIN produits p ON v.id_reference = p.id_reference;


-- ── 4b. Ventes par produit ────────────────────────────────────
-- Pour chaque produit on calcule :
--   - la quantité totale vendue
--   - le chiffre d'affaires généré
-- GROUP BY regroupe toutes les ventes du même produit
-- ORDER BY trie du plus grand CA au plus petit
SELECT
    p.nom                                        AS produit,
    SUM(v.quantite)                              AS quantite_totale,
    ROUND(SUM(v.quantite * p.prix), 2)           AS ca_EUR
FROM ventes v
JOIN produits p ON v.id_reference = p.id_reference
GROUP BY p.id_reference, p.nom
ORDER BY ca_EUR DESC;


-- ── 4c. Ventes par région (ville du magasin) ──────────────────
-- Même logique que 4b mais on regroupe par ville
-- On fait un double JOIN :
--   ventes → magasins  (pour avoir la ville)
--   ventes → produits  (pour avoir le prix)
SELECT
    m.ville                                      AS region,
    SUM(v.quantite)                              AS quantite_totale,
    ROUND(SUM(v.quantite * p.prix), 2)           AS ca_EUR
FROM ventes v
JOIN magasins  m ON v.id_magasin   = m.id_magasin
JOIN produits  p ON v.id_reference = p.id_reference
GROUP BY m.id_magasin, m.ville
ORDER BY ca_EUR DESC;


-- ── Consultation des résultats stockés ───────────────────────
-- Cette requête permet de voir tous les résultats
-- qui ont été sauvegardés dans la table resultats_analyses
-- par le script Python
SELECT *
FROM resultats_analyses
ORDER BY analyse, dimension;