**BRIEF : Docker : pourquoi et comment ?**


# Partie 1 : Pourquoi utiliser Docker ?

## Introduction

Comme abordé dans le brief précédent, Docker permet de **reproduire les environnements**. Un projet peut fonctionner sur une machine mais rencontrer des problèmes sur une autre à cause des versions de Python, PostgreSQL, DuckDB, dbt ou de certaines dépendances.

Docker permet de regrouper l'application et son environnement dans un **conteneur isolé**, afin d'obtenir un fonctionnement plus homogène entre les environnements de **développement, test et production**.

### Les principaux éléments de Docker

| Élément            | Rôle                                                                                                   |
| ------------------ | ------------------------------------------------------------------------------------------------------ |
| **Image**          | Modèle contenant l'application, les dépendances et l'environnement nécessaires à son exécution.        |
| **Conteneur**      | Instance exécutable d'une image, isolée du système hôte.                                               |
| **Dockerfile**     | Fichier décrivant comment construire une image : base, dépendances, fichiers et commande de démarrage. |
| **Volume**         | Permet de conserver ou partager des données en dehors du cycle de vie du conteneur.                    |
| **Docker Compose** | Permet de définir et démarrer plusieurs services ensemble, par exemple PostgreSQL + pipeline dbt.      |

### Vue d'ensemble

```text
                 Docker Compose
                       │
          ┌────────────┴────────────┐
          │                         │
     PostgreSQL                  Pipeline
          │                 Python + DuckDB
          │                         │
          └────────────┬────────────┘
                       │
                      dbt
```

### Docker et les machines virtuelles

Il ne faut pas forcément utiliser Docker immédiatement. Il faut d'abord vérifier que le pipeline fonctionne correctement dans un environnement reproductible.

Une **machine virtuelle (VM)** émule une machine complète avec son propre système d'exploitation et son environnement.

Un conteneur Docker, lui, isole principalement l'application et ses dépendances tout en partageant le noyau du système hôte ou de l'environnement de virtualisation.

Docker et les VM ne sont donc pas nécessairement concurrents : ils peuvent être **complémentaires**. Par exemple, **Docker Desktop sous Windows utilise une couche de virtualisation pour faire fonctionner les conteneurs Linux**.

### Quand utiliser Docker ?

L'utilisation de Docker est particulièrement justifiée lorsqu'il faut :

* reproduire un environnement ;
* isoler une application et ses dépendances ;
* faciliter le déploiement ;
* travailler avec plusieurs services ;
* garantir une certaine homogénéité entre développement, test et production.

À l'inverse, Docker peut devenir du **sur-engineering (overengineering)** pour un petit script Python autonome, avec peu de dépendances et sans besoin de déploiement reproductible.

### Conclusion

Docker résout donc le fameux **« ça marche sur ma machine »** en encapsulant l'application, ses dépendances et sa configuration dans un environnement reproductible et isolé, afin de faciliter son exécution dans différents environnements.

---

# Partie 2 : Comment utiliser Docker ?

## Le vocabulaire

Il faut voir Docker comme une **chaîne logique** plutôt que comme une simple liste de commandes :

```text
Dockerfile → Image → Conteneur → Port / Volume → Compose → Registre
```

### Vue d'ensemble

```text
                 DOCKERFILE
                     │
                     │ docker build
                     ▼
                  ┌───────┐
                  │ IMAGE │
                  └───┬───┘
                      │
                      │ docker run
                      ▼
                ┌────────────┐
                │ CONTENEUR  │
                │            │
                │ Python     │
                │ Application│
                └─────┬──────┘
                      │
             ┌────────┴────────┐
             │                 │
          PORT 8080          VOLUME
             │                 │
             ▼                 ▼
        Navigateur          Données
```

Et lorsque plusieurs conteneurs doivent fonctionner ensemble :

```text
                       DOCKER COMPOSE
                             │
                ┌────────────┴────────────┐
                ▼                         ▼
         ┌──────────────┐          ┌──────────────┐
         │ Application  │          │  PostgreSQL  │
         │    Python    │◄────────►│   Database   │
         └──────────────┘          └──────┬───────┘
                                          │
                                        VOLUME
                                          │
                                          ▼
                                       Données
```

