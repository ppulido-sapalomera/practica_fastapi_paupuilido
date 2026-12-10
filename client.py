import requests
import pandas as pd
import matplotlib.pyplot as plt

BASE_URL = "http://127.0.0.1:8000"


def descargar_productos(limit: int = 5):
    """Descarga todos los productos pidiendo páginas hasta que no queden más."""
    productos = []
    skip = 0
    while True:
        respuesta = requests.get(
            f"{BASE_URL}/productos",
            params={"skip": skip, "limit": limit},
            timeout=10,
        )
        respuesta.raise_for_status()
        pagina = respuesta.json()
        productos.extend(pagina)
        print(f"Página descargada: {len(pagina)} productos")

        # Una página incompleta indica que era la última
        if len(pagina) < limit:
            return productos
        skip += limit


def analizar(df: pd.DataFrame):
    df = df.dropna()

    # Agregación: precio medio y número de productos por categoría
    resumen = df.groupby("categoria").agg(
        num_productos=("id", "count"),
        precio_medio=("precio", "mean"),
    )
    print("\nResumen por categoría:")
    print(resumen)
    return resumen


def graficar(df: pd.DataFrame, resumen: pd.DataFrame):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

    # Gráfico 1: nº de productos por categoría (barras)
    resumen["num_productos"].plot(kind="bar", ax=ax1, color="steelblue", label="Nº de productos")
    ax1.legend()
    ax1.set_title("Número de productos por categoría")
    ax1.set_xlabel("Categoría")
    ax1.set_ylabel("Nº de productos")
    ax1.tick_params(axis="x", rotation=45)

    # Gráfico 2: distribución de precios (histograma)
    ax2.hist(df["precio"], bins=8, color="darkorange", edgecolor="black", label="Productos")
    ax2.legend()
    ax2.set_title("Distribución de precios")
    ax2.set_xlabel("Precio (€)")
    ax2.set_ylabel("Frecuencia")

    fig.tight_layout()
    fig.savefig("panel.png")
    print("\nPanel guardado como panel.png")


def probar_crud():
    nuevo_producto = {
        "nombre": "Producto de prueba",
        "categoria": "Pruebas",
        "precio": 9.99,
        "stock": 5,
    }

    respuesta = requests.post(f"{BASE_URL}/productos", json=nuevo_producto, timeout=10)
    respuesta.raise_for_status()
    print("\nPOST ->", respuesta.status_code, respuesta.json())

    creado_id = respuesta.json()["id"]
    respuesta = requests.delete(f"{BASE_URL}/productos/{creado_id}", timeout=10)
    respuesta.raise_for_status()
    print("DELETE ->", respuesta.status_code, respuesta.json())


def main():
    try:
        datos = descargar_productos()
        df = pd.DataFrame(datos)
        print(df)

        resumen = analizar(df)
        graficar(df, resumen)
        probar_crud()
    except requests.ConnectionError:
        print(f"Error: no se puede conectar con {BASE_URL}. ¿Está arrancado el servidor?")
    except requests.RequestException as error:
        print(f"Error en la petición: {error}")


if __name__ == "__main__":
    main()
