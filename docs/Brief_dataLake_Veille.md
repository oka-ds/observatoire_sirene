

## Partie 1 : prise de recul sur les outils du projet

Voici un tableau recapitulatif des outils utilisés dans notre projet Observatoire Sirene

| Technologie    | Rôle, avantages et limites                                                                                                                                                                                                                           |
| -------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Pandas**     | Bibliothèque de manipulation de données, pratique pour le nettoyage, l'exploration et les transformations sur des volumes petits à moyens. Sa principale limite est la consommation mémoire, ce qui la rend moins adaptée aux très gros volumes.     |
| **DuckDB**     | Moteur SQL analytique léger et très performant, particulièrement adapté au traitement de fichiers Parquet et aux transformations SIRENE. Il est moins adapté aux applications transactionnelles ou aux traitements distribués à très grande échelle. |
| **PostgreSQL** | SGBD relationnel robuste utilisé comme stockage central de l'Observatoire SIRENE, avec contraintes, index et intégrité référentielle. Il devient moins pertinent pour des volumes analytiques massifs nécessitant une architecture distribuée.       |
| **dbt**        | Outil d'industrialisation des transformations SQL permettant de structurer les modèles, tests, snapshots, dépendances et documentation. Il ne remplace ni le stockage, ni l'ingestion, ni l'orchestration générale du pipeline.                      |
| **SQL**        | Langage utilisé pour interroger et transformer les données, notamment pour implémenter le SCD2 avec `LAG()` et `LEAD()`. Il est moins adapté aux traitements algorithmiques complexes ou au machine learning.                                        |
| **Parquet**    | Format de stockage colonne compact et performant, particulièrement adapté aux gros volumes analytiques et aux échanges entre Pandas et DuckDB. Il n'est toutefois pas adapté aux mises à jour transactionnelles fréquentes.                          |
| **Git**        | Système de gestion de versions permettant de suivre les évolutions du code, créer des branches et revenir à une version précédente. Il n'est pas destiné au stockage de gros volumes de données.                                                     |
| **GitHub**     | Plateforme d'hébergement Git facilitant la collaboration, les Pull Requests et la sauvegarde du projet. Elle n'est pas adaptée au stockage de datasets volumineux ou aux traitements data lourds.                                                    |
| **SQLAlchemy** | Bibliothèque facilitant les connexions et interactions entre Python et les bases de données. Elle offre une bonne abstraction multi-SGBD mais peut être superflue pour des traitements PostgreSQL simples.                                           |
| **psycopg2**   | Driver Python permettant une communication directe et performante avec PostgreSQL. Il est spécifique à PostgreSQL et nécessite davantage de gestion manuelle qu'une abstraction comme SQLAlchemy.                                                    |
| **Docker**     | Technologie permettant d'empaqueter l'application et ses dépendances dans un environnement reproductible. Elle facilite le déploiement mais ajoute une certaine complexité pour un petit projet.                                                     |
| **Scalingo**   | Plateforme cloud permettant de déployer l'application et ses conteneurs sans gérer directement l'infrastructure serveur. Elle est pratique pour un projet web ou pipeline modéré mais moins adaptée au calcul data massif.                           |


## Partie 2 : veille sur les briques du data lake

| Technologie / concept                 | Résumé                                                                                                                                                                                                                                                                                                                                   |
| ------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Stockage objet – modèle S3**        | Stockage de fichiers sous forme d’objets dans des « buckets », adapté aux très gros volumes de données. Il est particulièrement utilisé pour les Data Lakes, les sauvegardes et les fichiers Parquet.                                                                                                                                    |
| **Formats colonnes – Parquet vs CSV** | **Parquet** stocke les données par colonnes, ce qui réduit l’espace et accélère les requêtes analytiques ; **CSV** est simple, universel et lisible mais plus volumineux et moins performant. Pour un Data Lake analytique, Parquet est généralement préférable au CSV.                                                                  |
| **DuckDB vs Spark**                   | **DuckDB** est un moteur analytique léger capable de traiter rapidement des fichiers locaux comme Parquet, sans infrastructure serveur. **Spark** est un moteur distribué conçu pour répartir les traitements sur plusieurs machines et devient pertinent lorsque les volumes dépassent les capacités d’une seule machine.               |
| **MongoDB vs base relationnelle**     | **MongoDB** est une base orientée documents qui stocke principalement des données au format BSON/JSON, avec une structure flexible. Une base relationnelle comme **PostgreSQL** privilégie les tables, relations et contraintes d’intégrité, ce qui convient mieux aux données structurées et aux modèles décisionnels comme ton SIRENE. |
| **Conteneurisation – Docker**         | **Docker** permet d’empaqueter une application avec son code, ses dépendances et sa configuration dans un conteneur reproductible. Cela facilite le déploiement et évite les différences entre environnements de développement et de production.                                                                                         |


