"""Prueba: toma 5 fotos de la tienda que no tienen fondo blanco, les quita el fondo
con rembg y genera una comparacion antes/despues. No cambia nada en la tienda."""
import io, json, os, urllib.request
from PIL import Image, ImageDraw
from rembg import new_session, remove

BASE = "https://tecintek.com/tienda/"
CUANTAS = int(os.environ.get("CUANTAS", "5"))


def bajar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 TecintekFotos"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def fondo_es_blanco(img):
    w, h = img.size
    borde = [img.getpixel((x, y)) for x in range(0, w, 4) for y in (2, h - 3)]
    borde += [img.getpixel((x, y)) for y in range(0, h, 4) for x in (2, w - 3)]
    return sum(min(p) > 235 for p in borde) / len(borde) > 0.9


def main():
    productos = json.loads(bajar(BASE + "productos.json"))
    pendientes = []
    for p in productos:
        try:
            img = Image.open(io.BytesIO(bajar(f"{BASE}img/{p['id']}.jpg"))).convert("RGB")
        except Exception as e:
            print("No se pudo bajar", p.get("id"), e)
            continue
        if not fondo_es_blanco(img):
            pendientes.append((p["id"], img))
    print(len(pendientes), "fotos sin fondo blanco de", len(productos))
    if not pendientes:
        raise SystemExit("No encontre fotos para probar")
    paso = max(1, len(pendientes) // CUANTAS)
    elegidas = pendientes[::paso][:CUANTAS]

    os.makedirs("resultado", exist_ok=True)
    sesion = new_session("birefnet-general-lite")
    hoja = Image.new("RGB", (800, 400 * len(elegidas)), "white")
    for i, (pid, img) in enumerate(elegidas):
        recorte = remove(img, session=sesion).convert("RGBA")
        blanco = Image.new("RGB", img.size, "white")
        blanco.paste(recorte, mask=recorte.getchannel("A"))
        blanco.save(f"resultado/{pid}.jpg", quality=88)
        for x, foto in ((0, img), (400, blanco)):
            mini = foto.copy()
            mini.thumbnail((390, 390))
            hoja.paste(mini, (x + (400 - mini.width) // 2, 400 * i + (400 - mini.height) // 2))
        ImageDraw.Draw(hoja).line([(0, 400 * i), (800, 400 * i)], fill=(200, 200, 200), width=2)
        print("Lista", pid)
    hoja.save("resultado/comparacion.jpg", quality=85)


if __name__ == "__main__":
    main()
