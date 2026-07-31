import duckdb
import os
from pathlib import Path
from dotenv import load_dotenv


# ============================================================
# Chargement environnement
# ============================================================

env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(dotenv_path=env_path)


# ============================================================
# Connexion PostgreSQL
# ============================================================

postgres_conn = (
    f"host={os.getenv('DB_HOST')} "
    f"port={os.getenv('DB_PORT')} "
    f"dbname={os.getenv('DB_NAME')} "
    f"user={os.getenv('DB_USER')} "
    f"password={os.getenv('DB_PASSWORD')}"
)


# ============================================================
# Chemin sortie parquet
# ============================================================

output = Path(".data/periodes_sample.parquet")

output.parent.mkdir(
    exist_ok=True
)


# ============================================================
# Extraction échantillon Rhône
# Exemple : Villeurbanne (69123)
# ============================================================

query = f"""

INSTALL postgres;
LOAD postgres;


ATTACH '{postgres_conn}'
AS pg_db
(TYPE POSTGRES);


COPY (

    SELECT *

    FROM pg_db.public.sirene_etablissement

    WHERE codeCommuneEtablissement = '69123'

    LIMIT 50000


)

TO '{output.as_posix()}'

(FORMAT PARQUET);


"""


# ============================================================
# Exécution
# ============================================================

conn = duckdb.connect()

try:

    conn.execute(query)

    print(
        f"Echantillon créé : {output}"
    )


    result = conn.execute(
        f"""
        SELECT COUNT(*)
        FROM read_parquet('{output}')
        """
    ).fetchone()[0]


    print(
        f"Nombre lignes : {result:,}"
    )


finally:

    conn.close()