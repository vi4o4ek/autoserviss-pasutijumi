"""Kopīgas konstantes: atļautās vērtības un to attēlošanas nosaukumi."""

STATUSI = {
    "atverts": "Atvērts",
    "darba": "Darbā",
    "gaida_detalas": "Gaida detaļas",
    "pabeigts": "Pabeigts",
}

PRIORITATES = {
    "zema": "Zema",
    "normala": "Normāla",
    "augsta": "Steidzams",
}

# Prioritāšu secība kārtošanai: steidzamie vispirms
PRIORITATES_SECIBA = {"augsta": 0, "normala": 1, "zema": 2}
