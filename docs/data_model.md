## RenderJob
Un render job effectue plusieurs tasks :
- préparer le workspace (puis copier le fichier donné en entrée)
- lancer le rendu blender
- collecter les résultats

### Attributes
Un job peut être représenté par ces attributs :
- id
- status
- input_path
- created_at
- started_at
- finished_at
- output_path
- log_path
- error_message
- username

#### id
L'id devrait se baser sur la date et l'heure, comme ça il sera unique.

#### status
Le status décrit l'état d'avancement du job :
- QUEUED : le job est en attente d'un worker disponible pour démarrer.
- PREPARING : le job commence en faisant le setup du workspace.
- RENDERING : le job lance le rendu.
- COLLECTING : le rendu est fini, le job collecte les infos de son exécution.
- COMPLETED : le job est fini
- FAILED : le job a échoué, pour le moment, on ne relance pas de job. Ce status peut arriver à tout moment après la queue.

#### paths
L'input_path est simplement le fichier .blend donné en entrée.
Les created_at, started_at et finished_at sont les dates de création du job, démarrage du job et fin du job.
L'output_path correpond au répertoire de sortie qui va contenir la ou les images rendues.
Le log_path correspond au fichier de log généré par le job (toutes les étapes). À voir si on fait aussi un log path dédié pour le rendu blender seulement.

#### error_message
Un texte qui contient l'error message, au moment où le job a échoué.

#### username
Le nom du user qui a soumis le job. On peut commencer par simplement récupérer cette information par le nom du user linux.

Il sera bien que le job conserve le code de retour du processus Blender, il pourrait faire partie du error_message (à qui on donnerait alors un nom plus générique), ou bien un attribute à part.
Il faut conserver les logs sur lesquels l'attribute log_path d'un RenderJob pointe. On doit pouvoir consulter tous les logs sans peine.
Pour le moment, on ne relance pas de job après un échec.

Je ne sais pas comment structurer les transitions entre les status pour le moment.

## Worker
Je ne sais pas si un job doit connaître son worker. Si oui, il faudra ajouter le worker dans les attributes du job peut-être.
Je ne sais pas comment un worker doit être architecturé, s'il est crée à la volée comme les RenderJobs ou pas.
