import api

import csv
import json

from collections import defaultdict
from pathlib import Path

def recuperer_donnees():

    users = api.get_json("/users")
    posts = api.get_json("/posts")
    comments = api.get_json("/comments")
    todos = api.get_json("/todos")
    albums = api.get_json("/albums")

    return users, posts, comments, todos, albums


def calculer_statistiques(users, posts, comments, todos, albums):

    # Dictionnaires pour stocker les statistiques
    nb_articles = defaultdict(int)
    nb_commentaires = defaultdict(int)
    nb_taches = defaultdict(int)
    nb_taches_terminees = defaultdict(int)
    nb_albums = defaultdict(int)

    # 1. Compter les articles par utilisateur
    for post in posts:
        nb_articles[post["userId"]] += 1

    # 2. Associer chaque article à son utilisateur
    proprietaires_articles = {
        post["id"]: post["userId"]
        for post in posts
    }

    # 3. Compter les commentaires reçus par utilisateur
    for comment in comments:
        post_id = comment["postId"]

        user_id = proprietaires_articles.get(post_id)

        if user_id is not None:
            nb_commentaires[user_id] += 1

    # 4. Compter les tâches et les tâches terminées
    for todo in todos:
        user_id = todo["userId"]

        nb_taches[user_id] += 1

        if todo["completed"]:
            nb_taches_terminees[user_id] += 1

    # 5. Compter les albums par utilisateur
    for album in albums:
        nb_albums[album["userId"]] += 1

    # 6. Construire le rapport final
    rapport = []

    for user in users:

        user_id = user["id"]

        total_taches = nb_taches[user_id]
        taches_terminees = nb_taches_terminees[user_id]

        # Calcul du taux de tâches terminées
        taux = (
            (taches_terminees / total_taches) * 100
            if total_taches > 0
            else 0
        )

        rapport.append({
            "id": user_id,
            "nom": user["name"],
            "ville": user["address"]["city"],
            "articles": nb_articles[user_id],
            "commentaires_recus": nb_commentaires[user_id],
            "taches": total_taches,
            "taux_termine": round(taux, 1),
            "albums": nb_albums[user_id]
        })

    # Trier par nombre de commentaires reçus décroissant
    rapport.sort(
        key=lambda utilisateur: utilisateur["commentaires_recus"],
        reverse=True
    )

    return rapport


def exporter_csv(rapport, dossier):

    chemin = dossier / "rapport.csv"

    colonnes = [
        "id",
        "nom",
        "ville",
        "articles",
        "commentaires_recus",
        "taches",
        "taux_termine",
        "albums"
    ]

    with open(chemin, "w", newline="", encoding="utf-8") as fichier:

        writer = csv.DictWriter(
            fichier,
            fieldnames=colonnes
        )

        writer.writeheader()
        writer.writerows(rapport)

    print(f"Rapport CSV généré : {chemin}")


def exporter_json(rapport, dossier):

    chemin = dossier / "rapport.json"

    with open(chemin, "w", encoding="utf-8") as fichier:

        json.dump(
            rapport,
            fichier,
            indent=4,
            ensure_ascii=False
        )

    print(f"Rapport JSON généré : {chemin}")


def afficher_resume(rapport):

    if not rapport:
        print("Aucun utilisateur à afficher.")
        return

    # Utilisateur ayant le plus d'activité propre
    utilisateur_actif = max(
        rapport,
        key=lambda u: u["articles"] + u["taches"] + u["albums"]
    )

    # Moyenne des taux individuels
    moyenne_taux = sum(
        user["taux_termine"] for user in rapport
    ) / len(rapport)

    print("\n========== RAPPORT D'ACTIVITÉ ==========")

    print(
        f"Utilisateur le plus actif : "
        f"{utilisateur_actif['nom']}"
    )

    print(
        f"Nombre d'articles : {utilisateur_actif['articles']}"
    )

    print(
        f"Moyenne des tâches terminées : {moyenne_taux:.1f}%"
    )

    print(
        f"Nombre total de requêtes HTTP : "
        f"{api.get_nombre_requetes()}"
    )

    print("========================================")


def main():

    # Créer le dossier de sortie
    dossier = Path(__file__).parent / "rapport"
    dossier.mkdir(exist_ok=True)

    try:
        print("Récupération des données depuis JSONPlaceholder...")

        # 1. Récupération des cinq ressources
        users, posts, comments, todos, albums = recuperer_donnees()

        # 2. Calcul des statistiques
        rapport = calculer_statistiques(
            users,
            posts,
            comments,
            todos,
            albums
        )

        # 3. Export CSV
        exporter_csv(rapport, dossier)

        # 4. Export JSON
        exporter_json(rapport, dossier)

        # 5. Résumé final
        afficher_resume(rapport)

        print("\nRapport généré avec succès !")

    except api.APIError as e:
        print(f"\nImpossible de générer le rapport : {e}")
        print("Vérifiez votre connexion Internet et réessayez.")


if __name__ == "__main__":
    main()

