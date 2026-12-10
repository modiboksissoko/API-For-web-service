import requests
import time

BASE_URL = "https://jsonplaceholder.typicode.com"



# %% =====================================================================
# Exercice 1 : Première requête GET
# ========================================================================


reponse = requests.get(f"{BASE_URL}/users/1")
print(reponse.status_code)
print(reponse.json())

# %% 2 - Affichage du nom, de l'e-mail et de la ville de l'utilisateur n°1.
data = reponse.json()
print("Le nom est :", {data["name"]})
print(f"L'email est : {data['email']}")
print(f"La ville est : {data['address']['city']}")


# %% 3 - La fonction get_user(user_id) qui retourne le dictionnaire d'un utilisateur en f de son id
def get_user(user_id):
    reponse = requests.get(f"{BASE_URL}/users/{user_id}")
    data = reponse.json()
    return data
user_2 = get_user(2)

print("L'utilisateur 2 est ---------------------------------", user_2)

# %% 4 - Récuperation de la liste complète des utilisateurs et affichage dans un format precis
def get_and_print_users():
    reponse = requests.get(f"{BASE_URL}/users")
    data = reponse.json()
    for user in data:
        print(f"[{user['id']}] {user['name']} - {user['company']['name']}")

get_and_print_users()

# %% =====================================================================
# EXERCICE 2 : Paramètres de requête et filtrage
# ========================================================================

# %% 1- Affichage de l'URL
 
reponse = requests.get(f"{BASE_URL}/todos", params={"userId": 3, "completed": "true"})
print("L'URL de la requete est :", reponse.url)

# %% 2- Récuperation de toutes les taches de l'utilisateur n5 et affichage des nombre de taches terminées et non terminées

def getTodos(userId):
    tasks = requests.get(f"{BASE_URL}/todos", params = {"userId" : userId})
    data = tasks.json()
    completedTasks = [i for i in data if i["completed"] == True]
    unCompletedTasks = [i for i in data if i["completed"] == False]
    return {
        "total" : len(data),
        "completed" : len(completedTasks),
        "uncompleted" : len(unCompletedTasks)
    }
    
results = getTodos(5)
print("Completé :", results["completed"])
print("Incompleté :", results["uncompleted"])


# %% 3 - Calcul pour chacun des 10 utilisateurs le pourcentage de taches terminées
# 3-a) 10 appels

def get_pourcentageTask():
    for i in range(10):
        tasks = getTodos(i+1)
        print(f"le pourcentage de tache terminé par l'utilisateur {i} est", tasks["completed"]/tasks["total"])
print("-----------------------------3a-------------------------------")
get_pourcentageTask()
print("-----------------------------3b-------------------------------")
# 3-b) 1 seul appel

def getTodosByOnce():
    results = requests.get(f"{BASE_URL}/todos")
    data = results.json()
    for i in range(10):
        total = 0
        completed = 0
        for elt in data:
            if elt["userId"] == i+1:
                total = total+1
                if elt["completed"] == True:
                    completed = completed+1
        print(f"Le pourcentage de tache terminé par l'utilisateur {i} = {completed/total}")
getTodosByOnce()

# %% 4 - Comparaison du temps de traitement entre les deux méthodes : 


print("-------------------------------------- Comparaison entre les deux méthodes--------------------")

debut_a = time.perf_counter()
get_pourcentageTask()
duree_a = time.perf_counter() - debut_a

debut_b = time.perf_counter()
getTodosByOnce()
duree_b = time.perf_counter() - debut_b

print("Temps méthode a : ", duree_a)
print("Temps méthode b : ", duree_b)
## Après la vérification des temps la méthode a prend plus de temps que la méthode b car il fait 10 requetes ce qui consomme plus de temps

# %% 5 - Utilisation des paramètres _limit et _page pour afficher les aticles 11 à 20 (page 2)

parametres = {
    "_page": 2,
    "_limit": 10,
}

reponse = requests.get(f"{BASE_URL}/posts", params=parametres)

if reponse.status_code == 200:
    articles = reponse.json()
    for article in articles:
        print(f"ID {article['id']} : {article['title']}")
else:
    print(f"Erreur : {reponse.status_code}")


# %% =====================================================================
# Exercice 3 : Combinaison de plusieurs ressources
# ========================================================================
# %% 1 - Une fonction afficher_article(postId) qui affiche le titre de l'article, le nom de son auteur et le nombre de commentaires
def afficher_article(postId):
    reponse1 = requests.get(f"{BASE_URL}/posts/{postId}")
    if reponse1.status_code == 200:
        posts = reponse1.json()
        reponse2 = requests.get(f"{BASE_URL}/posts/{postId}/comments")
        if reponse2.status_code == 200:
            comments = reponse2.json()
        reponse3 = requests.get(f"{BASE_URL}/users/{posts['userId']}")
        if reponse3.status_code == 200:
            user = reponse3.json()
        #print(f"Titre : {posts['title']} Auteur : {user['name']} Nbre de commentaires : {len(comments)}")
    return {
        "post" : posts,
        "nbre_comments" : comments,
        "user" : user
    }
print(f"----- ------ Affichage de l'article 12 ------------------------------------------ ")
afficher_article(12)