## Partie 3 : une question ouverte à partir du brief d'industrialisation

Mon experience sur Sirene 

Source              : 2 652 621 lignes
SCD2 temporaire     : 2 404 375 lignes
Warehouse           : 2 404 375 lignes
Temps               : ~199 secondes


- CSV au Parquet réduit les volumes d'imput output et accélérerait les lectures analytiques de filter push et la lecture uniquement des colonnes nécessaires 
- DuckDB exploite directement ces optimisations. SCD2 peut être réalisé directement en SQL sur Parquet, sans charger tout le dataset ( selon ma comprehension )
- Docker indiqué pour l'industrialisation pour eviter des soucis de versions et de dépendances. 
Docker permettrait de figer l'environnement et de reproduire exactement le pipeline sur une autre machine.( blog )
- dbt Très performant pour l'industrialisation dans le staging, marts ( petit dataware orienté métier), sources, tests et snapshots. dbt permet de mieux séparer transformation, tests, documentation et dépendances, tout en versionnant les modèles avec Git.

est de taille moyenne donc ne nécessite pas encore une techno de typ Spark.
DuckDB + Parquet est un meilleur compromis à ce niveau : DuckDB est conçu pour l'analytique local et peut paralléliser la lecture de plusieurs fichiers/row, groups,  Parquet ( selon mes recherches ).

le traitement fonctionne sur une machine, mais comment le reproduire et exécutable ailleurs avec Docker: Git/CI et un orchestrateur ( selon mes recherches ).

## Partie 4 : estimation du coût d'hébergement.

Fixons une configuration identique

1 VM Linux – 4 vCPU – 16 Go RAM – 100 Go SSD – région européenne – fonctionnement 24 h/24 pendant un mois – hors sauvegarde et trafic sortant.
Ensuite seulement, on compare les tarifs

AWS, par exemple, va proposer plusieurs modes de facturation EC2 (On-Demand, Savings Plans - Plan de sauvegarde, Spot etc ), tandis que Scaleway propose également des mécanismes de tarification horaire et des Savings Plans qui different legerement.   

Quatre hébergeurs ont été comparés : **OVHclou**  et **Scaleway** pour les solutions françaises, ainsi qu'**AWS** et **Google Cloud** pour les hyperscalers internationaux. 
Le choix n'est pas fondé uniquement sur le prix de la machine virtuelle à l'achat : 
Le nombre de vCPU, la RAM, le stockage, la région, le trafic sortant, les sauvegardes, les services managés et les éventuels engagements tarifaires influencent directement le coût final. 
Pour le projet SIRENE, Scaleway ou OVHcloud constituent des choix pertinents pour une infra sobre simple et maîtrisée, tandis qu'AWS ou Google Cloud deviennent particulièrement intéressants si l'architecture évolue vers un Data Lake ( spark ), du traitement distribué et des services analytiques managés.

Pour notre projet Observatoire sirene voici un tableau qui resume l'utilisation de ces 4 scaleurs selon les technologies disponibles et utilisables dans le contexte ou dans en cas de besoin en volumétrie et calcul qui explose.

