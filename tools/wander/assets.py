"""Search and fetch CC0 assets from Poly Haven and ambientCG."""
from __future__ import annotations

import argparse
import csv
import fcntl
import os
import hashlib
import io
import json
import math
import re
import shutil
import sys
import tempfile
import time
import zipfile
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath
from urllib.parse import unquote, urlencode, urlsplit

import requests
from PIL import Image, ImageDraw, ImageOps
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from .paths import LIBRARY, LICENSES, ROOT

CACHE = LIBRARY / "_cache"
PH = "https://api.polyhaven.com"
AC = "https://ambientcg.com/api/v2/full_json"
SESSION = requests.Session()
SESSION.headers["User-Agent"] = "wander-asset-fetcher/0.1"
SESSION.mount("https://", HTTPAdapter(max_retries=Retry(total=3, backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504])))
TYPES = {0: "hdri", 1: "texture", 2: "model"}


def cached_json(url: str) -> dict:
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest() + ".json")
    if path.exists() and time.time() - path.stat().st_mtime < 86400:
        try:
            return json.loads(path.read_text())
        except ValueError:
            pass
    response = SESSION.get(url, timeout=(15, 90))
    response.raise_for_status()
    data = response.json()
    atomic_text(path, json.dumps(data))
    return data


def atomic_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, suffix=".tmp",
                                     encoding="utf-8", delete=False) as f:
        tmp = Path(f.name)
        f.write(text)
    try:
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)


def safe_relative(name: str) -> Path:
    p = PurePosixPath(unquote(name))
    if not name or p.is_absolute() or ".." in p.parts or "\\" in name or ":" in name:
        raise ValueError(f"Unsafe asset path: {name!r}")
    return Path(*p.parts)


def download(record: dict, target: Path) -> None:
    target.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=target.parent, suffix=".tmp", delete=False) as f:
        tmp = Path(f.name)
        try:
            digest = hashlib.md5()
            with SESSION.get(record['url'], stream=True, timeout=(15, 120)) as response:
                response.raise_for_status()
                for chunk in response.iter_content(1024 * 1024):
                    f.write(chunk)
                    digest.update(chunk)
            f.close()
            if not tmp.stat().st_size:
                raise ValueError(f"Empty download: {target.name}")
            if record.get('size') and tmp.stat().st_size != int(record['size']):
                raise ValueError(f"Download size mismatch: {target.name}")
            if record.get('md5') and digest.hexdigest() != record['md5']:
                raise ValueError(f"Download checksum mismatch: {target.name}")
            tmp.replace(target)
        finally:
            tmp.unlink(missing_ok=True)


def width_m(source: str, info: dict) -> float | None:
    value = (info.get('dimensions') or [None])[0] if source == 'polyhaven' else info.get('dimensionX')
    try:
        width = float(value) / (1000 if source == 'polyhaven' else 100)
        return width if math.isfinite(width) and width > 0 else None
    except (TypeError, ValueError):
        return None


def ambient(params: dict) -> list[dict]:
    rows = []
    offset = 0
    while True:
        data = cached_json(AC + '?' + urlencode({**params, 'include':
            'downloadData,tagData,dimensionsData', 'limit': 100, 'offset': offset}))
        page = data.get('foundAssets', [])
        rows.extend(page)
        offset += len(page)
        if not page or offset >= int(data.get('numberOfResults', offset)):
            return rows


def entry(source: str, ident: str, info: dict) -> dict:
    return dict(source=source, id=ident, info=info,
        type=TYPES.get(info.get('type'), 'texture') if source == 'polyhaven' else 'texture',
        name=info.get('name') or info.get('displayName') or ident,
        tags=list(info.get('tags') or []) + list(info.get('categories') or []) +
            ([info['displayCategory']] if info.get('displayCategory') else []),
        thumbnail=info.get('thumbnail_url') if source == 'polyhaven' else
            (info.get('previewImage') or {}).get('256-PNG'))


def score(item: dict, terms: list[str]) -> int:
    name = (item['id'] + ' ' + item['name']).lower().replace('_', ' ')
    tags = ' '.join(item['tags']).lower()
    scores = [6 if term in name else 2 if term in tags else 0 for term in terms]
    return sum(scores) if all(scores) else 0


