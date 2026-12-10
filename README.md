# API RESTful amb FastAPI i client d'anàlisi visual

Dades utilitzades: `titanic3.csv`.

## Instal·lació

```
pip install -r requirements.txt
```

## Execució

1. Arrencar el servidor: `uvicorn main:app --reload`
2. En un altre terminal, executar el client: `python client.py`

La documentació de l'API és a http://127.0.0.1:8000/docs i el client desa els gràfics a `panel.png`.

## Endpoints

| Mètode | Ruta | Què fa |
|---|---|---|
| GET | `/` | Informació general |
| GET | `/elements` | Llista amb cerca (`nom`), filtres (`sex`, `pclass`, `survived`) i paginació (`skip`, `limit`) |
| GET | `/elements/{id}` | Detall d'un passatger |
| POST | `/elements` | Crea un passatger |
| DELETE | `/elements/{id}` | Elimina un passatger |