| Critère                           |  OVHcloud |  Scaleway |      AWS | Google Cloud |
| --------------------------------- | --------: | --------: | -------: | -----------: |
| Coût pour un petit projet         |      ⭐⭐⭐⭐ |     ⭐⭐⭐⭐⭐ |      ⭐⭐⭐ |          ⭐⭐⭐ |
| Simplicité tarifaire              |      ⭐⭐⭐⭐ |     ⭐⭐⭐⭐⭐ |       ⭐⭐ |          ⭐⭐⭐ |
| Stockage objet / Data Lake        |      ⭐⭐⭐⭐ |      ⭐⭐⭐⭐ |    ⭐⭐⭐⭐⭐ |        ⭐⭐⭐⭐⭐ |
| PostgreSQL                        |     ⭐⭐⭐⭐⭐ |      ⭐⭐⭐⭐ |    ⭐⭐⭐⭐⭐ |        ⭐⭐⭐⭐⭐ |
| Docker / conteneurs               |     ⭐⭐⭐⭐⭐ |     ⭐⭐⭐⭐⭐ |    ⭐⭐⭐⭐⭐ |        ⭐⭐⭐⭐⭐ |
| Big Data / Spark                  |       ⭐⭐⭐ |      ⭐⭐⭐⭐ |    ⭐⭐⭐⭐⭐ |        ⭐⭐⭐⭐⭐ |
| Évolutivité                       |      ⭐⭐⭐⭐ |      ⭐⭐⭐⭐ |    ⭐⭐⭐⭐⭐ |        ⭐⭐⭐⭐⭐ |
| Pertinence pour SIRENE            | **⭐⭐⭐⭐⭐** | **⭐⭐⭐⭐⭐** | **⭐⭐⭐⭐** |     **⭐⭐⭐⭐** |

## Comparaison profil hébergeur :

| Hébergeur             | Profil           | Configuration indicative                                                                                    |                   Prix mensuel estimé HT | SLA / disponibilité                                                                                                                          |
| --------------------- | ---------------- | ----------------------------------------------------------------------------------------------------------- | ---------------------------------------: | -------------------------------------------------------------------------------------------------------------------------------------------- |
| **OVHcloud 🇫🇷**     | 🟢 Développement | VPS, **2 vCPU / 4 Go RAM / 40–80 Go SSD**                                                                   |                      **≈ 6–10 € / mois** | **99,9 %** pour un VPS ([OVHcloud][1])                                                                                                       |
| **OVHcloud 🇫🇷**     | 🔴 Production    | **2 à 3 instances** Public Cloud, 4 vCPU / 8–16 Go chacune, réparties sur plusieurs AZ + stockage redondant | **≈ 50–100 € / mois** selon architecture | Jusqu'à **99,99 %** selon le service et l'architecture ; le SLA Public Cloud est contractuel ([OVHcloud][2])                                 |
| **Scaleway 🇫🇷**     | 🟢 Développement | Instance DEV, **2–4 vCPU / 4–8 Go RAM**                                                                     |                     **≈ 15–30 € / mois** | Pas de HA recherchée ; SLA à vérifier selon l'offre choisie                                                                                  |
| **Scaleway 🇫🇷**     | 🔴 Production    | Plusieurs instances + stockage **Multi-AZ**                                                                 |                    **≈ 60–120 € / mois** | Jusqu'à **99,99 %** sur certaines offres/infrastructures ; Object Storage Standard Multi-AZ : **99,9 %** ([Scaleway][3])                     |
| **AWS 🇺🇸**          | 🟢 Développement | EC2 **t3.medium : 2 vCPU / 4 Go RAM**                                                                       |                     **≈ 25–35 € / mois** | **99,5 %** pour une instance EC2 individuelle ([Amazon Web Services, Inc.][4])                                                               |
| **AWS 🇺🇸**          | 🔴 Production    | **2 × EC2** réparties sur 2 Availability Zones + Load Balancer + stockage adapté                            |                   **≈ 100–160 € / mois** | **99,99 %** au niveau régional avec des instances réparties sur au moins 2 AZ ([Amazon Web Services, Inc.][4])                               |
| **Google Cloud 🇺🇸** | 🟢 Développement | Compute Engine **2 vCPU / 8 Go RAM**, une seule VM                                                          |                     **≈ 35–50 € / mois** | Environ **99,9 %** selon configuration/service ; une VM isolée n'est pas équivalente à une architecture HA ([Google Cloud Documentation][5]) |
| **Google Cloud 🇺🇸** | 🔴 Production    | **2 × VM** réparties sur plusieurs zones + Load Balancer + stockage redondant                               |                    **≈ 80–130 € / mois** | **99,9 % ou davantage** selon le service et la configuration multi-zone ([Google Cloud Documentation][5])                                    |

