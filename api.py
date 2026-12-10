
import requests

BASE_URL = "https://jsonplaceholder.typicode.com"
TIMEOUT = 2

# Compteur global des requêtes HTTP
nombre_requetes = 0


class APIError(Exception):
    """Exception personnalisée pour les erreurs de l'API."""
    pass


def get_json(endpoint):
    """
    Effectue une requête GET et retourne les données JSON.
    Une seule tentative par route pour respecter la contrainte
    du nombre maximal de requêtes du mini-projet.
    """
    global nombre_requetes

    url = f"{BASE_URL}/{endpoint.lstrip('/')}"

    try:
        nombre_requetes += 1

        response = requests.get(url, timeout=TIMEOUT)
        response.raise_for_status()

        return response.json()

    except requests.exceptions.Timeout as e:
        raise APIError(
            f"Délai d'attente dépassé pour {url}"
        ) from e

    except requests.exceptions.ConnectionError as e:
        raise APIError(
            f"Impossible de joindre le serveur : {url}"
        ) from e

    except requests.exceptions.HTTPError as e:
        raise APIError(
            f"Erreur HTTP {response.status_code} pour {url}"
        ) from e

    except ValueError as e:
        raise APIError(
            f"Réponse JSON invalide pour {url}"
        ) from e


def get_nombre_requetes():
    """Retourne le nombre total de requêtes HTTP effectuées."""
    return nombre_requetes
