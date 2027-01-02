"""Import local photos into a static Jekyll travel album. See _docs/travels.md."""

import argparse
import colorsys
import json
import math
import re
import struct
from datetime import date
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageCms, ImageDraw, ImageOps
from PIL.ExifTags import Base, IFD


ROOT = Path(__file__).resolve().parents[1]
FORMATS = {".jpg", ".jpeg", ".png", ".webp"}

# Fujifilm MakerNote values (https://exiftool.org/TagNames/FujiFilm.html).
# Monochrome simulations are recorded under Saturation, even with FilmMode 0.
FUJI_FILMS = {
    0x000: "Provia", 0x120: "Astia", 0x200: "Velvia", 0x400: "Velvia",
    0x500: "Pro Neg. Std", 0x501: "Pro Neg. Hi", 0x600: "Classic Chrome",
    0x700: "Eterna", 0x800: "Classic Neg.", 0x900: "Eterna Bleach Bypass",
    0xA00: "Nostalgic Neg.", 0xB00: "Reala Ace", 0xC00: "Forte Chrome",
}
FUJI_MONO = {
    0x300: "Monochrome", 0x301: "Monochrome + R", 0x302: "Monochrome + Ye",
    0x303: "Monochrome + G", 0x310: "Sepia", 0x500: "Acros",
    0x501: "Acros + R", 0x502: "Acros + Ye", 0x503: "Acros + G",
}


def camera_settings(image):
    """Keep only the public shooting parameters, before stripping EXIF."""
    exif = image.getexif()
    tags = exif.get_ifd(IFD.Exif)

    def number(tag):
        value = tags.get(tag, exif.get(tag))
        if isinstance(value, tuple) and value:
            value = value[0]
        try:
            value = float(value)
        except (TypeError, ValueError, ZeroDivisionError, OverflowError):
            return None
        if math.isfinite(value) and value > 0:
            return int(value) if value.is_integer() else value

    settings = {}
    # Prefer the camera's 35 mm equivalent. Only infer it for a known sensor.
    equivalent = number(Base.FocalLengthIn35mmFilm)
    if equivalent is None and exif.get(Base.Model) == "X-S20":
        if focal_length := number(Base.FocalLength):
            equivalent = focal_length * 1.5
    if equivalent:
        settings["focal_length_35mm"] = math.floor(equivalent + 0.5)
    if aperture := number(Base.FNumber):
        settings["aperture"] = aperture
    if seconds := number(Base.ExposureTime):
        # Preserve fractional seconds such as 0.6 s when no unit fraction fits.
        reciprocal = 1 / seconds
        if seconds < 1 and math.isclose(reciprocal, round(reciprocal), rel_tol=0.0001):
            settings["shutter"] = f"1/{round(reciprocal)}"
        else:
            settings["shutter"] = f"{seconds:g}"
    iso = number(Base.ISOSpeedRatings)
    if iso in (None, 65535):
        iso = number(Base.ISOSpeed)
    if iso:
        settings["iso"] = iso

    note = tags.get(IFD.MakerNote)
    if isinstance(note, bytes) and note.startswith(b"FUJIFILM"):
        try:
            maker = exif.get_ifd(IFD.MakerNote)
            film = FUJI_MONO.get(maker.get(0x1003)) or FUJI_FILMS.get(maker.get(0x1401))
            if film:
                settings["film"] = film
        except (ValueError, TypeError, struct.error):
            # A truncated MakerNote should not discard valid exposure data.
            pass
    return settings


def dominant_colors(image, limit):
    indexed = image.quantize(colors=limit, kmeans=2)
    rgb = indexed.getpalette()
    colors = []
    for count, index in sorted(indexed.getcolors(), reverse=True):
        r, g, b = rgb[3 * index:3 * index + 3]
        # Near-identical shades in flat areas are often just compression noise.
        for color in colors:
            if max(abs(color[0] - r), abs(color[1] - g), abs(color[2] - b)) <= 8:
                color[3] += count
                break
        else:
            colors.append([r, g, b, count])
    return colors


