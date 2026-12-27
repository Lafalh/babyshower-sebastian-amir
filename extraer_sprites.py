"""Extrae los sprites de Pokémon, Pokéballs y fondos de Pokémon Emerald hacia img/.

Uso:
  python extraer_sprites.py --pokeballs RUTA --kanto RUTA --emerald RUTA
"""
import argparse
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image

SALIDA = Path(__file__).parent / "img"


def spans(arr):
    if len(arr) == 0:
        return []
    out = []
    a = b = int(arr[0])
    for x in arr[1:]:
        x = int(x)
        if x == b + 1:
            b = x
        else:
            out.append((a, b))
            a = b = x
    out.append((a, b))
    return out


def quitar_fondo_cian(rgb_arr):
    """Elimina el fondo cian (con ruido JPEG) y el borde blanco, preservando todo el sprite."""
    h, w, _ = rgb_arr.shape
    arr = rgb_arr.astype(np.int32)

    # Estimar color cian del fondo excluyendo los bordes blancos de la cuadrícula
    interior = arr[2:-2, 2:-2].reshape(-1, 3)
    cian_px = interior[(interior[:, 2] > interior[:, 0] + 30) & (interior[:, 1] > interior[:, 0] + 25) & (interior[:, 2] > 210)]
    bg = np.median(cian_px, axis=0) if len(cian_px) else np.array([168, 236, 252])

    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    dist = np.sqrt((r - bg[0]) ** 2 + (g - bg[1]) ** 2 + (b - bg[2]) ** 2)

    # Píxeles que pertenecen al fondo cian (tolerancia amplia para ruido JPEG)
    parece_fondo = (
        (dist < 68)
        & (b - r > 20)
        & (g - r > 16)
        & (b > 195)
        & (g > 185)
        & (r < 212)
    )
    # También incluir píxeles casi blancos que solo están en los 2px del marco exterior
    es_borde_ext = np.zeros((h, w), dtype=bool)
    es_borde_ext[:2, :] = True
    es_borde_ext[-2:, :] = True
    es_borde_ext[:, :2] = True
    es_borde_ext[:, -2:] = True
    parece_fondo |= es_borde_ext & (r > 195) & (g > 205) & (b > 205)

    fondo = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        for y in (0, h - 1):
            if parece_fondo[y, x] and not fondo[y, x]:
                fondo[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if parece_fondo[y, x] and not fondo[y, x]:
                fondo[y, x] = True
                q.append((y, x))

    while q:
        y, x = q.popleft()
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < h and 0 <= nx < w and not fondo[ny, nx] and parece_fondo[ny, nx]:
                fondo[ny, nx] = True
                q.append((ny, nx))

    # Huecos cerrados puros del mismo cian (p.ej. entre cola y cuerpo de Charizard/Meowth)
    hueco_cian = (
        (dist < 30)
        & (b - r > 42)
        & (g - r > 35)
        & (r > 135)
        & (r < 195)
        & (g > 218)
        & (b > 232)
    )
    fondo |= hueco_cian

    # Paso 1px suave de defringe solo para halo pálido cian pegado al fondo
    fg = ~fondo
    to_clear = np.zeros((h, w), dtype=bool)
    for y in range(h):
        for x in range(w):
            if not fg[y, x]:
                continue
            toca_fondo = any(
                0 <= y + dy < h and 0 <= x + dx < w and fondo[y + dy, x + dx]
                for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if not toca_fondo:
                continue
            pr, pg, pb = int(r[y, x]), int(g[y, x]), int(b[y, x])
            pd = np.sqrt((pr - bg[0]) ** 2 + (pg - bg[1]) ** 2 + (pb - bg[2]) ** 2)
            if pd < 72 and pr > 135 and pg > 205 and pb > 218 and pb - pr > 22:
                to_clear[y, x] = True
    fg[to_clear] = False

    # Quedarse únicamente con el componente conectado principal (8-conectividad)
    # eliminando motas sueltas del JPEG y restos del borde blanco
    visitado = np.zeros((h, w), dtype=bool)
    componentes = []
    for sy in range(h):
        for sx in range(w):
            if fg[sy, sx] and not visitado[sy, sx]:
                comp = []
                stack = [(sy, sx)]
                visitado[sy, sx] = True
                while stack:
                    cy, cx = stack.pop()
                    comp.append((cy, cx))
                    for dy in (-1, 0, 1):
                        for dx in (-1, 0, 1):
                            if dy == 0 and dx == 0:
                                continue
                            ny, nx = cy + dy, cx + dx
                            if 0 <= ny < h and 0 <= nx < w and fg[ny, nx] and not visitado[ny, nx]:
                                visitado[ny, nx] = True
                                stack.append((ny, nx))
                componentes.append(comp)

    fg_limpio = np.zeros((h, w), dtype=bool)
    if componentes:
        principal = max(componentes, key=len)
        for cy, cx in principal:
            fg_limpio[cy, cx] = True
        # Conservar también piezas reales grandes cercanas (p.ej. punta de bigote) si >= 4 px y no blancas
        for comp in componentes:
            if comp is principal or len(comp) < 4:
                continue
            cols = np.array([arr[cy, cx] for cy, cx in comp])
            if cols.mean() < 225:
                for cy, cx in comp:
                    fg_limpio[cy, cx] = True

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, :3] = rgb_arr
    rgba[:, :, 3] = np.where(fg_limpio, 255, 0)
    return Image.fromarray(rgba, mode="RGBA")


def extraer_pokemon(ruta_kanto):
    k = Image.open(ruta_kanto).convert("RGB")
    ka = np.array(k)
    is_white = (ka[:, :, 0] > 235) & (ka[:, :, 1] > 235) & (ka[:, :, 2] > 235)
    rs = spans(np.where(is_white.mean(axis=1) > 0.7)[0])[:31]
    cs = spans(np.where(is_white.mean(axis=0) > 0.7)[0])

    # (nombre, fila_0idx, par_0idx)
    objetivos = [
        ("charizard", 1, 0),
        ("squirtle", 1, 1),
        ("pikachu", 4, 4),
        ("meowth", 10, 1),
        ("snorlax", 28, 2),
    ]

    for nombre, r, p in objetivos:
        y0, y1 = rs[r][1] + 1, rs[r + 1][0]
        frames = []
        bboxes = []
        for f in (0, 1):
            c = p * 2 + f
            x0, x1 = cs[c][1] + 1, cs[c + 1][0]
            crop = np.array(k.crop((x0, y0, x1, y1)))
            rgba = quitar_fondo_cian(crop)
            bbox = rgba.getbbox()
            frames.append(rgba)
            bboxes.append(bbox)

        # Alinear ambos cuadros en un mismo lienzo con la base abajo
        max_w = max(b[2] - b[0] for b in bboxes)
        max_h = max(b[3] - b[1] for b in bboxes)
        lienzo_w = max_w + 2
        lienzo_h = max_h + 2

        for idx, (rgba, bbox) in enumerate(zip(frames, bboxes), start=1):
            rec = rgba.crop(bbox)
            canvas = Image.new("RGBA", (lienzo_w, lienzo_h), (0, 0, 0, 0))
            dx = (lienzo_w - rec.width) // 2
            dy = lienzo_h - 1 - rec.height
            canvas.paste(rec, (dx, dy))
            canvas.save(SALIDA / f"{nombre}_{idx}.png")
        print(f"Pokémon {nombre}: {lienzo_w}x{lienzo_h} (2 cuadros)")


def extraer_pokeballs(ruta_pb):
    pb = np.array(Image.open(ruta_pb).convert("RGB"))
    bg = pb[0, 0].astype(np.int32)
    mask_fg = np.any(np.abs(pb.astype(np.int32) - bg) > 12, axis=2)
    rgba_sheet = np.zeros((pb.shape[0], pb.shape[1], 4), dtype=np.uint8)
    rgba_sheet[:, :, :3] = pb
    rgba_sheet[:, :, 3] = np.where(mask_fg, 255, 0)
    sheet = Image.fromarray(rgba_sheet, mode="RGBA")

    nombres = {
        0: "repeatball",
        1: "nestball",
        2: "pokeball",
        3: "greatball",
        5: "ultraball",
        6: "masterball",
        8: "diveball",
        9: "timerball",
        10: "luxuryball",
        11: "premierball",
    }

    for idx, nombre in nombres.items():
        x0 = idx * 16
        # Cerrada (fila 0: y=0..15) y abierta (fila 1: y=16..31), alineadas al mismo lienzo 16x16
        cerrada = sheet.crop((x0, 0, x0 + 16, 16))
        cerrada.save(SALIDA / f"{nombre}.png")
        if idx in (1, 2, 3, 6, 10, 11):
            abierta = sheet.crop((x0, 16, x0 + 16, 32))
            abierta.save(SALIDA / f"{nombre}_abierta.png")
    print(f"Pokéballs extraídas: {len(nombres)}")


def extraer_emerald(ruta_em):
    em = Image.open(ruta_em).convert("RGB")
    arr = np.array(em)

    # Banners (124x22px)
    banner_bosque = em.crop((26, 281, 150, 303))
    banner_bosque.save(SALIDA / "banner_bosque.png")
    banner_pasto = em.crop((530, 281, 654, 303))
    banner_pasto.save(SALIDA / "banner_pasto.png")

    # Tile bosque: periodo exacto 32x16 -> guardamos 64x64 sin costuras
    bosque_tile = em.crop((16, 312, 16 + 32, 312 + 32))
    bosque_tile.save(SALIDA / "fondo_bosque.png")

    # Tile pasto/sabana: recorte exacto de 96px de ancho con costuras mínimas
    # (para repetir horizontalmente con fondo degradado de pasto)
    pasto_int = em.crop((520, 312, 520 + 96, 416))
    pasto_int.save(SALIDA / "fondo_pasto.png")
    # Además un tile 32x32 de pasto uniforme con mechones
    pasto_tile = em.crop((534, 338, 534 + 32, 338 + 32))
    pasto_tile.save(SALIDA / "fondo_pasto_tile.png")

    # Sombra ovalada para los Pokémon
    sombra = Image.new("RGBA", (32, 10), (0, 0, 0, 0))
    # Tomar color oscuro suave estilo GBA
    for y in range(10):
        for x in range(32):
            nx = (x - 15.5) / 14.5
            ny = (y - 4.5) / 3.8
            if nx * nx + ny * ny <= 1.0:
                sombra.putpixel((x, y), (38, 62, 36, 95))
    sombra.save(SALIDA / "sombra.png")

    # Mano cursor amarilla (fila 2, col 1 del selector de manos)
    bg_hand = np.array([255, 242, 149], dtype=np.int32)
    hand_crop = arr[83:115, 282:312]
    hmask = np.any(np.abs(hand_crop.astype(np.int32) - bg_hand) > 10, axis=2)
    # Limpiar también el amarillo del fondo general del sheet si tocara
    bg_sheet = np.array([255, 223, 128], dtype=np.int32)
    hmask &= np.any(np.abs(hand_crop.astype(np.int32) - bg_sheet) > 10, axis=2)
    hrgba = np.zeros((hand_crop.shape[0], hand_crop.shape[1], 4), dtype=np.uint8)
    hrgba[:, :, :3] = hand_crop
    hrgba[:, :, 3] = np.where(hmask, 255, 0)
    h_im = Image.fromarray(hrgba, mode="RGBA")
    bbox = h_im.getbbox()
    if bbox:
        h_im.crop(bbox).save(SALIDA / "mano.png")

    print("Fondos y UI de Emerald extraídos")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pokeballs", required=True)
    parser.add_argument("--kanto", required=True)
    parser.add_argument("--emerald", required=True)
    args = parser.parse_args()

    SALIDA.mkdir(exist_ok=True)
    extraer_pokemon(args.kanto)
    extraer_pokeballs(args.pokeballs)
    extraer_emerald(args.emerald)


if __name__ == "__main__":
    main()
