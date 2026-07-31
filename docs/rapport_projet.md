Projet **Observatoire SIRENE – Data Warehouse + Pipeline ETL + Historisation SCD2 + dbt**, Data Engineer.


```markdown
# Rapport projet Data Engineering  
# Observatoire SIRENE – Pipeline ETL, Data Warehouse et Historisation SCD2

**Auteur :** Jacques Dossou
**Projet :** Observatoire SIRENE  
**Domaine :** Data Engineering / Data Warehouse / Modern Data Stack  
**Technologies :** Python, PostgreSQL, DuckDB, dbt, Parquet, Git  
**Période :** Juillet 2026


---

# 1. Présentation du projet

## 1.1 Contexte

Le projet Observatoire SIRENE a pour objectif de construire une plateforme analytique permettant d'exploiter les données publiques issues du répertoire SIRENE de l’INSEE.

L’objectif est de transformer des données brutes d’établissements français en un entrepôt de données structuré permettant :

- l’analyse territoriale des établissements ;
- le suivi des créations et cessations d’activité ;
- l’historisation des changements administratifs ;
- la production d’indicateurs décisionnels.

Le projet suit une architecture Data Engineering moderne basée sur :

- un stockage source PostgreSQL ;
- un pipeline ETL Python ;
- un entrepôt dimensionnel ;
- une historisation SCD Type 2 ;
- une transformation analytique avec dbt.

---

# 2. Objectifs fonctionnels

Les objectifs principaux sont :

## Collecte des données

Importer les données SIRENE contenant :

- établissements ;
- communes ;
- activités économiques ;
- tranches d’effectifs ;
- états administratifs.


## Transformation

Nettoyer et normaliser :

- les dates ;
- les codes communes ;
- les activités APE ;
- les états administratifs.


## Modélisation Data Warehouse

Construire un modèle en étoile :

Dimensions :

- calendrier ;
- commune ;
- activité ;
- tranche effectif.

Table de faits :

- historique des établissements.

## Historisation

Mettre en place une historisation SCD2 permettant de conserver :

- l’état courant ;
- les anciennes versions ;
- les périodes de validité.

---

# 3. Architecture générale du pipeline


```

```
             Source SIRENE INSEE
                     |
                     |
                     v

          +-------------------+
          |  Zone Raw         |
          |  PostgreSQL       |
          +-------------------+

                     |
                     |
                     v

          +-------------------+
          | Pipeline ETL      |
          | Python            |
          +-------------------+

                     |
                     |
                     v

          +-------------------+
          | DuckDB            |
          | Transformation    |
          +-------------------+

                     |
                     |
                     v


          +-------------------+
          | Data Warehouse    |
          | PostgreSQL        |
          | Schéma observatoire
          +-------------------+

                     |
                     |
                     v

          +-------------------+
          | dbt               |
          | Modèles analytiques|
          +-------------------+

                     |
                     |
                     v

          Reporting / Analyse / Qualité
```

```


---

# 4. Environnement technique


| Composant | Technologie |
|---|---|
| Langage | Python |
| Base source | PostgreSQL |
| Entrepôt | PostgreSQL |
| Traitement analytique | DuckDB |
| Transformation | dbt |
| Format échange | Parquet |
| Versionning | Git |
| Gestion environnement | dotenv |


---

# 5. Organisation du dépôt


```

observatoire_sirene/

├── data/
│   └── periodes_sample.parquet
│
├── sql/
│   └── schema.sql
│
├── src/
│   ├── database.py
│   ├── historisation.py
│   ├── extraction.py
│   └── transformation.py
│
├── mon_projet_dbt/
│
│   ├── models/
│   │
│   ├── snapshots/
│   │
│   ├── seeds/
│   │
│   └── dbt_project.yml
│
├── tests/
│
├── README.md
│
└── requirements.txt

```


---

# 6. Modélisation Data Warehouse


## 6.1 Schéma dimensionnel


Le modèle repose sur une architecture en étoile.


## Dimensions


### dim_date

Stocke le calendrier.


| Champ | Description |
|-|-|
| date_id | Date complète |
| année | Année |
| trimestre | Trimestre |
| mois | Mois |


---

### dim_commune


Référentiel géographique.


| Champ | Description |
|-|-|
| code_commune | Code INSEE |
| libelle_commune | Nom commune |
| code_departement | Département |


---

### dim_activite


Référentiel économique.


| Champ | Description |
|-|-|
| code_ape | Code activité |
| nomenclature | Libellé activité |


---

### dim_tranche_effectifs


Référentiel taille entreprise.


| Champ | Description |
|-|-|
| code_tranche | Code effectif |
| libelle | Description |


---

# 7. Historisation SCD Type 2


## Principe


Le SCD2 permet de conserver toutes les versions historiques d’un établissement.


Exemple :

Avant :

```