def similar_hue(candidate, dominant):
    # Hue is unreliable in greys and in faint tints of a vivid colour.
    if max(dominant) - min(dominant) < max(32, (max(candidate) - min(candidate)) / 3):
        return False
    hue = colorsys.rgb_to_hsv(*candidate)[0]
    other = colorsys.rgb_to_hsv(*dominant)[0]
    return abs(math.remainder(hue - other, 1)) < 20 / 360


def accent_groups(image):
    """Find a small, vivid hue group distinct from the rest of a photo."""
    # Pillow renamed getdata in 12.1. Keep imports working with Pillow 10.
    if hasattr(image, "get_flattened_data"):
        pixels = image.get_flattened_data()
    else:
        pixels = list(image.getdata())
    chromas = sorted(max(p) - min(p) for p in pixels)
    # Adapt to colourful scenes without letting a few extreme pixels set the bar.
    minimum = max(56, chromas[int(0.99 * len(pixels))] * 2 / 3)
    bins = [[] for _ in range(36)]
    for rgb in pixels:
        hue, saturation, value = colorsys.rgb_to_hsv(*rgb)
        if value >= 90 and saturation >= 0.35 and max(rgb) - min(rgb) >= minimum:
            bins[round(hue * len(bins)) % len(bins)].append(rgb)

    best, best_score = None, 0
    for i, peak in enumerate(bins):
        # Include neighbouring 10° bins, wrapping reds across 0°.
        left, right = bins[i - 1], bins[(i + 1) % len(bins)]
        if len(peak) <= len(left) or len(peak) < len(right):
            continue
        group = left + peak + right
        share = len(group) / len(pixels)
        if not 0.0075 <= share <= 0.15:
            continue
        rgb = tuple(round(sum(channel) / len(group)) for channel in zip(*group))
        # Reserve these pixels first, so the five weights count each sample once.
        selected = set(group)
        rest = Image.new("RGB", (len(pixels) - len(group), 1))
        rest.putdata([p for p in pixels if p not in selected])
        main = dominant_colors(rest, 4)
        if len(main) != 4:
            continue
        distance = min(math.dist(rgb, c[:3]) for c in main)
        if distance < 48 or any(similar_hue(rgb, c[:3]) for c in main):
            continue
        # Reward support up to 3% so a larger patch cannot win on area alone.
        score = distance * (max(rgb) - min(rgb)) * min(share / 0.03, 1)
        if score > best_score:
            best, best_score = (main, [*rgb, len(group)]), score
    return best


def palette(image, brightness=1.0, *, with_accent=False):
    """Return representative colours, dark to light, and their relative areas."""
    groups = accent_groups(image) if with_accent else None
    if groups:
        colors, accent = groups
        colors.append(accent)
    else:
        colors, accent = dominant_colors(image, 5), None
    colors.sort(key=lambda c: 0.21 * c[0] + 0.72 * c[1] + 0.07 * c[2])
    # Match CSS brightness() on the swatches without changing the sampled areas.
    swatches = []
    for color in colors:
        rgb = bytes(min(255, round(value * brightness)) for value in color[:3])
        swatch = {"hex": "#" + rgb.hex(), "weight": color[3]}
        if color is accent:
            swatch["accent"] = True
        swatches.append(swatch)
    return swatches


def paper_color(colors):
    # Favour colours that are both prevalent and distinctive. Keep grey scenes neutral.
    def tint(c):
        rgb = [v / 255 for v in bytes.fromhex(c["hex"][1:])]
        chroma = max(rgb) - min(rgb)
        return chroma * c["weight"] ** 0.5, chroma, colorsys.rgb_to_hls(*rgb)[0]

    _, chroma, hue = max(map(tint, colors))
    paper = colorsys.hls_to_rgb(hue, 0.955, min(0.52, chroma * 1.7))
    return "#" + bytes(round(v * 255) for v in paper).hex()


