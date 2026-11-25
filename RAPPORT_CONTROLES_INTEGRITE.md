# Contrôles d'intégrité TransConnect

La page admin `/admin/health-check/` exécute cinq contrôles ORM en lecture seule. Résultat observé sur la base locale le 25 novembre 2026 :

| Contrôle | Anomalies |
| --- | ---: |
| Offres proposées/acceptées incompatibles avec le statut de l'expédition | 0 |
| Expéditions publiées depuis plus de 7 jours | 2 |
| Transporteurs sans véhicule | 0 |
| Véhicules marqués disponibles malgré une offre acceptée | 0 |
| Plusieurs offres proposées du même transporteur sur une expédition | 0 |

Les deux expéditions anciennes méritent un suivi opérationnel; leur ancienneté ne prouve pas à elle seule une erreur de données.

Les contrôles protègent respectivement la cohérence de la cascade offre/expédition, le suivi des expéditions publiées, la capacité des transporteurs, la disponibilité des véhicules affectés et l'unicité d'une offre active par couple transporteur/expédition. Des mises à jour SQL en masse (`update()`), des imports, ou une indisponibilité non propagée peuvent produire ces anomalies sans appeler les validations des modèles.
