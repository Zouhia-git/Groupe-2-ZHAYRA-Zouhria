# 🚀 Redis Cluster & Sentinel – Gestion distribuée des joueurs et des scores

## 📌 Présentation du projet

Ce projet consiste à mettre en place une architecture de stockage distribuée et hautement disponible basée sur **Redis Cluster**, avec une application cliente développée en Python.

L'objectif est de démontrer les mécanismes de distribution des données, de réplication, de disponibilité et de tolérance aux pannes à travers une application de gestion des joueurs et de leurs scores.

L'application permet d'ajouter des joueurs, de stocker leurs informations, de gérer un classement dynamique et d'afficher les meilleurs joueurs.

Le déploiement est réalisé avec **Docker Compose**, ce qui permet d'exécuter plusieurs instances Redis dans des conteneurs indépendants.

## 🎯 Objectifs du projet

- Comprendre le fonctionnement de Redis Cluster.
- Distribuer les données sur plusieurs nœuds Redis.
- Comprendre le mécanisme des 16 384 Hash Slots.
- Mettre en place la réplication entre les nœuds Master et Replica.
- Comprendre la haute disponibilité et la tolérance aux pannes.
- Simuler une panne avec Docker et observer le mécanisme de Failover.
- Développer une application Python connectée au cluster Redis.

## 🏗️ Architecture du projet

L'architecture repose sur **6 nœuds Redis** :

| Nœud | Rôle |
|---|---|
| Redis 7000 | Master |
| Redis 7001 | Master |
| Redis 7002 | Master |
| Redis 7003 | Replica de Redis 7002 |
| Redis 7004 | Replica de Redis 7000 |
| Redis 7005 | Replica de Redis 7001 |

Les trois Masters se partagent les 16 384 Hash Slots, tandis que les trois Replicas assurent la réplication des données.

L'application Python communique avec le cluster à travers le réseau Docker.

> **Remarque :** Redis Cluster assure lui-même la gestion des Masters, des Replicas et du Failover. Redis Sentinel est un mécanisme distinct de haute disponibilité, généralement utilisé avec Redis en mode non-Cluster. Ce projet utilise Redis Cluster et ne déploie pas un service Sentinel séparé.

## 🛠️ Technologies utilisées

- **Redis 7** : système de stockage de données en mémoire.
- **Redis Cluster** : distribution des données et réplication.
- **Python 3.12** : développement de l'application cliente.
- **Redis-py** : bibliothèque Python permettant de communiquer avec Redis.
- **Docker** : conteneurisation des services.
- **Docker Compose** : orchestration des conteneurs.

## 📂 Structure du projet

```text
redis-docker/
│
├── docker-compose.yml     # Configuration des services Docker
│
├── app.py                 # Application Python de gestion des joueurs
│
├── requirements.txt       # Dépendances Python
│
└── README.md              # Documentation du projet
```

## ⚙️ Installation et configuration

### 1. Prérequis

Avant de commencer, installer :

- Docker Desktop
- Docker Compose
- Git

Vérifier les installations :

```bash
docker --version
docker-compose --version
```

### 2. Cloner le projet

```bash
git clone <URL_DU_DEPOT_GITHUB>
```

Accéder au dossier :

```bash
cd redis-docker
```

### 3. Démarrer les nœuds Redis

```bash
docker-compose up -d redis-7000 redis-7001 redis-7002 redis-7003 redis-7004 redis-7005
```

### 4. Vérifier les conteneurs

```bash
docker ps
```

Les six conteneurs Redis doivent être en cours d'exécution.

### 5. Créer le cluster Redis

Exécuter la commande suivante :

```bash
docker exec -it redis-docker-redis-7000-1 redis-cli --cluster create redis-7000:7000 redis-7001:7001 redis-7002:7002 redis-7003:7003 redis-7004:7004 redis-7005:7005 --cluster-replicas 1
```

Confirmer la configuration en saisissant :

```text
yes
```

Cette commande crée :
- 3 nœuds Masters.
- 3 nœuds Replicas.
- Une répartition automatique des 16 384 Hash Slots.

### 6. Vérifier l'état du cluster

```bash
docker exec -it redis-docker-redis-7000-1 redis-cli --cluster check redis-7000:7000
```

Pour afficher les Hash Slots :

```bash
docker exec -it redis-docker-redis-7000-1 redis-cli -p 7000 cluster slots
```

### 7. Lancer l'application Python

```bash
docker-compose up python-app
```

L'application génère automatiquement 10 joueurs avec des scores et des niveaux aléatoires, puis affiche le Top 5.

## 💻 Fonctionnalités de l'application

### 1. Ajouter un joueur

Chaque joueur possède :
- Un identifiant unique.
- Un nom d'utilisateur.
- Un score.
- Un niveau.

Les informations sont enregistrées dans une structure Redis Hash.

### 2. Gérer le classement

Un Sorted Set Redis (`leaderboard`) permet de classer automatiquement les joueurs selon leurs scores.

### 3. Afficher le Top 5

L'application récupère les cinq meilleurs joueurs grâce à la commande :

```python
r.zrevrange("leaderboard", 0, 4)
```

### 4. Répartition des données

Redis Cluster utilise la fonction de hachage CRC16 pour déterminer le Hash Slot associé à chaque clé.

Les 16 384 slots sont répartis entre les trois Masters.

## 🔄 Démonstration du Failover

L'un des objectifs importants du projet est de tester la tolérance aux pannes.

### Étape 1 : Vérifier les nœuds

```bash
docker ps
```

### Étape 2 : Simuler une panne

Arrêter le Master Redis 7001 :

```bash
docker stop redis-docker-redis-7001-1
```

### Étape 3 : Observer la promotion du Replica

Le Replica Redis 7005 peut être automatiquement promu au rôle de Master si les conditions de quorum et d'élection sont satisfaites.

### Étape 4 : Vérifier le nouveau cluster

```bash
docker exec -it redis-docker-redis-7000-1 redis-cli -p 7000 cluster nodes
```

### Étape 5 : Redémarrer le nœud

```bash
docker start redis-docker-redis-7001-1
```

Cette démonstration permet d'observer le mécanisme de Failover automatique de Redis Cluster.

## 📊 Résultat attendu

Exemple de sortie de l'application :

```text
Top 5 joueurs :

1. Player2 - Score: 3220 Level: 19
2. Player8 - Score: 2234 Level: 19
3. Player6 - Score: 2068 Level: 10
4. Player3 - Score: 1924 Level: 12
5. Player9 - Score: 843 Level: 10
```

Les valeurs peuvent varier à chaque exécution, car les scores et les niveaux sont générés aléatoirement.

## 📚 Concepts étudiés

| Concept | Description |
|---|---|
| Redis Cluster | Architecture distribuée |
| Master | Nœud principal qui gère une partie des données |
| Replica | Copie des données d'un Master |
| Hash Slots | 16 384 emplacements de distribution |
| Replication | Synchronisation des données entre Master et Replica |
| Failover | Promotion automatique d'un Replica en Master après une panne |
| Docker Compose | Gestion des conteneurs |

## 👩‍💻 Auteurs

**Projet réalisé dans le cadre du Master BDSI**

- Karima NACHID IDRISSI
- Zhayra ZOUHRIA

Université Sidi Mohamed Ben Abdellah – Fès

## 📄 Licence

Ce projet est réalisé dans un cadre académique et pédagogique.
