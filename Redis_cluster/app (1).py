import redis
import random
import time

# Attendre un peu que le cluster soit prêt
time.sleep(5)

# Connexion au Redis Cluster via un nœud Docker
r = redis.RedisCluster(host='redis-7000', port=7000, decode_responses=True)

# Ajouter ou mettre à jour un joueur
def add_player(player_id, username, score, level):
    key = f"player:{player_id}"
    r.hset(key, mapping={"username": username, "score": score, "level": level})
    r.zadd("leaderboard", {player_id: score})

# Récupérer les infos d'un joueur
def get_player(player_id):
    key = f"player:{player_id}"
    return r.hgetall(key)

# Top N joueurs
def top_players(n=5):
    top_ids = r.zrevrange("leaderboard", 0, n-1)
    return [get_player(pid) for pid in top_ids]

# Simuler l'ajout de joueurs
for i in range(1, 11):
    add_player(i, f"Player{i}", random.randint(0, 5000), random.randint(1, 20))

print("Top 5 joueurs :")
for idx, player in enumerate(top_players(), start=1):
    print(f"{idx}. {player['username']} - Score: {player['score']} Level: {player['level']}")