def region_box(image, region):
    """Convert a percentage rectangle into pixel coordinates."""
    x, y, w, h = region
    if min(x, y) < 0 or min(w, h) <= 0 or x + w > 100 or y + h > 100:
        raise ValueError(f"Invalid image area: {region}")
    return (image.width * x / 100, image.height * y / 100,
            image.width * (x + w) / 100, image.height * (y + h) / 100)


def import_photo(source, target, crop=None):
    with Image.open(source) as original:
        settings = camera_settings(original)
        if crop:
            # Use the original resolution for tight crops, including the lightbox.
            image = ImageOps.exif_transpose(original)
            image = image.crop(region_box(image, crop))
            image.thumbnail((2400, 2400), Image.Resampling.LANCZOS)
        else:
            original.thumbnail((2400, 2400), Image.Resampling.LANCZOS)
            image = ImageOps.exif_transpose(original)
        image = image.convert("RGBA")
        # Convert wide-gamut RGB photos to sRGB before dropping their metadata.
        profile = original.info.get("icc_profile")
        if profile and original.mode in ("RGB", "RGBA"):
            image = ImageCms.profileToProfile(image, BytesIO(profile), ImageCms.createProfile("sRGB"))
        output = Image.new("RGB", image.size, "white")
        output.paste(image, mask=image.getchannel("A"))
        replacing = target.exists()
        output.save(target, quality=89)
        if replacing:
            # A smaller replacement may not need a thumbnail, so invalidate the
            # old public copy even if album_data won't generate a new one.
            (target.parent / "small" / target.name).unlink(missing_ok=True)
        return settings


def masked_sample(image, region):
    """Select colours inside artwork outlines, omitting holes such as windows."""
    if not region or region.keys() - {"include", "exclude"}:
        raise ValueError("Use include or exclude polygons for an artwork sample.")
    # A finer grid keeps narrow parts of a sculpture separate from the wall.
    size = 256
    mask = Image.new("1", (size, size), int("include" not in region))
    draw = ImageDraw.Draw(mask)
    for key, fill in (("include", 1), ("exclude", 0)):
        for polygon in region.get(key, []):
            if len(polygon) < 3 or any(not (0 <= x <= 100 and 0 <= y <= 100)
                                       for x, y in polygon):
                raise ValueError(f"Invalid sample polygon: {polygon}")
            draw.polygon([(x * size / 100, y * size / 100) for x, y in polygon], fill)

    grid = image.convert("RGB").resize(mask.size, Image.Resampling.BOX)
    pixels, selected = grid.load(), mask.load()
    colours = [pixels[x, y] for y in range(size) for x in range(size) if selected[x, y]]
    if not colours:
        raise ValueError("Artwork sample contains no pixels.")
    # Space the 4096 votes evenly across the selected area, including disjoint parts.
    sample = Image.new("RGB", (64, 64))
    count = sample.width * sample.height
    sample.putdata([colours[int((i + 0.5) * len(colours) / count)] for i in range(count)])
    return sample


def color_sample(image, region=None):
    """Sample the work inside its frame, independently of the display crop."""
    if isinstance(region, dict):
        return masked_sample(image, region)
    box = region_box(image, region) if region else None
    return image.convert("RGB").resize((64, 64), box=box)


