# Client de l'API: descarrega tots els passatgers, els analitza, fa gràfics
# i prova de crear i eliminar un registre.
# Cal tenir el servidor arrencat abans d'executar-lo.

import matplotlib.pyplot as plt
import pandas as pd
import requests

# Adreça on s'executa l'API
BASE_URL = "http://127.0.0.1:8000"


def descarregar_elements(limit: int = 100):
    """Descarrega tots els registres demanant pàgines fins que no en quedin més."""
    elements = []
    skip = 0
    while True:
        resposta = requests.get(
            f"{BASE_URL}/elements",
            params={"skip": skip, "limit": limit},
            timeout=10,
        )
        # Llança una excepció si el servidor retorna un error
        resposta.raise_for_status()
        pagina = resposta.json()
        elements.extend(pagina)

        # Una pàgina incompleta indica que era l'última
        if len(pagina) < limit:
            return elements
        skip += limit


def analitzar(df: pd.DataFrame):
    # Eliminem les files sense edat o sense preu del bitllet
    df_net = df.dropna(subset=["age", "fare"])
    print(f"\nRegistres després de netejar els nuls: {len(df_net)}")

    # Agregació: nombre de passatgers, supervivència i preu mitjà
    resum = df_net.groupby(["pclass", "sex"]).agg(
        passatgers=("id", "count"),
        supervivencia=("survived", "mean"),
        preu_mitja=("fare", "mean"),
    )
    print("\nResum per classe i sexe:")
    print(resum.round(2))
    return df_net, resum


def graficar(df: pd.DataFrame, resum: pd.DataFrame):
    # Una figura amb dos gràfics, un al costat de l'altre
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Gràfic 1: barres agrupades amb el percentatge de supervivents
    taula = resum["supervivencia"].unstack() * 100
    taula = taula.rename(columns={"female": "Dones", "male": "Homes"})
    taula.plot(kind="bar", ax=ax1, rot=0)
    ax1.set_title("Supervivència per classe i sexe")
    ax1.set_xlabel("Classe")
    ax1.set_ylabel("Supervivents (%)")
    ax1.legend(title="Sexe")

    # Gràfic 2: histograma de les edats
    ax2.hist(df["age"], bins=16, color="darkorange", edgecolor="black", label="Passatgers")
    ax2.set_title("Distribució d'edats")
    ax2.set_xlabel("Edat (anys)")
    ax2.set_ylabel("Nombre de passatgers")
    ax2.legend()

    # Ajustem els marges i desem el panell com a imatge
    fig.tight_layout()
    fig.savefig("panel.png")
    print("\nPanell desat com a panel.png")


def provar_crud():
    # Creem un registre de prova (POST) i després l'eliminem (DELETE)
    nou_passatger = {
        "pclass": 3,
        "survived": 1,
        "name": "Passatger de prova",
        "sex": "female",
        "age": 30,
        "fare": 10.5,
        "embarked": "S",
    }

    resposta = requests.post(f"{BASE_URL}/elements", json=nou_passatger, timeout=10)
    resposta.raise_for_status()
    print("\nPOST ->", resposta.status_code, resposta.json())

    creat_id = resposta.json()["id"]
    resposta = requests.delete(f"{BASE_URL}/elements/{creat_id}", timeout=10)
    resposta.raise_for_status()
    print("DELETE ->", resposta.status_code, resposta.json())


def main():
    # Capturem els errors de connexió i de petició per mostrar un missatge clar
    try:
        dades = descarregar_elements()
        df = pd.DataFrame(dades)
        print(f"Registres descarregats: {len(df)}")

        df_net, resum = analitzar(df)
        graficar(df_net, resum)
        provar_crud()
    except requests.ConnectionError:
        print(f"Error: no es pot connectar amb {BASE_URL}. El servidor està arrencat?")
    except requests.RequestException as error:
        print(f"Error en la petició: {error}")


if __name__ == "__main__":
    main()
