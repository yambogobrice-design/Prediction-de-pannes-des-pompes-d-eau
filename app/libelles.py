"""Libellés français des états et des variables, utilisés par le serveur."""

ETATS = {
    "functional": "Fonctionnel",
    "functional needs repair": "À réparer",
    "non functional": "Hors service",
}
ORDRE = ["Fonctionnel", "À réparer", "Hors service"]

# Valeurs des variables traduites pour l'affichage (le modèle reçoit toujours les valeurs d'origine)
TRADUCTIONS = {
    "quantity": {"dry": "À sec", "enough": "Suffisante", "insufficient": "Insuffisante",
                 "seasonal": "Saisonnière", "inconnu": "Inconnue"},
    "waterpoint_type": {"cattle trough": "Abreuvoir", "communal standpipe": "Borne-fontaine",
                        "communal standpipe multiple": "Borne-fontaine multiple", "dam": "Barrage",
                        "hand pump": "Pompe à main", "improved spring": "Source aménagée", "other": "Autre"},
    "payment": {"inconnu": "Inconnu", "never pay": "Gratuit", "other": "Autre",
                "pay annually": "Paiement annuel", "pay monthly": "Paiement mensuel",
                "pay per bucket": "Paiement au seau", "pay when scheme fails": "Paiement en cas de panne"},
    "water_quality": {"coloured": "Colorée", "fluoride": "Fluorée", "fluoride abandoned": "Fluorée (abandonnée)",
                      "inconnu": "Inconnue", "milky": "Laiteuse", "salty": "Salée",
                      "salty abandoned": "Salée (abandonnée)", "soft": "Douce"},
    "management_group": {"commercial": "Commerciale", "inconnu": "Inconnue", "other": "Autre",
                         "parastatal": "Parapublique", "user-group": "Groupe d'usagers"},
}
