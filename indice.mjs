// Calcula la huella visual de cada producto para la busqueda por foto.
import { writeFileSync } from "node:fs";
import { pipeline, RawImage } from "@huggingface/transformers";

const BASE = "https://tecintek.com/tienda/";
const productos = await (await fetch(BASE + "productos.json")).json();
const extraer = await pipeline("image-feature-extraction", "Xenova/dinov2-small", { dtype: "q8" });
const indice = {};
for (const p of productos) {
  try {
    const img = await RawImage.read(`${BASE}img/${p.id}.jpg`);
    const salida = await extraer(img);
    const v = Array.from(salida.data.slice(0, salida.dims[2]));
    const largo = Math.hypot(...v);
    indice[p.id] = v.map((x) => Math.round((x / largo) * 10000) / 10000);
  } catch (e) {
    console.log("Sin huella", p.id, e.message);
  }
}
console.log(Object.keys(indice).length, "de", productos.length);
if (Object.keys(indice).length < productos.length * 0.8) throw new Error("Faltan demasiadas fotos");
writeFileSync("indice.json", JSON.stringify(indice));