Les définitions ci-dessous suivent principalement la terminologie officielle de [Docker Docs](https://docs.docker.com/get-started/docker-overview/?utm_source=chatgpt.com).

## 1. Une image Docker

Une image est un paquet immuable contenant les fichiers, bibliothèques, dépendances et configurations nécessaires pour exécuter une application. C'est le **modèle à partir duquel on crée un conteneur**.

On peut retenir :

> **Une image = un modèle ou une recette.**
> **Un conteneur = une instance créée à partir de ce modèle.**

Par exemple, on peut récupérer une image d'une application depuis un registre, puis créer un conteneur à partir de cette image.

[Docker Docs — What is an image?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-an-image/?utm_source=chatgpt.com)

---

## 2. Un conteneur

Un conteneur est une **instance exécutable d'une image**. Il constitue un environnement isolé dans lequel le processus de l'application s'exécute.

Exemple :

```bash
docker run sirene --version
```

Un conteneur n'est pas une machine virtuelle complète.

```text
Machine virtuelle          Conteneur Docker
──────────────────         ──────────────────
OS complet                 Application
Kernel                     + dépendances
Applications               + environnement
```

[Docker Docs — Docker overview](https://docs.docker.com/get-started/docker-overview/?utm_source=chatgpt.com)

---

## 3. Le Dockerfile

Le Dockerfile est un fichier texte qui décrit **comment construire une image Docker**. Chaque instruction représente une étape de construction.

Exemple pour une application Python :

```dockerfile
FROM python:3.12
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "main.py"]
```

Explication :

```text
FROM       → part d'une image Python
WORKDIR    → travaille dans /app
COPY       → copie requirements.txt
RUN        → installe les dépendances
COPY       → copie l'application
CMD        → lance l'application
```

Puis :

```bash
docker build -t mon-app .
```

permet de construire l'image `mon-app`.

---

## 4. Les couches et le cache

Les **couches (layers)** sont une notion importante pour comprendre pourquoi Docker peut reconstruire rapidement une image.

Les différentes instructions du Dockerfile participent à la construction de couches. Docker peut ensuite réutiliser les couches qui n'ont pas changé grâce au **cache de construction**.

Exemple conceptuel :

```text
Dockerfile
     │
     ├── FROM python:3.12
     │       ↓
     │    Couche 1 : Python
     │
     ├── COPY requirements.txt
     │       ↓
     │    Couche 2 : requirements
     │
     ├── RUN pip install
     │       ↓
     │    Couche 3 : dépendances
     │
     └── COPY .
             ↓
          Couche 4 : code
```

[Docker Docs — Understanding image layers](https://docs.docker.com/get-started/docker-concepts/building-images/understanding-image-layers/?utm_source=chatgpt.com)

---

## 5. Un registre : Docker Hub

Un **registre (registry)** est un service permettant de stocker, distribuer et partager des images Docker.

**Docker Hub** est le registre public de référence de l'écosystème Docker.

Par exemple :

```bash
docker pull hello-world
```

permet de récupérer l'image `hello-world` depuis un registre.

[Docker Docs — What is a registry?](https://docs.docker.com/get-started/docker-concepts/the-basics/what-is-a-registry/?utm_source=chatgpt.com)

---

## 6. Un volume

Un volume permet de **conserver des données indépendamment du cycle de vie d'un conteneur**.

C'est particulièrement important pour une base PostgreSQL.

Sans volume, les données stockées dans le système de fichiers du conteneur peuvent être perdues lorsque le conteneur est supprimé.

```text
Conteneur PostgreSQL
        │
        ▼
/var/lib/postgresql/data
        │
        ▼
Volume Docker
        │
        ▼
Données persistantes
```

---

## 7. Un port

Un port permet de rendre accessible depuis l'extérieur du conteneur un service qui écoute sur un port à l'intérieur du conteneur.

Par exemple, une application écoute sur le port `5000` dans le conteneur :

```text
PC : localhost:8080
          │
          │
          ▼
Conteneur : port 5000
```

La commande :

```bash
docker run -p 8080:5000 mon-app
```

signifie :

```text
8080 = port de la machine hôte
5000 = port du conteneur
```

---

## 8. Docker Compose

Docker Compose est particulièrement utile pour le **Data Engineering**.

Il permet de définir plusieurs services dans un fichier YAML et de les gérer ensemble.

Dans notre cas, on peut avoir :

* une application Python ;
* PostgreSQL ;
* éventuellement dbt intégré au pipeline.

[Docker Docs — Docker Compose](https://docs.docker.com/compose/?utm_source=chatgpt.com)

Exemple :

```yaml
services:

  app:
    build: .
    ports:
      - "8080:5000"

  postgres:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: exemple
    volumes:
      - pgdata:/var/lib/postgresql/data

volumes:
  pgdata:
```

Pour démarrer les services :

```bash
docker compose up
```

Pour les arrêter :

```bash
docker compose down
```

### En résumé

| Notion             | À retenir                                                          |
| ------------------ | ------------------------------------------------------------------ |
| **Image**          | Modèle immuable permettant de créer un conteneur                   |
| **Conteneur**      | Instance exécutable d'une image                                    |
| **Dockerfile**     | Fichier qui décrit comment construire une image                    |
| **Couche**         | Partie immuable de l'image construite à partir des instructions    |
| **Cache**          | Réutilisation des couches déjà construites pour accélérer le build |
| **Registre**       | Stockage et distribution des images                                |
| **Docker Hub**     | Registre public de référence de l'écosystème Docker                |
| **Volume**         | Stockage persistant indépendant du conteneur                       |
| **Port**           | Moyen de publier un service du conteneur vers l'extérieur          |
| **Docker Compose** | Définition et gestion de plusieurs services ensemble               |

---

# Partie 3 : Première manipulation

L'objectif est d'installer Docker puis de **lancer une image existante récupérée depuis un registre**, par exemple Docker Hub avec l'image `hello-world`.

### Étape 1 — Récupérer l'image

```bash
docker pull hello-world
```

➡️ Récupère l'image `hello-world` depuis Docker Hub.

### Étape 2 — Vérifier les images locales

```bash
docker images
```

➡️ Affiche les images présentes sur la machine.

### Étape 3 — Lancer l'image

```bash
docker run hello-world
```

➡️ Docker crée un **conteneur à partir de l'image** et l'exécute.

Le conteneur affiche :

```text
Hello from Docker!
```

Puis le programme se termine normalement.

### Étape 4 — Vérifier les conteneurs

```bash
docker ps
```

➡️ Affiche les conteneurs actuellement en fonctionnement.

Comme `hello-world` s'arrête immédiatement, il n'apparaît généralement plus dans `docker ps`.

Pour voir également les conteneurs arrêtés :

```bash
docker ps -a
```

On peut alors constater que le conteneur `hello-world` possède généralement le statut :

```text
Exited (0)
```

L'image, quant à elle, existe toujours.

### Observation

J'ai d'abord récupéré l'image `hello-world` depuis le registre Docker Hub avec :

```bash
docker pull hello-world
```

L'image a alors été téléchargée et stockée localement.

Ensuite, avec :

```bash
docker run hello-world
```

Docker a créé un conteneur à partir de cette image et l'a lancé.

Le conteneur a exécuté le programme qui a affiché **« Hello from Docker! »**, puis s'est arrêté normalement avec le statut **`Exited (0)`**.

![Image](https://images.openai.com/static-rsc-4/NngKK0feE_dV3KssZlwVQrDMQ-OKy032THblts-9vuApudwntB0vOLn6VtxQ4es7D-RZIAo9YtqrXE-hsoGNy8gckpBIe9XiVBQb3pUNqYv1DOgSCz1jU0c9tBDZRgqhexpKHXT9CNh2u2tMQQOgwUbuDvF6_jQdYsC71Vp8sdghqp7ByYyH6JFZVKg0jJfQ?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/81QQ87BnJm0djKuCoYzgFvFsRH3aZfEvynfDLKb18BcZ9CUU30VQWwKIhbGUfp45YHH3BvrpONAEHOqxMSHPZfXN30YoOyMMeQfCWtNI1XXtKXuOTUKHPWXJVk6-AyGtxjiZj02plqgC_CVhXmLWNN5r0oVPpd7vvVWJdSJl-UxT4QOu7M6CwsC-hCMBOnFc?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/Xr_76SfpWoGU0MDB0seFNrY5jo7zFsxQ4FrnC-P1In8Vh4DmbDQQsRVs_9UKVOFnMjbF3l7RiKcEQ3UmBv4gZ6JcR4ReGNSzFcBWGsDsXvpoXS-prDHOqYKqsTIkuF9zrAkAvXhJDS6PMnktePP49kvAP-aGwMQan3wYsa_yx2-jhj442a1YBgm_5ghzyD6Q?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/s8e2fXR4GBClltz3Bh6XBRzj_NIXbLvjbKSfU-NK-I4YDyfVh-h9Nf7QV53SXSEE-uilRyAhYrNLeMERage0ieIh5OmQG78nyzzk_3VxzQRphTKp9dnx2XvTs5R9rQ0Had9YvzBAep0vTjNFcpqALkoGGx74F9HGCmzYAbyauerrWYydX5LkeXjevu8uhVSX?purpose=fullsize)

![Image](https://images.openai.com/static-rsc-4/QINDIryRUhR1YvLYUGKeNgi3GVyR1asbBKVJ8GaSpI6VbsgG1TcdnFdYIhlJSkxAIq6cWWdGXoLg1vwWKz2RG3PG8immQEXYEVunt3kGgNcpk64pAFK4W7rVNdoK0j_UlVi-V77Aft77A2mx53ke8D-2Jl6BUPDx5D8fx8FpiLh0VwzMJH7tGZt6r_9CKORE?purpose=fullsize)

L'image et le conteneur sont donc deux éléments différents :

> **L'image est le modèle ; le conteneur est une instance exécutable de cette image.**

Dans cette manipulation, je n'ai pas utilisé de Dockerfile : il aurait servi à construire ma propre image.

Je n'ai pas non plus utilisé de volume, de port ou de Docker Compose. Ces éléments seront nécessaires lorsque nous passerons à une application composée de plusieurs services.

**L'opération réalisée est donc :**

```text
Docker Hub (registre)
        │
        │ docker pull
        ▼
Image hello-world
        │
        │ docker run
        ▼
Conteneur
        │
        ▼
Hello from Docker!
        │
        ▼
Exited (0)
```

---

# Partie 4 : Retour à l'Observatoire Sirene

Pour conteneuriser l'**Observatoire Sirene**, il faut distinguer l'image du pipeline de l'image PostgreSQL.

L'idée est de transformer le pipeline Python/SQL/dbt en **image Docker personnalisée**.

## 1. Quelle serait l'image du pipeline ?

L'image pourrait s'appeler :

```text
observatoire-sirene-pipeline
```

Elle contiendrait notamment :

```text
observatoire-sirene-pipeline
│
├── Python
├── scripts Python
│   ├── collecte.py
│   ├── nettoyage.py
│   ├── load.py
│   └── run_entrepot.py
│
├── dépendances Python
│   ├── pandas
│   ├── SQLAlchemy
│   ├── psycopg2
│   └── requests
│
├── SQL / dbt
│
└── configuration nécessaire au pipeline
```

Cette image serait construite à partir d'un **Dockerfile**.

```text
                 Dockerfile
                     │
                     │ docker build
                     ▼
       ┌─────────────────────────────┐
       │ observatoire-sirene-pipeline│
       │                             │
       │ Python + dépendances        │
       │ + code du pipeline          │
       │ + SQL / dbt                 │
       └──────────────┬──────────────┘
                      │
                      │ docker run
                      ▼
               Conteneur pipeline
```

## 2. Quels services dans Docker Compose ?

L'Observatoire Sirene utilise PostgreSQL. Il est donc préférable de **ne pas mettre PostgreSQL dans la même image que le pipeline**.

Je mettrais au minimum **deux services** dans `docker compose` :

```text
                  Docker Compose
                       │
          ┌────────────┴────────────┐
          ▼                         ▼
   ┌──────────────┐          ┌──────────────┐
   │   pipeline   │          │   PostgreSQL  │
   │              │          │              │
   │ Python       │─────────►│ Base Sirene  │
   │ SQL          │          │              │
   │ dbt          │          └──────┬───────┘
   └──────────────┘                 │
                                    ▼
                                VOLUME
                                    │
                                    ▼
                              Données persistantes
```

Les deux services essentiels sont donc :

```yaml
services:

  pipeline:
    build: .
    # Python + code + dépendances + dbt

  postgres:
    image: postgres:17
    # Base de données Observatoire Sirene
```

Le réseau créé automatiquement par Docker Compose permet au service `pipeline` de communiquer avec le service `postgres` **sans utiliser `localhost`**.

Par exemple, dans la configuration du pipeline, l'hôte PostgreSQL sera le nom du service :

```text
postgres
```

et non :

```text
localhost
```

## 3. Où placer le volume ?

Le volume doit être placé sur le service **PostgreSQL**, car c'est lui qui contient les données que l'on veut conserver.

```text
Docker Compose
│
├── pipeline
│   └── traitement des données
│
└── postgres
    ├── Base Observatoire Sirene
    │
    └── volume
         └── données persistantes
```

Exemple :

```yaml
services:

  postgres:
    image: postgres:17
    volumes:
      - sirene_data:/var/lib/postgresql/data

  pipeline:
    build: .
    depends_on:
      - postgres

volumes:
  sirene_data:
```

Le volume :

```text
sirene_data
```

est donc associé au répertoire de données PostgreSQL :

```text
/var/lib/postgresql/data
```

Ainsi, si le conteneur PostgreSQL est supprimé et recréé, les données restent dans le volume.

⚠️ Il faut cependant faire attention à la commande :

```bash
docker compose down -v
```

car `-v` demande également la suppression des volumes associés.

---

# Bonnes pratiques et règles supplémentaires pour la conformité

Pour une conteneurisation propre de l'Observatoire Sirene, plusieurs bonnes pratiques sont à respecter :

* **Une responsabilité par conteneur** : le pipeline et PostgreSQL doivent être des services séparés.
* **Ne pas stocker les données dans l'image** : les données PostgreSQL doivent être placées dans un volume.
* **Ne pas intégrer les mots de passe dans le Dockerfile** : utiliser des variables d'environnement ou des mécanismes de secrets adaptés.
* **Ne pas mettre `localhost` pour joindre PostgreSQL depuis le pipeline** : utiliser le nom du service Compose, par exemple `postgres`.
* **Utiliser un fichier `.dockerignore`** pour éviter d'envoyer inutilement des fichiers dans le contexte de build.
* **Épingler autant que possible les versions** des images et dépendances pour améliorer la reproductibilité.
* **Construire une image légère** en choisissant une image de base adaptée.
* **Séparer le code, la configuration et les données persistantes**.
* **Ne pas mettre PostgreSQL et le pipeline dans la même image**.
* **Documenter les commandes principales** : `docker build`, `docker run`, `docker compose up`, `docker compose down`.
* **Tester la reconstruction de l'environnement** afin de vérifier que le projet fonctionne réellement sans dépendre de la machine locale.
* **Éviter le sur-engineering** : Docker doit répondre à un besoin réel de reproductibilité, d'isolation ou de déploiement.

### Architecture finale retenue

```text
                         Docker Compose
                              │
               ┌──────────────┴──────────────┐
               │                             │
               ▼                             ▼
   ┌────────────────────────┐      ┌─────────────────────┐
   │ observatoire-sirene-   │      │ PostgreSQL          │
   │ pipeline               │      │                     │
   │                        │      │ Base Observatoire   │
   │ Python                 │─────►│ Sirene              │
   │ pandas                 │      │                     │
   │ SQLAlchemy             │      └──────────┬──────────┘
   │ psycopg2                │                 │
   │ SQL / dbt              │                 ▼
   └────────────────────────┘          ┌──────────────┐
                                       │ sirene_data  │
                                       │   VOLUME     │
                                       └──────────────┘
```

**En résumé :** l'image `observatoire-sirene-pipeline` encapsule le code et l'environnement du pipeline ; l'image officielle `postgres` fournit la base de données ; Docker Compose orchestre les deux services ; et le volume `sirene_data` garantit la persistance des données.
