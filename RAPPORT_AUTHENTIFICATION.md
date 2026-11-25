# Authentification et autorisation

L'authentification établit l'identité de la personne : Django vérifie son mot de passe, ouvre une session et fournit `request.user`. L'autorisation décide ensuite de ce que cette personne peut faire. Les vues TransConnect vérifient le type d'entreprise et filtrent les objets par entreprise propriétaire; être connecté ne donne donc pas accès aux véhicules, expéditions ou offres d'un autre compte.

Les contrôles sont appliqués côté serveur avec des mixins et des `get_queryset()` restreints. Les liens masqués dans les templates améliorent la navigation, mais ne remplacent jamais ces contrôles.