SIRET 123456789

Etat = A

Date début = 2024-01-01

```


Modification :

```

Etat = F

Date début = 2026-01-01

```


Résultat :

|SIRET|Etat|Début|Fin|Actuel|
|-|-|-|-|-|
|123456789|A|2024-01-01|2026-01-01|False|
|123456789|F|2026-01-01|null|True|


---

# 8. Pipeline SCD2


Les étapes réalisées :


## Extraction

Lecture des données SIRENE.


## Nettoyage

Contrôles :

- SIRET obligatoire ;
- dates valides ;
- normalisation codes.


## Détection changement


Comparaison des attributs :


```

code_ape
etat
code_commune
code_tranche

```


Une modification crée une nouvelle version.


## Chargement


Insertion dans :

```

fait_etablissement_version

```


---

# 9. dbt : Transformation analytique


Le projet dbt permet :


- la documentation automatique ;
- les tests qualité ;
- les transformations SQL ;
- les snapshots.


Structure :


```

mon_projet_dbt/

models/

staging/
stg_periodes.sql

marts/

```
dim_commune.sql
```

snapshots/

snap_etat.sql

seeds/

etats_demo.csv

```


---

# 10. Tests qualité des données


Tests dbt réalisés :


## Not Null


Exemple :

```

code_commune obligatoire

```


## Unicité


Contrôle :

```

code_commune unique

```


## Tests métiers


Contrôles :

- dates cohérentes ;
- codes présents ;
- absence de doublons.


---

# 11. Gestion Git


Branches utilisées :


```

main

|

+-- jacq-2026-07-27-step1

|

+-- jacq-2026-07-27-step2-pass1

```


Chaque étape correspond à une évolution fonctionnelle.


Exemple :

```

git checkout jacq-2026-07-27-step2-pass1

```


---

# 12. Backlog réalisé


## Sprint 1 – Initialisation


|Tâche|Statut|
|-|-|
|Création dépôt Git|OK|
|Compréhension besoin|OK|
|Création structure projet|OK|
|Création environnement Python|OK|


---

## Sprint 2 – Data Pipeline


|Tâche|Statut|
|-|-|
|Création échantillon SIRENE Rhône|OK|
|Export Parquet|OK|
|Chargement PostgreSQL|OK|
|Création dimensions|OK|


---

## Sprint 3 – Entrepôt et qualité


|Tâche|Statut|
|-|-|
|Modèle dimensionnel|OK|
|Historisation SCD2|OK|
|Transformation dbt|OK|
|Tests qualité|En cours|
|Documentation|En cours|


---

# 13. Résultats obtenus


Le pipeline permet actuellement :


- chargement de plus de 2,6 millions de lignes SIRENE ;
- création automatique du schéma warehouse ;
- génération des dimensions ;
- historisation SCD2 ;
- transformation dbt ;
- tests qualité.


Performance observée :

```

Source :
2 652 621 lignes

SCD2 :
2 404 375 versions générées

Temps traitement :
~200 secondes

```


---

# 14. Perspectives d'amélioration


## Orchestration

Ajouter :

- Airflow ;
- Prefect ;
- Dagster.


## Industrialisation

Ajouter :

- CI/CD GitHub Actions ;
- tests automatiques ;
- monitoring.


## Visualisation

Connecter :

- Power BI ;
- Metabase ;
- Qlicksense ;
- Talend ;
- Superset etc .


## Cloud

Migration possible vers :

- AWS S3 ;
- Snowflake ;
- BigQuery.

la conteneurisation vers Scalingo est possible pour le projet Observatoire SIRENE

                 SIRENE INSEE
                     |
                     |
                     v

             +---------------+
             | Container     |
             | Scalingo      |
             |
             | Python ETL    |
             | DuckDB        |
             | dbt           |
             +---------------+

                     |
                     |
                     v

          +---------------------+
          | Scalingo PostgreSQL |
          |
          | raw                 |
          | observatoire        |
          +---------------------+

                     |
                     |
                     v

             Power BI / API
---

la structure va bien sur changer pour integer le procfile etc ..
un Dockerfile et les variable d'environnement 

FROM python:3.12-slim


WORKDIR /app


COPY requirements.txt .


RUN pip install --no-cache-dir -r requirements.txt


COPY . .


CMD ["python", "src/main.py"]


# Conclusion


Le projet Observatoire SIRENE met en œuvre une chaîne Data Engineering complète allant de la collecte de données publiques jusqu'à la production d’un entrepôt analytique historisé.

La solution démontre la maîtrise :

- du traitement de données volumineuses ;
- de la modélisation dimensionnelle ;
- des architectures ETL modernes ;
- de l’historisation SCD2 ;
- de dbt et des pratiques DataOps.

Ce projet constitue une base solide pour une plateforme décisionnelle industrielle.
```

