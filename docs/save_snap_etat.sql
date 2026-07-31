{% snapshot snap_etat %}

{{
    config(
        target_schema="observatoire",
        unique_key="siret",
        strategy="check",
        check_cols=[
            "etat",
            "code_ape",
            "code_commune",
            "code_tranche"
        ]
    )
}}

SELECT

    siret,

    date_debut,

    etat,

    code_ape,

    nomenclature_ape,

    code_commune,

    libelle_commune,

    code_tranche

FROM {{ ref('stg_periodes') }}


{% endsnapshot %}