def album_data(folder, works=None, sections=None, order=None):
    if sections and works is not None:
        raise ValueError("Inline sections require a regular travel album.")
    paths = {path.stem: path for path in sorted(folder.glob("*.webp"))}
    # Pull out inline sections before sizing the city mosaic. Their photos still
    # get individual swatches and camera settings, in the specified order.
    groups = []
    for title, ids in (sections or {}).items():
        group = []
        for key in ids:
            if key not in paths:
                raise ValueError(f"Missing or repeated photo '{key}' in {title}")
            group.append(paths.pop(key))
        if group:
            groups.append((title, group))
    files = list(paths.values())
    if not files:
        raise ValueError(f"No main gallery photos found in {folder}")
    # Give each main photo the same number of samples regardless of orientation.
    mosaic = Image.new("RGB", (64, 64 * len(files))) if works is None else None

    def photo_data(path, index=None):
        work = (works or {}).get(path.stem, {})
        region = work.get("sample")
        if works is not None and path.stem not in works:
            print(f"Add {path.stem} to the museum list to display it in the gallery.")
        with Image.open(path) as image:
            width, height = image.size
            small = folder / "small" / path.name
            if max(image.size) > 1200:
                small.parent.mkdir(exist_ok=True)
                if not small.exists() or small.stat().st_mtime_ns < path.stat().st_mtime_ns:
                    image.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                    image.save(small, quality=84)
                with Image.open(small) as thumb:
                    small_width = thumb.width
                    sample = color_sample(thumb, region)
            else:
                small_width = None
                sample = color_sample(image, region)
        if mosaic is not None and index is not None:
            mosaic.paste(sample, (0, index * 64))
        return {
            "id": path.stem, "width": width, "height": height,
            "small_width": small_width,
            "palette": palette(sample, work.get("brightness", 1), with_accent=True),
        }

    photos = [photo_data(path, i) for i, path in enumerate(files)]
    # Keep sampling independent of display order and append new photos in filename order.
    if order:
        positions = {key: i for i, key in enumerate(order)}
        photos.sort(key=lambda photo: positions.get(photo["id"], len(order)))
    if mosaic is None:
        return {"photos": photos}
    colors = palette(mosaic)
    album = {"paper": paper_color(colors), "palette": colors, "photos": photos}
    if groups:
        album["sections"] = [
            {"title": title, "photos": [photo_data(path) for path in group]}
            for title, group in groups
        ]
    return album


def album_photos(album):
    yield from album["photos"]
    for section in album.get("sections", []):
        yield from section["photos"]


