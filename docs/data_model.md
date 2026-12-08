## Coordinator
Le coordinator est un processus unique et persistant. Il récupère les soumissions de job, gère la queue et affecte les jobs aux workers qui sont **IDLE**. Il est l'unique source de vérité
Un job ne peut pas être attribué deux fois parce que lorsqu'il est affecté à un worker :
- son id disparaît de la queue
- son status passe de **QUEUED** à **PREPARING**
- un worker_id lui est assigné

Le job est considéré comme attribué s'il renpli ces trois conditions.

Si un worker plante, pour le moment on ne fait rien, vu qu'on a qu'un seul worker.
Une fois le job terminé, le coordinator récupère tous les attributes du job et les stocke dans une base de donnée.

***

## Worker
Un worker est un processus persistant, qui attend de recevoir un job pour l'exécuter.
Pour le moment, on ne fait qu'avec un seul worker.
Le worker fonctionne sur un cycle de polling. Il interroge périodiquement le Coordinator pour savoir si un job est disponible.

### Attributes
Un worker peut être représenté par plusieurs attributes :

| Attribute      | Type     | Role                         |
| :---           | :----    | :----                        |
| id             | UUID     | identifiant unique du worker |
| hostname       | String   | nom de la machine            |
| status         | Enum     | état de la machine           |
| current_job_id | UUID     | job actuellement exécuté     |
| started_at     | datetime | démarrage du worker          |
| last_heartbeat | datetime | dernier signal de présence   |

#### id
C'est un identifiant unique pour chaque worker.

#### hostname
Nom de la machine sur laquelle le Worker tourne.

#### status
Le status décrit l'état du worker :
- IDLE : disponible.
- BUSY : en cours d'exécution d'un job.
- OFFLINE : arrêté.

#### current_job_id
Identifiant du job en cours d'exécution.

#### started_at
Date de démarrage du worker.

#### last_heartbeat
Date du dernier signal de présence du worker.

### Cycle de polling
- 1 Worker : demande de travail
- 2 Coordinator : consultation de la queue
- 3 Coordinator : attribution
- 4 Worker : exécution
- 5 Worker : reprent le polling une fois le job terminé.

### Exchange

| Operation         | Role                                                 |
| :----             | :----                                                |
| request_job       | Demande si un job est disponible au Coordinator      |
| report_job_update | Transmet un nouvel état des informations d'exécution |

Pour commencer, le Worker va interroger le Coordinator toutes les 2 secondes.
Le Worker peut seulement interroger le Coordinator lorsqu'il est **IDLE**.
Le Worker ne fait pas de polling  lorsque son status est ***BUSY*.

***

## RenderJob

Un render job effectue plusieurs tasks :
- préparer le workspace (puis copie le fichier donné en entrée)
- lancer le rendu blender
- collecter les résultats

### Attributes

Un render job est représenter par plusieurs attributes qui décrivent ses inputs, outputs, état d'avancement, informations de calcul.

| Attribute           | Type      | Role                                  |
| :---                | :----     | :---                                  |
| id                  | UUID      | identifiant unique                    |
| status              | Enum      | état du job                           |
| input_path          | Path      | fichier source                        |
| workspace_path      | Path      | chemin du workspace                   |
| created_at          | datetime  | soumission du job                     |
| started_at          | datetime  | début effectif                        |
| finished_at         | datetime  | fin effective                         |
| output_path         | Path      | répertoire de sortie                  |
| log_path            | Path      | log global                            |
| error_message       | String    | erreur éventuelle                     |
| username            | String    | utilisateur ayant soumis le job       |
| worker_id           | UUID      | worker ayant exécuté le job           |
| blender_command     | list[str] | commande Blender lancée pour le rendu |
| blender_log_path    | Path      | log de Blender                        |
| blender_return_code | Integer   | code de retour de Blender             |

#### id
C'est un identifiant unique pour chaque job. Des soumissions de job peuvent arriver simultanément, donc privilégier un UUID indépendant de la date et de l'heure.

#### status
Le status décrit l'état d'avancement du job :
- QUEUED : le job est en attente d'un worker disponible pour démarrer.
- PREPARING : le job commence en faisant le setup du workspace.
- RENDERING : le job lance le rendu.
- COLLECTING : le rendu est fini, le job collecte les infos de son exécution.
- COMPLETED : le job est fini
- FAILED : le job a échoué, pour le moment, on ne relance pas de job. Ce status peut arriver à tout moment après la queue.

Les status suivent ces règles :
- Un job ne peut pas passer directement de **QUEUED** à **RENDERING**.
- Un job **COMPLETED** ne peut plus changer de status.
- Un job **FAILED** ne peut plus changer de status.
- Un échec pendant n'importe qu'elle étape entraîne un status **FAILED**.

Pour le moment, on ne relance pas de job après un échec.

#### times
- created_at : renseigné lors de la création du job.
- started_at : renseigné lorsque le status passe de **QUEUED** à **PREPARING**.
- finished_at : rensigné lorsque le status passe de à **COMPLETED** ou **FAILED**.

#### paths
- L'input_path est simplement le fichier .blend donné en entrée.
- Les created_at, started_at et finished_at sont les dates de création du job, démarrage du job et fin du job.
- L'output_path correpond au répertoire de sortie qui va contenir la ou les images rendues.
- Le log_path correspond au fichier de log généré par le job (toutes les étapes). À voir si on fait aussi un log path dédié pour le rendu blender seulement.

#### error_message
Un texte qui contient l'error message, au moment où le job a échoué.

#### username
Le nom de l'utilisateur qui a soumis le job. On peut commencer par simplement récupérer cette information par le nom du user linux.

#### worker_id
L'identifiant unique du worker qui a exécuté le job.

#### blender infos
- blender_command : commande Blender lancée pour le rendu, permet d'être réutilisée pour du debug.
- blender_log_path : log généré par la commande blender qui lance le rendu.
- blender_return_code: code de retour suite à l'exécution de la commande blender.

## Data

On dénombre trois types données :

| Category   | Stockage   | Example                             |
| :---       | :---       | :---                                |
| status     | None       | état du worker, du job, de la queue |
| persistent | database   | informations issues des jobs        |
| files      | répertoire | scènes .blend, images rendues, logs |

Pour la base de données, on aura deux tables, une pour les worker et une pour les jobs.

Pour les fichiers générés, ça donnera cette structure :

```text
workspace/
└── jobs/
    └── <job_uuid>/
        ├── input/
        │   └── scene.blend
        ├── output/
        │   ├── frame_0001.png
        │   ├── frame_0002.png
        │   └── frame_0003.png
        └── logs/
            ├── ouranos.log
            └── blender.log
```
***