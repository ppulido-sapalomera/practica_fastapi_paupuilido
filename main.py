# API REST amb les dades dels passatgers del Titanic, feta amb FastAPI.
# Per arrencar el servidor: uvicorn main:app --reload

import json
from pathlib import Path
from typing import Literal, Optional

import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

# Creem l'aplicació (el títol surt a la documentació de /docs)
app = FastAPI(title="API del Titanic")


# --- Càrrega de dades ----------------------------------------------------
# Les dades es llegeixen del CSV en arrencar i es guarden en memòria:
# els canvis (POST i DELETE) es perden quan es reinicia el servidor

COLUMNES = ["pclass", "survived", "name", "sex", "age", "sibsp", "parch", "fare", "embarked"]


def carregar_dades():
    df = pd.read_csv(Path(__file__).parent / "titanic3.csv", usecols=COLUMNES)
    # El CSV no té identificador, així que n'afegim un
    df.insert(0, "id", range(1, len(df) + 1))
    # Passant per JSON els valors buits (NaN) es converteixen en None
    return json.loads(df.to_json(orient="records"))


elements = carregar_dades()


# --- Esquema Pydantic ----------------------------------------------------
# Valida les dades que arriben en crear un passatger; si no són correctes,
# FastAPI respon automàticament amb un error 422

class Passatger(BaseModel):
    pclass: int = Field(ge=1, le=3, description="Classe: 1, 2 o 3")
    survived: int = Field(ge=0, le=1, description="0 = no, 1 = sí")
    name: str = Field(min_length=1)
    sex: Literal["male", "female"]
    age: Optional[float] = Field(default=None, ge=0, le=120)
    sibsp: int = Field(default=0, ge=0, description="Germans i parella a bord")
    parch: int = Field(default=0, ge=0, description="Pares i fills a bord")
    fare: Optional[float] = Field(default=None, ge=0, description="Preu del bitllet")
    embarked: Optional[Literal["C", "Q", "S"]] = None


# Busca un passatger pel seu id; si no existeix, retorna un error 404
def buscar_per_id(element_id: int):
    for element in elements:
        if element["id"] == element_id:
            return element
    raise HTTPException(status_code=404, detail="Element no trobat")


# --- Endpoints -------------------------------------------------------------

# Informació general
@app.get("/")
def inici():
    return {
        "missatge": "Benvingut a l'API del Titanic",
        "total_registres": len(elements),
        "documentacio": "/docs",
    }


# Llista els passatgers amb cerca per nom, filtres i paginació
@app.get("/elements")
def llistar_elements(
    nom: Optional[str] = Query(None, description="Text a cercar dins del nom"),
    sex: Optional[Literal["male", "female"]] = None,
    pclass: Optional[int] = Query(None, ge=1, le=3),
    survived: Optional[int] = Query(None, ge=0, le=1),
    skip: int = Query(0, ge=0, description="Registres a saltar"),
    limit: int = Query(10, ge=1, le=100, description="Màxim de registres per pàgina"),
):
    resultat = elements
    # La cerca no distingeix majúscules i minúscules
    if nom:
        resultat = [e for e in resultat if nom.lower() in e["name"].lower()]
    if sex:
        resultat = [e for e in resultat if e["sex"] == sex]
    if pclass is not None:
        resultat = [e for e in resultat if e["pclass"] == pclass]
    # Es compara amb None perquè 0 també és un valor vàlid
    if survived is not None:
        resultat = [e for e in resultat if e["survived"] == survived]
    # Paginació: saltem 'skip' registres i en retornem com a màxim 'limit'
    return resultat[skip : skip + limit]


# Detall d'un passatger
@app.get("/elements/{element_id}")
def obtenir_element(element_id: int):
    return buscar_per_id(element_id)


# Crea un passatger nou (codi 201 = creat)
@app.post("/elements", status_code=201)
def crear_element(passatger: Passatger):
    # El nou id és el més gran que hi ha més 1
    nou_id = max((e["id"] for e in elements), default=0) + 1
    nou_element = {"id": nou_id, **passatger.model_dump()}
    elements.append(nou_element)
    return nou_element


# Elimina un passatger
@app.delete("/elements/{element_id}")
def eliminar_element(element_id: int):
    elements.remove(buscar_per_id(element_id))
    return {"missatge": f"Element {element_id} eliminat"}
