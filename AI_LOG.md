## Entrée 2026-11-25

- Outil IA utilisé : Copilot SDK dans VS Code.
- Prompt : « essaie de trouver où j'en suis et finis-le; prends ton temps, l'essentiel tu le finis ».
- Sortie obtenue : revue des six ateliers fournis, implémentation des vues CBV et formulaires, inscription/connexion, règles d'accès par entreprise, parcours d'offre, administration enrichie, migrations et tests.
- Écarts identifiés : vues vides pour plusieurs applications, formulaires qui auraient exposé les champs d'appartenance, absence de contrôle propriétaire, incohérence entre le modèle `Offre` et les migrations, et anciens types de contenu admin.
- Corrections apportées : champs de formulaire explicitement limités, entreprise liée côté serveur, querysets de modification/suppression filtrés par propriétaire, cascade d'acceptation exécutée via `save()`, migration par renommage pour préserver les offres, fusion des anciens types de contenu et de leurs journaux/permissions.
- Revue des raccourcis ORM : le code initial de cascade utilisait `.update()`, qui contourne `save()` et `clean()`. Il a été remplacé par des sauvegardes de modèles. Le tableau de contrôle utilise `annotate(Count(...))` pour détecter les doublons et les transporteurs sans flotte.
- Validation : `manage.py check`, cohérence des migrations et 14 tests Django réussis.
