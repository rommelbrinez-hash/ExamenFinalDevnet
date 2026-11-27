import os
import requests

URL_GEO = "https://graphhopper.com/api/1/geocode"
URL_RUTA = "https://graphhopper.com/api/1/route"
KEY = os.environ.get("GRAPHHOPPER_KEY")

TRANSPORTES = {
    "1": ("car", "Auto"),
    "2": ("bike", "Bicicleta"),
    "3": ("foot", "A pie"),
}


def geocodificar(ciudad):
    params = {"q": ciudad, "limit": 5, "locale": "es", "key": KEY}
    r = requests.get(URL_GEO, params=params)
    if r.status_code != 200:
        print(f"Error de geocodificación ({r.status_code}): {r.json().get('message')}")
        return None
    hits = r.json().get("hits", [])
    if not hits:
        print(f"No se encontró la ciudad: {ciudad}")
        return None
    # Preferir un resultado que sea ciudad o pueblo (no provincia ni región)
    h = hits[0]
    for hit in hits:
        if hit.get("osm_value") in ("city", "town", "village"):
            h = hit
            break
    return h["point"]["lat"], h["point"]["lng"], h.get("name", ciudad), h.get("country", "")


def formato_duracion(ms):
    seg = int(ms / 1000)
    return f"{seg // 3600:02d}:{(seg % 3600) // 60:02d}:{seg % 60:02d}"


def main():
    if not KEY:
        print("Falta la API key. Ejecute: read -s -p 'API key: ' GRAPHHOPPER_KEY; export GRAPHHOPPER_KEY")
        return

    while True:
        print("\n=== Ruta Chile - Argentina (Graphhopper) ===")
        print("Escriba v para salir en cualquier momento.")
        origen = input("Ciudad de Origen (ej: Santiago, Chile): ").strip()
        if origen.lower() == "v":
            break
        destino = input("Ciudad de Destino (ej: Mendoza, Argentina): ").strip()
        if destino.lower() == "v":
            break

        print("\nMedio de transporte:")
        for k, (_, nombre) in TRANSPORTES.items():
            print(f"  {k}. {nombre}")
        opcion = input("Elija una opción (1-3): ").strip()
        if opcion.lower() == "v":
            break
        if opcion not in TRANSPORTES:
            print("Opción no válida, se usará Auto.")
            opcion = "1"
        vehiculo, nombre_veh = TRANSPORTES[opcion]

        o = geocodificar(origen)
        d = geocodificar(destino)
        if not o or not d:
            continue

        params = [
            ("point", f"{o[0]},{o[1]}"),
            ("point", f"{d[0]},{d[1]}"),
            ("vehicle", vehiculo),
            ("locale", "es"),
            ("instructions", "true"),
            ("key", KEY),
        ]
        r = requests.get(URL_RUTA, params=params)
        datos = r.json()
        if r.status_code != 200:
            print(f"Error al calcular la ruta ({r.status_code}): {datos.get('message')}")
            continue

        ruta = datos["paths"][0]
        km = ruta["distance"] / 1000
        millas = km / 1.609344

        print("\n" + "=" * 60)
        print(f"Desde: {o[2]}, {o[3]}")
        print(f"Hasta: {d[2]}, {d[3]}")
        print(f"Transporte: {nombre_veh}")
        print(f"Distancia: {km:.1f} km / {millas:.1f} millas")
        print(f"Duración del viaje: {formato_duracion(ruta['time'])} (hh:mm:ss)")
        print("=" * 60)
        print("Narrativa del viaje:")
        for paso in ruta["instructions"]:
            print(f"  - {paso['text']} ({paso['distance'] / 1000:.1f} km)")
        print("=" * 60)


main()