# %% 2 - L'utilisateur dont les articles ont reçu le plus de commentaires au total.
def HighestComments():
    # Première étape : recenser tous les utilisateurs
    reponse1 = requests.get(f"{BASE_URL}/users")
    if reponse1.status_code != 200:
        return None
    users = reponse1.json()

    # Deuxième et troisième étapes : recenser les articles et compter les commentaires
    ids_with_posts = []
    for user in users:
        user_id = user["id"]
        posts = requests.get(f"{BASE_URL}/users/{user_id}/posts").json()
        post_ids = [p["id"] for p in posts]

        # Utilisation de votre fonction afficher_article() pour compter les commentaires
        total_commentaires = sum(
            len(afficher_article(post_id)["nbre_comments"])
            for post_id in post_ids
        )

        ids_with_posts.append({
            "id": user_id,
            "name": user["name"],
            "posts": post_ids,
            "commentaires": total_commentaires,
        })

    # Trouver l'utilisateur ayant le maximum de commentaires
    meilleur_utilisateur = max(ids_with_posts, key=lambda u: u["commentaires"])
    print(
        f"Utilisateur avec le plus de commentaires : {meilleur_utilisateur['name']} "
        f"({meilleur_utilisateur['commentaires']} commentaires)"
    )
    return meilleur_utilisateur


HighestComments()

# %% 4-

def domaines_commentateurs(user_id):
    # 1. Récupérer les articles de l'utilisateur
    posts = requests.get(f"{BASE_URL}/users/{user_id}/posts").json()
    
    # 2. Utiliser un ensemble (set) pour éviter automatiquement les doublons
    domaines = set()
    
    for post in posts:
        comments = requests.get(f"{BASE_URL}/posts/{post['id']}/comments").json()
        for comment in comments:
            # Récupérer la partie après le '@'
            domaine = comment["email"].split("@")[1]
            domaines.add(domaine)
            
    # 3. Trier par ordre alphabétique (sorted renvoie une liste)
    return sorted(domaines)

resultat = domaines_commentateurs(1)
print("Les domaines des commentateurs pour les articeles de l'utilisateur 1 sont ----------------------")
print(resultat)

# %% =====================================================================
# Exercice 4 : Créer, modifier, supprimer
# ========================================================================

#%% 1- Création d'un article post

nouvel_article = {"title": "IA", "body": "L'intelligence artificielle", "userId": 1}
reponse = requests.post(f"{BASE_URL}/posts", json=nouvel_article)

print("Code de retour :", reponse.status_code)
print("ID attribué :", reponse.json()["id"])

# code de retour 201 ce qui signifie que la ressource a été bien creé et le code 200 veut dire que l'operation(POST, DELETE, PUT, GET) a été effectué avec succès

# %% 2- REMPLACER L'ARTICLE AVEC PUT ET PATCH et COMPARAISON 
rep_put = requests.put(f"{BASE_URL}/posts/1", json={"title": "Nouveau titre PUT", "body": "remplacer"})
print("PUT :", rep_put.json())

# 2. PATCH en n'envoyant que le titre
rep_patch = requests.patch(f"{BASE_URL}/posts/1", json={"title": "Nouveau titre PATCH"})
print("PATCH :", rep_patch.json())


#%% 4- Suppression de l'id 1
reponse = requests.delete(f"{BASE_URL}/posts/1")
print("Code de retour :", reponse.status_code)
print("Corps de la réponse :", reponse.json())

# 4 & 5 dans blog.py

# %% =====================================================================
# Exercice 5 : Gestion des erreurs
# ========================================================================

# %% 1- Appel de /users/999 
reponse = requests.get(f"{BASE_URL}/users/999", timeout=2)
print(f"Code de retour : {reponse.status_code}")
print(f"Contenue de response.json() : {reponse.json()}")

# %% 2- Modification de get_user de l'exo 1
def get_user(user_id):
    try:
        reponse = requests.get(f"{BASE_URL}/users/{user_id}", timeout=2)
        reponse.raise_for_status()  
        return reponse.json()      
    except requests.exceptions.HTTPError:
        print(f"Erreur : l'utilisateur {user_id} est introuvable.")
        return None  
    except requests.exceptions.Timeout:
        print("Le delai d'attente est depassé")  
        return None

    #%% 3- Simulation d'une panne réseau et interception de l'erreur
def simulation():
    URL = "https://jsonplaceholder.invalid"
    try:
        reponse = requests.get(URL, timeout = 2)
        reponse.raise_for_status()
    except requests.exceptions.ConnectionError as e:
        print("Erreur de connexion: Impossible d'établir une connexion réseau")
        print(f"Détails : {e}")
    except requests.exceptions.Timeout:
        print("Delai d'attente expiré")

simulation()

#%% 4 - Ajout d'un délai maximal (timeout=2) et interception d'exception de timeout à  toutes le fonctions précedentes(déjà fait voir les fonctions)
 
 #%% 5- Une fonction appel_api(url, tentatives=3) qui ressaie en cas d'erreur réseaux ou de code 5xx, avec une attente croissante entre les essais (1s, 2s, 4s) 
import requests
import time

def appel_api(url, tentatives=3):

    for tentative in range(tentatives):

        try:
            print(f"Tentative {tentative + 1}/{tentatives}")

            response = requests.get(url, timeout=2)

            # Ne pas réessayer si la ressource est introuvable
            if response.status_code == 404:
                print("Erreur 404 : ressource introuvable.")
                return None

            # Déclencher une exception pour les codes HTTP 4xx et 5xx
            response.raise_for_status()

            # Si tout se passe bien
            return response.json()

        except requests.exceptions.Timeout:
            print("Timeout : le serveur met trop de temps à répondre.")

        except requests.exceptions.ConnectionError:
            print("Erreur réseau : connexion impossible.")

        except requests.exceptions.HTTPError as e:

            # Réessayer uniquement pour les erreurs 5xx
            if response.status_code >= 500:
                print(f"Erreur serveur {response.status_code}.")
            else:
                print(f"Erreur HTTP : {e}")
                return None

        # Attente croissante avant la prochaine tentative
        if tentative < tentatives - 1:
            attente = 2 ** tentative
            print(f"Nouvelle tentative dans {attente} seconde(s)...")
            time.sleep(attente)

    print("Échec : nombre maximal de tentatives atteint.")
    return None