**Lien pour obtenir les SLA**

**[1]: https://us.ovhcloud.com/legal/sla/vps/?utm_source=chatgpt.com "VPS Service Level Agreement"**
![alt text](image.png)
[2]: https://us.ovhcloud.com/legal/sla/public-cloud/?utm_source=chatgpt.com "Public Cloud Service Level Agreement"
[3]: https://www.scaleway.com/en/bare-metal/?utm_source=chatgpt.com "High-availability Bare Metal servers"
[4]: https://aws.amazon.com/compute/sla/?utm_source=chatgpt.com "Amazon Compute Service Level Agreement"
[5]: https://docs.cloud.google.com/compute/docs/ip-addresses?utm_source=chatgpt.com "IP addresses | Compute Engine"


## Pour le projet sirene voici les besoins 


|                    | Développement                       | Production                                                |
| ------------------ | ----------------------------------- | --------------------------------------------------------- |
| **Objectif**       | Tester le code, dbt, DuckDB, Docker | Faire fonctionner l'Observatoire SIRENE de manière fiable |
| **Infrastructure** | 1 VM                                | ≥ 2 VM / plusieurs zones                                  |
| **RAM**            | 4–8 Go                              | 8–16 Go par VM                                            |
| **PostgreSQL**     | local ou VM                         | PostgreSQL managé ou répliqué                             |
| **Sauvegarde**     | Optionnelle                         | Obligatoire                                               |
| **Redondance**     | ❌                                   | ✅                                                         |
| **SLA cible**      | Non prioritaire                     | **≥ 99,9 %**                                              |
| **Coût**           | faible                              | plus élevé                                                |

## Voici L' Estimation mensuelle Dev / Production SIRENE

Pour une estimation simple et cohérente qui n'est pas une facture exacte. On prends comme hypothèse : 
Linux, fonctionnement 24 h/24, région européenne, hors TVA, hors trafic sortant important et hors services managés supplémentaires. 
Facturation séparée VM, stockage, IP, sauvegardes et réseau.

| Hébergeur             |   Développement |       Production | Écart Dev → Prod |
| --------------------- | --------------: | ---------------: | ---------------: |
| **OVHcloud 🇫🇷**     | ~ **10 €/mois** |  ~ **60 €/mois** |   **+50 €/mois** |
| **Scaleway 🇫🇷**     | ~ **15 €/mois** |  ~ **80 €/mois** |   **+65 €/mois** |
| **AWS 🇺🇸**          | ~ **30 €/mois** | ~ **120 €/mois** |   **+90 €/mois** |
| **Google Cloud 🇺🇸** | ~ **40 €/mois** | ~ **120 €/mois** |   **+80 €/mois** |

Pour notre Projet Observatoire SIRENE on peut choisir Scaleway comme scénario de référence

| Environnement      | Hypothèse                                    |           Budget |
| ------------------ | -------------------------------------------- | ---------------: |
| **Dev**            | 3 vCPU / 4 Go RAM, 1 VM                      |  **≈ 15 €/mois** |
| **Prod**           | 2 VM de 4 vCPU / 8 Go + stockage/sauvegardes |  **≈ 80 €/mois** |
| **Écart**          | Surcoût de la haute disponibilité            | **≈ +65 €/mois** |
| **Surcoût annuel** | 65 × 12                                      |   **≈ 780 €/an** |


Pour l'Observatoire SIRENE, le coût d'un environnement de développement peut être maintenu autour de 15 à 40 € par mois selon l'hébergeur. 

Une production réellement industrialisée, intégrant redondance, sauvegardes, stockage et supervision, peut être estimée autour de 60 à 120 € par mois. 
Le passage du développement à la production représente donc un surcoût de l'ordre de 50 à 90 € par mois, principalement lié à la haute disponibilité et aux services complémentaires plutôt qu'au seul dimensionnement CPU/RAM.