def search(args: argparse.Namespace) -> None:
    query = ' '.join(args.query)
    rows, failures = [], []
    sources = ['polyhaven', 'ambientcg'] if args.source == 'all' else [args.source]
    for source in sources:
        try:
            if source == 'polyhaven':
                url = PH + '/assets' + ('?t=' + args.type + 's' if args.type else '')
                rows.extend(entry(source, k, v) for k, v in cached_json(url).items())
            elif args.type in (None, 'texture'):
                rows.extend(entry(source, v['assetId'], v) for v in ambient({'type': 'Material', 'q': query}))
        except (requests.RequestException, ValueError) as exc:
            failures.append(f'{source}: {exc}')
    for failure in failures:
        print('Warning: ' + failure, file=sys.stderr)
    terms = query.lower().split()
    rows = sorted((r for r in rows if score(r, terms) and (not args.type or r['type'] == args.type)),
                  key=lambda r: (-score(r, terms), r['source'], r['id']))[:args.n]
    if not rows:
        if failures:
            raise ValueError('Search failed; see provider errors above')
        print('No matching assets.')
        return
    print('Sources: Poly Haven / ambientCG (CC0)')
    print(f'{"ID":48} {"TYPE":7} {"NAME":30} {"TAGS":42} WIDTH')
    for r in rows:
        width = width_m(r['source'], r['info'])
        print(f'{r["source"] + ":" + r["id"]:48} {r["type"]:7} {r["name"][:30]:30} '
              f'{", ".join(r["tags"])[:42]:42} {f"{width:g} m" if width else "?"}')
    columns = min(4, len(rows))
    sheet = Image.new('RGB', (columns * 320, math.ceil(len(rows) / columns) * 290), '#242424')
    draw = ImageDraw.Draw(sheet)
    for i, r in enumerate(rows):
        x, y = (i % columns) * 320, (i // columns) * 290
        try:
            if not r['thumbnail']:
                raise ValueError('No thumbnail URL')
            response = SESSION.get(r['thumbnail'], timeout=(10, 30))
            response.raise_for_status()
            with Image.open(io.BytesIO(response.content)) as im:
                thumb = ImageOps.contain(im.convert('RGB'), (310, 250))
                sheet.paste(thumb, (x + (320 - thumb.width) // 2, y))
        except (requests.RequestException, OSError, ValueError) as exc:
            print(f'Warning: thumbnail {r["id"]}: {exc}', file=sys.stderr)
            draw.text((x + 10, y + 110), 'Thumbnail unavailable', fill='white')
        label = r['source'] + ':' + r['id']
        for j in range(0, len(label), 48):
            draw.text((x + 6, y + 253 + (j // 48) * 13), label[j:j+48], fill='white')
    slug = re.sub(r'[^a-z0-9]+', '-', query.lower()).strip('-')[:70] or 'search'
    path = CACHE / f'search-{slug}.png'
    sheet.save(path)
    print(path)


def choose(files: dict, key: str, res: str, formats=('jpg', 'png')) -> dict:
    options = files.get(key, {}).get(res, {})
    for fmt in formats:
        if fmt in options:
            return options[fmt]
    raise ValueError(f'No {key} at {res} in {", ".join(formats)}')


def material(name: str, maps: dict[str, Path], width: float, destination: Path) -> None:
    lines = [f'[gd_resource type="StandardMaterial3D" load_steps={len(maps)+1} format=3]', '']
    for kind, path in maps.items():
        resource = 'res://' + (destination / path.name).relative_to(ROOT).as_posix()
        lines.append(f'[ext_resource type="Texture2D" path="{resource}" id="{kind}"]')
    scale = 1 / width
    lines.extend(['', '[resource]', 'texture_filter = 5', 'uv1_triplanar = true',
        'uv1_world_triplanar = true', 'uv1_triplanar_sharpness = 4.0',
        f'uv1_scale = Vector3({scale:.9g}, {scale:.9g}, {scale:.9g})'])
    for kind in maps:
        if kind in ('normal', 'ao'):
            lines.append(f'{kind}_enabled = true')
        lines.append(f'{kind}_texture = ExtResource("{kind}")')
        if kind in ('roughness', 'ao'):
            lines.append(f'{kind}_texture_channel = 0')
    atomic_text(next(iter(maps.values())).parent / f'{name}.tres', '\n'.join(lines) + '\n')


def ambient_maps(info: dict, res: str, stage: Path) -> dict[str, Path]:
    downloads = [d for folder in info.get('downloadFolders', {}).values()
        for category in folder.get('downloadFiletypeCategories', {}).values()
        for d in category.get('downloads', [])]
    options = [d for d in downloads if d.get('attribute', '').upper() in
               (res.upper() + '-JPG', res.upper() + '-PNG')]
    options.sort(key=lambda d: 'JPG' not in d['attribute'].upper())
    if not options:
        raise ValueError(f'No ambientCG JPG/PNG package at {res}')
    package = stage / 'package.zip'
    d = options[0]
    download({'url': d['downloadLink'], 'size': d.get('size')}, package)
    maps = {}
    suffixes = {'color': 'albedo', 'normalgl': 'normal', 'roughness': 'roughness',
                'ambientocclusion': 'ao'}
    with zipfile.ZipFile(package) as archive:
        for member in archive.infolist():
            path = safe_relative(member.filename)
            kind = suffixes.get(path.stem.split('_')[-1].lower())
            if kind and path.suffix.lower() in ('.jpg', '.jpeg', '.png'):
                target = stage / path.name
                with archive.open(member) as src, target.open('wb') as dst:
                    shutil.copyfileobj(src, dst)
                maps[kind] = target
    package.unlink()
    return maps


def license_row(source: str, ident: str, kind: str, info: dict) -> None:
    fields = ['id', 'source', 'name', 'type', 'license', 'url', 'authors', 'date_fetched']
    rows = []
    if LICENSES.exists():
        with LICENSES.open(newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            if reader.fieldnames != fields:
                raise ValueError('Unrecognized LICENSES.csv header; refusing to overwrite')
            rows = list(reader)
    full_id = source + ':' + ident
    if any(r['id'] == full_id for r in rows):
        return
    authors = info.get('authors') or info.get('author') or ''
    if isinstance(authors, (list, dict)):
        authors = '; '.join(authors)
    rows.append(dict(zip(fields, [full_id, source, info.get('name') or info.get('displayName') or ident,
        kind, 'CC0', f'https://polyhaven.com/a/{ident}' if source == 'polyhaven' else
        f'https://ambientcg.com/a/{ident}', authors, datetime.now(timezone.utc).date().isoformat()])))
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    writer.writerows(rows)
    atomic_text(LICENSES, output.getvalue())


def get(args: argparse.Namespace) -> None:
    LIBRARY.mkdir(parents=True, exist_ok=True)
    fd = os.open(LIBRARY, os.O_RDONLY)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX)
        if LICENSES.exists():
            with LICENSES.open(newline="", encoding="utf-8") as f:
                if csv.DictReader(f).fieldnames != ["id", "source", "name", "type", "license", "url", "authors", "date_fetched"]:
                    raise ValueError("Unrecognized LICENSES.csv header; refusing to overwrite")
        fetch(args)
    finally:
        os.close(fd)


def fetch(args: argparse.Namespace) -> None:
    if not re.fullmatch(r'(polyhaven|ambientcg):[A-Za-z0-9_-]+', args.id):
        raise ValueError('Use a prefixed ID from search, e.g. polyhaven:brick_wall_001')
    source, ident = args.id.split(':')
    if source == 'polyhaven':
        info = cached_json(PH + '/info/' + ident)
        kind = TYPES[info['type']]
        files = cached_json(PH + '/files/' + ident)
    else:
        matches = ambient({'type': 'Material', 'id': ident})
        info = next((v for v in matches if v['assetId'] == ident), None)
        if info is None:
            raise ValueError(f'No ambientCG material {ident}')
        kind = 'texture'
    res = args.res or ('2k' if kind == 'texture' else '1k')
    parent = LIBRARY / (kind + 's')
    parent.mkdir(parents=True, exist_ok=True)
    CACHE.mkdir(parents=True, exist_ok=True)
    destination = parent / ident
    with tempfile.TemporaryDirectory(prefix='.fetch-', dir=CACHE) as temp:
        stage = Path(temp)
        if kind == 'texture':
            maps = {}
            if source == 'ambientcg':
                maps = ambient_maps(info, res, stage)
            else:
                aliases = {'albedo': ('Diffuse', 'diff', 'diffuse', 'albedo'),
                           'normal': ('nor_gl',), 'roughness': ('Rough', 'rough'), 'ao': ('AO', 'ao')}
                for map_kind, keys in aliases.items():
                    key = next((k for k in keys if k in files), None)
                    if key:
                        d = choose(files, key, res)
                        target = stage / safe_relative(Path(urlsplit(d['url']).path).name)
                        download(d, target)
                        maps[map_kind] = target
            if not {'albedo', 'normal', 'roughness'} <= maps.keys():
                raise ValueError('Material is missing albedo, OpenGL normal or roughness')
            material(ident, maps, width_m(source, info) or 2.0, destination)
            main = stage / f'{ident}.tres'
        elif kind == 'model':
            d = choose(files, 'gltf', res, ('gltf',))
            main = stage / f'{ident}.gltf'
            download(d, main)
            for relative, dep in d.get('include', {}).items():
                download(dep, stage / safe_relative(relative))
            model = json.loads(main.read_text())
            for ref in model.get('buffers', []) + model.get('images', []):
                uri = ref.get('uri', '')
                if uri and not uri.startswith('data:') and not (stage / safe_relative(uri)).is_file():
                    raise ValueError(f'Missing glTF dependency: {uri}')
        else:
            main = stage / f'{ident}.hdr'
            download(choose(files, 'hdri', res, ('hdr',)), main)
        if kind == 'hdri':
            result = parent / main.name
            main.replace(result)
        else:
            # Stage the complete asset before replacing any previous version.
            backup = stage.parent / (stage.name + '-previous')
            if destination.exists():
                # Keep importer UIDs, custom import settings and user-owned siblings.
                for old in destination.rglob("*"):
                    target = stage / old.relative_to(destination)
                    if old.is_file() and not target.exists():
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(old, target)
                destination.rename(backup)
            try:
                stage.rename(destination)
            except OSError:
                if backup.exists():
                    backup.rename(destination)
                raise
            finally:
                if backup.exists() and destination.exists():
                    shutil.rmtree(backup)
            result = destination / main.name
        license_row(source, ident, kind, info)
    print('res://' + result.relative_to(ROOT).as_posix())


def list_assets(args: argparse.Namespace) -> None:
    for kind, pattern in [('texture', 'textures/*/*.tres'), ('model', 'models/*/*.gltf'),
                           ('hdri', 'hdris/*.hdr')]:
        for path in sorted(LIBRARY.glob(pattern)):
            print(f'{kind:7} {path.stem:32} res://{path.relative_to(ROOT).as_posix()}')


def run(args: argparse.Namespace) -> int:
    try:
        args.asset_func(args)
        return 0
    except (requests.RequestException, OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f'asset: {exc}', file=sys.stderr)
        return 1


def positive_int(value: str) -> int:
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError('must be greater than zero')
    return number


def register(subparsers) -> None:
    parser = subparsers.add_parser('asset', help=__doc__)
    commands = parser.add_subparsers(dest='asset_command', required=True)
    p = commands.add_parser('search', help='Search CC0 assets and write a thumbnail sheet')
    p.add_argument('query', nargs='+')
    p.add_argument('--type', choices=['texture', 'model', 'hdri'])
    p.add_argument('--source', choices=['polyhaven', 'ambientcg', 'all'], default='all')
    p.add_argument('-n', type=positive_int, default=12)
    p.set_defaults(func=run, asset_func=search)
    p = commands.add_parser('get', help='Download an asset by its prefixed ID')
    p.add_argument('id')
    p.add_argument('--res', choices=['1k', '2k', '4k'])
    p.set_defaults(func=run, asset_func=get)
    p = commands.add_parser('list', help='List downloaded resources')
    p.set_defaults(func=run, asset_func=list_assets)
