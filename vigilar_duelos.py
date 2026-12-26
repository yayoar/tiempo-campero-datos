"""25/12/2026 (pedido de Yayo: "eso no puede volver a pasar"). Controla que las comparaciones se sigan actualizando.
El duelo provincial estuvo parado del 13 al 25/12 porque el radar cambió de tamaño y el error quedaba escondido.
Si algún duelo no suma días nuevos, este paso falla: la corrida queda en rojo en GitHub y GitHub le manda un mail al
dueño del repositorio. También deja datos/duelo/ALERTA.md con el detalle. Si todo está bien, borra la alerta."""
import csv, datetime as dt, os, sys

AR = dt.timezone(dt.timedelta(hours=-3))
DUELO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "datos", "duelo")
# Archivo de registro y cuántos días de atraso se toleran en el último día medido (el duelo mide el día anterior
# con datos completos; 3 días deja margen para un corte corto del radar o de las estaciones).
CONTROLES = [("Duelo provincial (total_registro.csv)", "total_registro.csv", 3),
             ("Duelo por estación del Valle (estaciones/diario.csv)", os.path.join("estaciones", "diario.csv"), 3)]

def ultimo_dia(ruta):
    with open(ruta, encoding="utf8") as f:
        r = csv.reader(f); cab = next(r); i = next((k for k, c in enumerate(cab) if c in ("dia", "fecha")), 0)
        return max(dt.date.fromisoformat(x[i][:10]) for x in r if x and x[i][:4].isdigit())

def main():
    hoy = dt.datetime.now(AR).date(); problemas = []
    for nombre, rel, tolera in CONTROLES:
        ruta = os.path.join(DUELO, rel)
        try:
            u = ultimo_dia(ruta); atraso = (hoy - u).days
            print(f"{nombre}: último día medido {u} ({atraso} días)")
            if atraso > tolera: problemas.append(f"- {nombre}: el último día medido es el {u:%d/%m/%Y}, hace {atraso} días.")
        except Exception as e:
            problemas.append(f"- {nombre}: no se pudo leer ({e}).")
    alerta = os.path.join(DUELO, "ALERTA.md")
    if problemas:
        open(alerta, "w", encoding="utf8").write(
            f"# Atención: una comparación dejó de actualizarse ({dt.datetime.now(AR):%d/%m/%Y %H:%M})\n\n"
            + "\n".join(problemas) + "\n\nMirar el registro de la corrida del Colector en GitHub (Actions): ahí está el error.\n")
        print("\n".join(problemas)); sys.exit(1)
    if os.path.exists(alerta): os.remove(alerta)

if __name__ == "__main__":
    main()
