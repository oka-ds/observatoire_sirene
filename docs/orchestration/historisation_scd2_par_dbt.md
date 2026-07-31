                SIRENE RAW
                    |
                    |
             public.sirene_etablissement
                    |
                    v
              dbt staging
          stg_periodes.sql
                    |
                    |
          +---------+---------+
          |                   |
          v                   v
    models/marts         snapshots
    dim_commune          snap_etat.sql
                              |
                              |
                         Historisation SCD2
                              |
                              v
              observatoire.snap_etat


Cette manipulation valide que :

le seed représente l'état source ;
dbt snapshot détecte les changements ;
dbt applique automatiquement une historisation SCD Type 2 sans que tu aies à gérer valid_to, is_current ou des LAG() en SQL. C'est précisément le comportement attendu d'un snapshot SCD2.