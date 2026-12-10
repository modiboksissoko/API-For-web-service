import sys
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
headers = {
    "Content-Type": "application/json; charset=UTF-8"
}

def lire(post_id):
    rep = requests.get(f"{BASE_URL}/posts/{post_id}")
    if rep.status_code == 200:
        article = rep.json()
        print(f"ID      : {article['id']}")
        print(f"Auteur  : User {article['userId']}")
        print(f"Titre   : {article['title']}")
        print(f"Contenu : {article['body']}")
    else:
        print(f"Erreur {rep.status_code} : article introuvable.")

def creer(titre, contenu):
    donnees = {"title": titre, "body": contenu, "userId": 1}
    rep = requests.post(BASE_URL, json=donnees, headers=headers)
    if rep.status_code == 201:
        article = rep.json()
        print(f"Article créé avec succès (Code {rep.status_code}) -> ID : {article['id']}")
    else:
        print(f"Erreur lors de la création : {rep.status_code}")

def modifier(post_id, nouveau_titre):
    rep = requests.patch(f"{BASE_URL}/{post_id}", json={"title": nouveau_titre})
    if rep.status_code == 200:
        article = rep.json()
        print(f"Article {post_id} modifié (Code {rep.status_code}) -> Nouveau titre : {article['title']}")
    else:
        print(f"Erreur lors de la modification : {rep.status_code}")

def supprimer(post_id):
    rep = requests.delete(f"{BASE_URL}/{post_id}")
    if rep.status_code == 200:
        print(f"Article {post_id} supprimé avec succès (Code {rep.status_code}). Réponse : {rep.json()}")
    else:
        print(f"Erreur lors de la suppression : {rep.status_code}")

def main():
    if len(sys.argv) < 2:
        print("Usage :")
        print('  python blog.py lire <id>')
        print('  python blog.py creer "<titre>" "<contenu>"')
        print('  python blog.py modifier <id> "<nouveau_titre>"')
        print('  python blog.py supprimer <id>')
        return

    commande = sys.argv[1].lower()

    if commande == "lire" and len(sys.argv) == 3:
        lire(sys.argv[2])
    elif commande == "creer" and len(sys.argv) == 4:
        creer(sys.argv[2], sys.argv[3])
    elif commande == "modifier" and len(sys.argv) == 4:
        modifier(sys.argv[2], sys.argv[3])
    elif commande == "supprimer" and len(sys.argv) == 3:
        supprimer(sys.argv[2])
    else:
        print("Commande invalide ou nombre d'arguments incorrect.")

if __name__ == "__main__":
    main()