def surprise_data(path):
    """Sample a keepsake separately from the gallery, its cover and its paper."""
    with Image.open(path) as image:
        return {
            "width": image.width, "height": image.height,
            "palette": palette(color_sample(image), with_accent=True),
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug", help="Trip or nested series, e.g. barcelona or barcelona/sagrada-familia")
    parser.add_argument("sources", type=Path, nargs="*", help="Photo files or folders")
    parser.add_argument("--title", help="Place name for a new album")
    parser.add_argument("--date", type=date.fromisoformat, help="Trip date YYYY-MM-DD")
    parser.add_argument("--replace", action="store_true", help="Replace same-named web copies")
    args = parser.parse_intermixed_args()
    slug = args.slug
    parts = slug.split("/")
    if len(parts) > 2 or any(not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", part)
                             or part == "template" for part in parts):
        parser.error("Use a slug like lake-como or barcelona/sagrada-familia. 'template' is reserved.")
    parent = parts[0] if len(parts) == 2 else None
    if parent and parts[1] == "small":
        parser.error("'small' is reserved for the parent album's thumbnails.")
    if parent and not (ROOT / "_travels" / f"{parent}.md").is_file():
        parser.error(f"Import the parent trip '{parent}' first.")

    page = ROOT / "_travels" / f"{slug}.md"
    folder = ROOT / "images" / "travels" / slug
    data = ROOT / "_data" / ("travel_series" if parent else "travels") / f"{slug}.json"
    if not page.exists() and not args.date:
        parser.error("Set --date YYYY-MM-DD for a new trip.")

    sources = {}
    for source in args.sources:
        paths = sorted(source.iterdir()) if source.is_dir() else [source]
        for path in paths:
            if path.is_dir():
                continue  # Each subfolder is imported separately as its own series.
            if path.name.startswith(".") or path.suffix.lower() not in FORMATS:
                if path == source:
                    parser.error(f"Unsupported file: {path}. Use JPEG, PNG or WebP.")
                if not path.name.startswith("."):
                    print(f"Skipping {path.name} (only JPEG, PNG and WebP are imported)")
                continue
            if not path.is_file():
                parser.error(f"Photo not found: {path}")
            key = re.sub(r"[^\w-]+", "-", path.stem.lower()).strip("-_")
            if not key or key in sources:
                parser.error(f"Missing or duplicate photo name: {path.name}. Rename it and retry.")
            sources[key] = path
    if args.sources and not sources:
        parser.error("No JPEG, PNG or WebP photos found.")

    try:
        # Keep the same photo out of the main sequence on every folder import.
        surprise_file = ROOT / "_data" / "travel_surprises.json"
        extra = None
        if not parent and surprise_file.is_file():
            surprise = json.loads(surprise_file.read_text(encoding="utf-8")).get(slug)
            if surprise:
                extra = folder / surprise["image"]
                if extra.parent != folder / "extra" or extra.suffix != ".webp":
                    parser.error("Use extra/<photo-id>.webp for a city surprise.")
                if (folder / extra.name).exists():
                    parser.error(f"{extra.name} is already in the main gallery. Move it to extra/ first.")
        edit_file = ROOT / "_data" / "travel_edits" / f"{slug}.json"
        edits = json.loads(edit_file.read_text(encoding="utf-8")) if edit_file.is_file() else {}
        # Published WebPs contain no EXIF. Reuse the saved values for unchanged
        # photos when adding files or recalculating the palette.
        settings = {}
        if data.exists():
            previous = json.loads(data.read_text(encoding="utf-8"))
            settings = {p["id"]: p.get("settings") for p in album_photos(previous)}
        for key, source in sources.items():
            target = extra if extra and key == extra.stem else folder / f"{key}.webp"
            if target.exists() and not args.replace:
                print(f"Keeping {target.name} (use --replace to update it)")
                continue
            if source.resolve() == target.resolve():
                parser.error("Use the original photo outside the output folder.")
            target.parent.mkdir(parents=True, exist_ok=True)
            settings[key] = import_photo(source, target, edits.get("crops", {}).get(key))
        catalogue = ROOT / "_data" / "travel_art" / f"{slug}.json"
        works = None
        if parent and catalogue.is_file():
            museums = json.loads(catalogue.read_text(encoding="utf-8"))
            works = {work["id"]: work for museum in museums for work in museum["works"]}
        album = album_data(folder, works, edits.get("sections"), edits.get("order"))
        if extra:
            album["surprises"] = {slug: surprise_data(extra)}
        if works is not None:
            for museum in museums:
                if museum.get("surprise"):
                    path = folder / museum["surprise"]["image"]
                    album.setdefault("surprises", {})[museum["id"]] = surprise_data(path)
        for photo in album_photos(album):
            if settings.get(photo["id"]):
                photo["settings"] = settings[photo["id"]]
    except (OSError, ValueError, ImageCms.PyCMSError) as error:
        parser.error(str(error))
    data.parent.mkdir(parents=True, exist_ok=True)
    data.write_text(json.dumps(album, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if not page.exists():
        page.parent.mkdir(parents=True, exist_ok=True)
        title = args.title or parts[-1].replace("-", " ").title()
        relation = f"travel_parent: {parent}\n" if parent else ""
        page.write_text(
            f"---\nlayout: travel\ntitle: {json.dumps(title, ensure_ascii=False)}\n"
            f"date: {args.date}\n{relation}---\n", encoding="utf-8"
        )
    photo_ids = [p["id"] for p in album_photos(album)]
    print(f"{len(photo_ids)} photos → /travels/{slug}/")
    print("Photo IDs:", ", ".join(photo_ids))
    print(f"Edit title, date, captions and notes in {page.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
