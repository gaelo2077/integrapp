from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
import sympy as sp

app = FastAPI(title="Solucionador de Integrales Definidas")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

x = sp.Symbol('x')

class IntegralRequest(BaseModel):
    funcion: str
    limite_inferior: str
    limite_superior: str
    calcular_volumen: bool = False

@app.get("/")
def root():
    return FileResponse("index.html")

@app.post("/resolver")
def resolver_integral(req: IntegralRequest):
    try:
        # Parsear la función
        f = sp.sympify(req.funcion, locals={"x": x, "e": sp.E, "pi": sp.pi})
        a = sp.sympify(req.limite_inferior, locals={"pi": sp.pi})
        b = sp.sympify(req.limite_superior, locals={"pi": sp.pi})

        # Integral definida
        integral = sp.integrate(f, (x, a, b))
        integral_simplificada = sp.simplify(integral)
        valor_numerico = float(integral_simplificada.evalf())

        # Antiderivada
        antiderivada = sp.integrate(f, x)

        # Resultado en LaTeX
        latex_integral = sp.latex(sp.Integral(f, (x, a, b)))
        latex_resultado = sp.latex(integral_simplificada)
        latex_antiderivada = sp.latex(antiderivada)

        resultado = {
            "exito": True,
            "funcion_latex": sp.latex(f),
            "integral_latex": latex_integral,
            "antiderivada_latex": latex_antiderivada,
            "resultado_exacto": latex_resultado,
            "resultado_numerico": round(valor_numerico, 6),
            "volumen": None
        }

        # Volumen de sólido de revolución
        if req.calcular_volumen:
            vol_expr = sp.pi * sp.integrate(f**2, (x, a, b))
            vol_simplificado = sp.simplify(vol_expr)
            resultado["volumen"] = {
                "exacto_latex": sp.latex(vol_simplificado),
                "numerico": round(float(vol_simplificado.evalf()), 6)
            }

        return resultado

    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Error al procesar: {str(e)}")

@app.get("/ejemplos")
def obtener_ejemplos():
    return [
        {"nombre": "Parábola simple",       "funcion": "x**2",        "a": "0", "b": "2"},
        {"nombre": "Función lineal",         "funcion": "x",           "a": "0", "b": "3"},
        {"nombre": "Función seno",           "funcion": "sin(x)",      "a": "0", "b": "pi"},
        {"nombre": "Exponencial",            "funcion": "exp(x)",      "a": "0", "b": "1"},
        {"nombre": "Función cuadrática",     "funcion": "x**2 + 2*x",  "a": "1", "b": "4"},
        {"nombre": "Raíz cuadrada",          "funcion": "sqrt(x)",     "a": "0", "b": "4"},
        {"nombre": "Polinomio cúbico",       "funcion": "x**3 - x",    "a": "0", "b": "2"},
    ]