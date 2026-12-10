"""Quita el fondo a todas las fotos de la tienda que no son blancas. No cambia la tienda."""
import io, json, os, subprocess
from PIL import Image, ImageDraw
from rembg import new_session, remove
from fondo_blanco import BASE, bajar, fondo_es_blanco


def guardar(mensaje):
    subprocess.run("git add todas hojas 2>/dev/null; git diff --cached --quiet || "
                   f"(git commit -qm '{mensaje}' && git pull -q --rebase && git push -q)", shell=True, check=False)


def main():
    os.makedirs("todas", exist_ok=True)
    os.makedirs("hojas", exist_ok=True)
    originales = []
    for p in json.loads(bajar(BASE + "productos.json")):
        try:
            img = Image.open(io.BytesIO(bajar(f"{BASE}img/{p['id']}.jpg"))).convert("RGB")
        except Exception as e:
            print("No se pudo bajar", p.get("id"), e)
            continue
        if not fondo_es_blanco(img):
            originales.append((p["id"], img))
    print(len(originales), "fotos por procesar", flush=True)
    sesion = new_session("birefnet-general")
    for n, (pid, img) in enumerate(originales, 1):
        destino = f"todas/{pid}.jpg"
        if not os.path.exists(destino):
            recorte = remove(img, session=sesion).convert("RGBA")
            blanco = Image.new("RGB", img.size, "white")
            blanco.paste(recorte, mask=recorte.getchannel("A"))
            blanco.save(destino, quality=88)
        print(n, "/", len(originales), pid, flush=True)
        if n % 20 == 0:
            guardar(f"Fotos procesadas: {n}")
    for h in range(0, len(originales), 9):
        hoja = Image.new("RGB", (1800, 930), "white")
        d = ImageDraw.Draw(hoja)
        for i, (pid, img) in enumerate(originales[h:h + 9]):
            x, y = (i % 3) * 600, (i // 3) * 310
            for dx, foto in ((0, img), (300, Image.open(f"todas/{pid}.jpg"))):
                mini = foto.copy()
                mini.thumbnail((290, 285))
                hoja.paste(mini, (x + dx + (300 - mini.width) // 2, y + 22 + (285 - mini.height) // 2))
            d.text((x + 8, y + 6), f"{h + i + 1}. {pid}", fill=(0, 0, 0))
            d.rectangle([x, y, x + 599, y + 309], outline=(120, 120, 120), width=2)
        hoja.save(f"hojas/hoja{h // 9 + 1:02d}.jpg", quality=82)
    guardar("Fotos y hojas de revision listas")


if __name__ == "__main__":
    main()
