from fastapi import FastAPI, Form, Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from database import get_connection

app = FastAPI(title="Punto de Venta Playeras")
templates = Jinja2Templates(directory="templates")


@app.get("/")
def inicio(request: Request, editar: int | None = None):
    playera_editar = None

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, tipo, material, color, talla, precio, cantidad FROM playeras ORDER BY id DESC;"
            )
            playeras = cur.fetchall()

            if editar is not None:
                cur.execute(
                    "SELECT id, tipo, material, color, talla, precio, cantidad FROM playeras WHERE id = %s;",
                    (editar,),
                )
                playera_editar = cur.fetchone()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "playeras": playeras,
            "playera_editar": playera_editar,
        },
    )


@app.post("/playeras")
def agregar_playera(
    tipo: str = Form(...),
    material: str = Form(...),
    color: str = Form(...),
    talla: str = Form(...),
    precio: float = Form(...),
    cantidad: int = Form(...),
):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                INSERT INTO playeras (tipo, material, color, talla, precio, cantidad)
                VALUES (%s, %s, %s, %s, %s, %s);
                """,
                (tipo.strip(), material.strip(), color.strip(), talla.strip(), precio, cantidad),
            )
        conn.commit()
    return RedirectResponse(url="/", status_code=303)


@app.post("/playeras/{playera_id}/editar")
def editar_playera(
    playera_id: int,
    tipo: str = Form(...),
    material: str = Form(...),
    color: str = Form(...),
    talla: str = Form(...),
    precio: float = Form(...),
    cantidad: int = Form(...),
):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                UPDATE playeras
                SET tipo = %s, material = %s, color = %s, talla = %s, precio = %s, cantidad = %s
                WHERE id = %s;
                """,
                (tipo.strip(), material.strip(), color.strip(), talla.strip(), precio, cantidad, playera_id),
            )
        conn.commit()
    return RedirectResponse(url="/", status_code=303)


@app.post("/playeras/{playera_id}/eliminar")
def eliminar_playera(playera_id: int):
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute("DELETE FROM playeras WHERE id = %s;", (playera_id,))
        conn.commit()
    return RedirectResponse(url="/", status_code=303)