Ce format correspond à environ **6–8 pages Word/PDF** après conversion Markdown → PDF, avec une présentation adaptée à un **portfolio Data Engineer / soutenance Simplon / entretien technique**.

# Backlog – Projet Observatoire SIRENE

| Sprint       | Jour | Priorité | User Story / Tâche                                                 | Livrable                  |
| ------------ | ---- | -------- | ------------------------------------------------------------------ | ------------------------- |
| **Sprint 1** | J1   | 🔴 P1    | Initialiser le dépôt Git et créer les branches                     | Dépôt Git opérationnel    |
| Sprint 1     | J1   | 🔴 P1    | Mettre en place la gestion Agile (Backlog, Sprint Board)           | Organisation du projet    |
| Sprint 1     | J1   | 🔴 P1    | Comprendre le brief et définir le MVP                              | Cahier des objectifs      |
| Sprint 1     | J1   | 🔴 P1    | Créer le squelette du projet (src, sql, config, tests, data, docs) | Architecture du projet    |
| Sprint 1     | J1   | 🔴 P1    | Configurer PostgreSQL et créer automatiquement la base             | Base créée                |
| Sprint 1     | J1   | 🟠 P2    | Télécharger les données SIRENE                                     | Données disponibles       |
| Sprint 1     | J1   | 🟠 P2    | Créer un échantillon (Rhône 69 ou France) au format Parquet        | `periodes_sample.parquet` |
| Sprint 1     | J1   | 🟠 P2    | Vérifier la qualité des données (types, doublons, valeurs nulles)  | Rapport qualité           |

| **Sprint 2** | J2 | 🔴 P1 | Charger les données brutes SIRENE | Table brute alimentée |
| Sprint 2 | J2 | 🔴 P1 | Charger les référentiels géographiques | Tables géographiques |
| Sprint 2 | J2 | 🔴 P1 | Créer le schéma Observatoire | Schéma PostgreSQL |
| Sprint 2 | J2 | 🔴 P1 | Construire la dimension Date | `dim_date` |
| Sprint 2 | J2 | 🔴 P1 | Construire la dimension Commune | `dim_commune` |
| Sprint 2 | J2 | 🔴 P1 | Construire la dimension Activité | `dim_activite` |
| Sprint 2 | J2 | 🔴 P1 | Construire la dimension Tranche d'effectifs | `dim_tranche_effectifs` |
| Sprint 2 | J3 | 🔴 P1 | Construire la table de faits SCD2 | `fait_etablissement_version` |
| Sprint 2 | J3 | 🔴 P1 | Développer le pipeline DuckDB → PostgreSQL | Pipeline fonctionnel |
| Sprint 2 | J3 | 🔴 P1 | Contrôler les clés étrangères et les index | Entrepôt validé |
| Sprint 2 | J3 | 🟠 P2 | Mesurer les performances (temps, mémoire) | Rapport de performances |

| **Sprint 3** | J4 | 🔴 P1 | Initialiser le projet dbt | Projet dbt |
| Sprint 3 | J4 | 🔴 P1 | Déclarer les sources dbt | `sources.yml` |
| Sprint 3 | J4 | 🔴 P1 | Construire les modèles de staging | `stg_periodes` |
| Sprint 3 | J4 | 🔴 P1 | Construire les dimensions (marts) | `dim_commune` |
| Sprint 3 | J4 | 🔴 P1 | Ajouter les tests dbt | Tests `unique`, `not_null`, `relationships` |
| Sprint 3 | J5 | 🔴 P1 | Mettre en œuvre les snapshots SCD2 | Historisation dbt |
| Sprint 3 | J5 | 🔴 P1 | Générer la documentation dbt | Documentation HTML |
| Sprint 3 | J5 | 🟠 P2 | Réaliser les schémas Mermaid (architecture, orchestration, flux) | Diagrammes Mermaid |
| Sprint 3 | J5 | 🟠 P2 | Préparer la CI/CD GitHub | Pipeline Git |
| Sprint 3 | J5 | 🟠 P2 | Finaliser la documentation et préparer la démonstration | Soutenance prête |