À noter : len traitement France entière ayant déjà fonctionné sur une seule machine, ne justifierait pas une grosse infrastructure par la puissance de calcul. 
Dans notre cas, le principal argument du coût de production est la disponibilité, la sauvegarde et la reproductibilité, pas besoin de Spark ou d'un cluster important.

## Source 

1. Sources officielles des technologies
Parquet, DuckDB, PostgreSQL, dbt, Spark, Docker, MongoDB.

2. Sources officielles des hébergeurs
OVHcloud, Scaleway, AWS, Google Cloud pour les prix, SLA et caractéristiques techniques.

| Source                                        | Sujet utilisé dans le rapport                                                                                                                                                                      |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Apache Parquet – Documentation officielle** | Format colonne, compression, stockage analytique et comparaison avec CSV. [Apache Parquet – Documentation](https://parquet.apache.org/docs/?utm_source=chatgpt.com)                                |
| **DuckDB – File Formats / Parquet**           | Lecture directe de Parquet, *filter pushdown*, *projection pushdown*, partitionnement et performances. ([DuckDB][1])                                                                               |
| **DuckDB – Memory Management**                | Streaming, traitement *out-of-memory* et *spill-to-disk*, particulièrement pertinent pour ton traitement SIRENE France entière. ([DuckDB][2])                                                      |
| **Apache Spark – Documentation officielle**   | Présentation du moteur distribué et comparaison avec DuckDB pour les traitements nécessitant plusieurs machines. [Apache Spark](https://spark.apache.org/docs/latest/?utm_source=chatgpt.com)      |
| **PostgreSQL – Documentation officielle**     | Base relationnelle, SQL, fonctions de fenêtre et fonctions `LAG()` / `LEAD()` utilisées dans ton SCD2. [PostgreSQL Documentation](https://www.postgresql.org/docs/current/?utm_source=chatgpt.com) |
| **dbt – Documentation officielle**            | Modèles, sources, tests, snapshots, documentation et industrialisation des transformations SQL. [dbt Documentation](https://docs.getdbt.com/?utm_source=chatgpt.com)                               |
| **MongoDB – Documentation officielle**        | Base orientée documents et comparaison avec un SGBD relationnel comme PostgreSQL. [MongoDB Documentation](https://www.mongodb.com/docs/?utm_source=chatgpt.com)                                    |
| **Docker – Documentation officielle**         | Conteneurisation, reproductibilité des environnements et déploiement. [Docker Documentation](https://docs.docker.com/?utm_source=chatgpt.com)                                                      |
| **Amazon S3 – Documentation AWS**             | Stockage objet, buckets, Data Lake et stockage de fichiers analytiques. [Amazon S3 Documentation](https://docs.aws.amazon.com/s3/?utm_source=chatgpt.com)                                          |

[1]: https://duckdb.org/docs/current/guides/performance/file_formats?utm_source=chatgpt.com "File Formats – DuckDB"
[2]: https://duckdb.org/2024/07/09/memory-management?utm_source=chatgpt.com "Memory Management in DuckDB – DuckDB"


3. Sources institutionnelles
INSEE / SIRENE pour les données et la documentation du répertoire SIRENE.

4. Sources Engineering des entreprises
À utiliser pour les retours d'expérience et architectures à grande échelle : Uber Engineering, Netflix TechBlog, Airbnb Engineering, Databricks Engineering, Spotify Engineering, etc. Elles sont particulièrement intéressantes pour illustrer quand une architecture locale DuckDB/PostgreSQL atteint ses limites et pourquoi une architecture distribuée devient pertinente.

| Hébergeur        | Source                                                                                                              | Utilisation                                                          |
| ---------------- | ------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| **OVHcloud**     | [OVHcloud Public Cloud – Tarifs](https://www.ovhcloud.com/en/public-cloud/prices/?utm_source=chatgpt.com)           | Estimation du coût des infrastructures Cloud                         |
| **OVHcloud**     | [OVHcloud – SLA Public Cloud](https://us.ovhcloud.com/legal/sla/public-cloud/?utm_source=chatgpt.com)               | SLA et disponibilité des services                                    |
| **Scaleway**     | [Scaleway – Tarifs Virtual Instances](https://www.scaleway.com/fr/tarifs/virtual-instances/?utm_source=chatgpt.com) | Prix des instances DEV et General Purpose                            |
| **Scaleway**     | [Scaleway – SLA Instances](https://www.scaleway.com/fr/virtual-instances/sla/?utm_source=chatgpt.com)               | SLA et disponibilité des différentes familles d'instances            |
| **AWS**          | [AWS EC2 – Tarification](https://aws.amazon.com/ec2/pricing/?utm_source=chatgpt.com)                                | Prix des machines virtuelles et modèles de facturation               |
| **AWS**          | [AWS Compute SLA](https://aws.amazon.com/compute/sla/?utm_source=chatgpt.com)                                       | SLA EC2 et différence entre instance unique et architecture multi-AZ |
| **Google Cloud** | [Google Cloud – Tarification](https://cloud.google.com/pricing?utm_source=chatgpt.com)                              | Estimation des coûts Cloud                                           |
| **Google Cloud** | [Google Compute Engine](https://cloud.google.com/compute?utm_source=chatgpt.com)                                    | Caractéristiques des machines virtuelles                             |
| **Google Cloud** | [Google Cloud – SLA Compute Engine](https://cloud.google.com/compute/sla?utm_source=chatgpt.com)                    | Disponibilité et SLA des infrastructures                             |


## Conclusion
L'expérience réalisée sur le périmètre SIRENE montre que il ne suffit pas de passer à une architecture distribuée immédiatement, mais d'abord optimiser le stockage ( Parquet ), les transformations pour une reproductibilité envisagée. L'utilisation de Parquet et DuckDB permet de réduire les coûts d''I/O' et de mémoire. Le S3( allocataire du bucket AWS )Docker, dbt, etc permettraient d'industrialiser le pipeline et de l'exécuter de manière dans le temps et l'espace sur plusieurs environnements. Spark ne deviendrait pertinent qu'en cas d'augmentation significative des volumes ou de besoin réel de calcul conséquent.

NB : Dans La documentation DuckDB explique que DuckDB peut exploiter plusieurs **row groups Parquet en parallèle**, effectuer du **filter pushdown** et traiter certaines requêtes en **streaming** sans matérialiser l'ensemble des données en mémoire.

Elle indique également que des fichiers Parquet correctement dimensionnés et partitionnés peuvent améliorer significativement les performances, ce qui rejoint directement notre problématique SIRENE sur la France entière.

Source : Pour la comparaison des hébergeurs

Pour Scaleway, la grille tarifaire actuelle permet notamment de comparer les instances : 

- DEV1-M (3 vCPU / 4 Go) est indiquée autour de 14,74 €/mois, 
- DEV1-L (4 vCPU / 8 Go) autour de 31,27 €/mois 
- BASIC3-X4C-8G (4 vCPU / 8 Go) autour de 57,67 €/mois, hors stockage et IPv4 publique.

## Release DuckDB 2.0

DuckDB 2.0, actuellement annoncé en preview, ouvre une évolution importante du moteur vers un fonctionnement client/serveur grâce à Quack et CONNECT. L'amélioration des I/O asynchrones, du pushdown vers les bases distantes et du traitement des données semi-structurées pourrait être particulièrement intéressante pour une future industrialisation de l'Observatoire SIRENE, notamment dans une architecture combinant Parquet, stockage objet et PostgreSQL.

DuckDB 2.0 renforce considérablement le moteur en le faisant évoluer d'un outil analytique embarqué vers une plateforme pouvant fonctionner en client/serveur, tout en améliorant les performances, les données semi-structurées et les I/O, ce qui ouvre des perspectives intéressantes pour l'industrialisation de l'Observatoire SIRENE.

Pour l'Observatoire SIRENE, les nouveautés les plus intéressantes sont DuckDB Server, le remote pushdown vers PostgreSQL/MySQL et l'amélioration des I/O : cela pourrait faciliter une architecture multi-utilisateurs et réduire les transferts de données entre DuckDB et PostgreSQL.

voici l'orchestration avant 

SIRENE
   ↓
Python
   ↓
DuckDB local
   ↓
PostgreSQL


et après si on implemente avec DuckDB 2.0, on peut envisager 

             Data Lake S3
                  │
               Parquet
                  │
                  ▼
          ┌───────────────┐
          │ DuckDB Server │
          └───────┬───────┘
                  │
          ┌───────┴────────┐
          ▼                ▼
     dbt / Python      PostgreSQL



     | Nouveauté                     | Résumé                                                               | Intérêt SIRENE |
| ----------------------------- | -------------------------------------------------------------------- | -------------- |
| **DuckDB serveur**            | DuckDB peut fonctionner en réseau avec `CONNECT`.                    | ⭐⭐⭐⭐⭐          |
| **PostgreSQL / MySQL**        | Meilleur échange avec les bases distantes grâce au *pushdown*.       | ⭐⭐⭐⭐⭐          |
| **VARIANT**                   | Gestion native des données semi-structurées.                         | ⭐⭐⭐            |
| **Triggers**                  | Ajout des déclencheurs SQL.                                          | ⭐⭐             |
| **I/O asynchrone**            | Lectures plus efficaces, notamment sur de nombreux fichiers Parquet. | ⭐⭐⭐⭐⭐          |
| **Performances**              | Améliorations du moteur et de l'optimiseur.                          | ⭐⭐⭐⭐           |
| **Nouveau stockage**          | Nouveau format de stockage DuckDB.                                   | ⭐⭐⭐            |
| **Nouveau parser SQL**        | Parser plus moderne et extensible.                                   | ⭐⭐             |
| **Temps / calendriers**       | Meilleure gestion des dates, fuseaux et calendriers.                 | ⭐⭐             |
| **Extensions auto-hébergées** | Possibilité d'héberger ses propres extensions.                       | ⭐⭐⭐            |


Donc à retenir sur SIRENE : 3 trois évolutions le mode serveur, le pushdown vers PostgreSQL et les I/O asynchrones, pour améliorer l’industrialisation, les performances et le traitement de nombreux fichiers Parquet.


## Pandas vs Polars

Pandas → exploration, petits volumes, notebooks et écosystème Python.
Polars → ETL lourd sur une machine, gros fichiers et traitements parallélisés.
DuckDB → analyse SQL directe de Parquet et traitements analytiques.
PostgreSQL → stockage relationnel, contraintes et SCD2.

Sur Sirene , à la vue des problemes rencontrés avec la France entière, la mémoire et les temps d'exécution, Polars aurait été une alternative intéressante à Pandas, surtout pour les transformations importantes avant DuckDB/PostgreSQL.
Polars constitue une alternative performante à Pandas pour les traitements ETL volumineux : son exécution multithread, son modèle **colonnaire et son mode Lazy** permettent généralement de réduire les temps de traitement et la consommation mémoire. Pour SIRENE, il pourrait constituer une évolution pertinente entre Pandas et DuckDB lorsque les traitements dépassent les capacités d'un DataFrame Pandas classique.

## DuckDB + dbt + Dagster

L'idée principale est de construire une Modern Data Stack locale avec : DuckDB + dbt + Dagster

DuckDB → moteur analytique et transformation des données.
dbt → transformation SQL, tests, documentation, dépendances et versionnement.
Dagster → orchestration des traitements, planification, dépendances, monitoring et gestion des partitions.

Il y a neanmoins qlq limites
- la difficulté de debugger des fichiers DuckDB en production ;
- l'absence de certaines fonctions de gouvernance/RBAC des plateformes Cloud ; des outils encore moins matures que ceux des bases traditionnelles ;
- les problèmes de concurrence liés au modèle DuckDB ;
- la nécessité d'une bonne stratégie de partitionnement.

L'expérience menée sur SIRENE rejoint les conclusions de Georg Heiler sur une Modern Data Stack locale basée sur DuckDB, dbt et Dagster. Cette architecture permettrait de réduire la complexité et les coûts du développement tout en améliorant la reproductibilité, les tests, le versionnement et l'orchestration ; PostgreSQL ou une plateforme Cloud pourrait ensuite être conservé pour la couche de restitution et de production.
