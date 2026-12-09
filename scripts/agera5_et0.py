"""Export the original AgERA5 ET0 grid and daily province estimates."""
import argparse
import csv
import datetime as dt
import gzip
import hashlib
import json
import os
import shutil
from pathlib import Path
import tempfile
from urllib.request import urlopen
import zipfile

import netCDF4
import numpy as np
from pyproj import Transformer
import shapely
from shapely.geometry import shape
from shapely.ops import transform

from app.iklim_katmani import AREA, AGERA5_VERSION, CDS_DATASET, cds_ayrinti, cells_for, make_client

VARIABLE = "ReferenceET_PenmanMonteith_FAO56"
ROOT = Path(__file__).resolve().parents[1]
CENTROIDS = ROOT / "config" / "il_merkezleri.json"
EQUAL_AREA = Transformer.from_crs(4326, 6933, always_xy=True)
FIELDS = (
    "tarih", "il_plaka", "il", "et0_nokta_mm_gun", "nokta_enlem",
    "nokta_boylam", "et0_il_alan_agirlikli_mm_gun", "il_gecerli_grid_alan_payi",
)


def boundaries_and_provinces():
    catalog = json.loads(CENTROIDS.read_text(encoding="utf-8"))
    with urlopen(catalog["indirme_adresi"], timeout=45) as response:
        payload = response.read()
    digest = hashlib.sha256(payload).hexdigest()
    if digest != catalog["kaynak_sha256"]:
        raise ValueError("İl sınırı dosyası depodaki metaveri özetiyle eşleşmiyor.")
    geometries = {
        feature["properties"]["shapeName"]: feature["geometry"]
        for feature in json.loads(payload)["features"]
    }
    provinces = sorted(catalog["iller"], key=lambda province: province["plaka"])
    if {province["plaka"] for province in provinces} != set(range(1, 82)):
        raise ValueError("İl listesi 81 plaka kodunu içermiyor.")
    return provinces, geometries, digest


def grid_edges(centers):
    midpoints = (centers[1:] + centers[:-1]) / 2
    return np.concatenate((
        [centers[0] - (midpoints[0] - centers[0])],
        midpoints,
        [centers[-1] + (centers[-1] - midpoints[-1])],
    ))


def province_cells(provinces, geometries, latitudes, longitudes):
    longitude_edges, _ = EQUAL_AREA.transform(grid_edges(longitudes), np.zeros(longitudes.size + 1))
    _, latitude_edges = EQUAL_AREA.transform(np.zeros(latitudes.size + 1), grid_edges(latitudes))
    west, east = np.minimum(longitude_edges[:-1], longitude_edges[1:]), np.maximum(
        longitude_edges[:-1], longitude_edges[1:]
    )
    south, north = np.minimum(latitude_edges[:-1], latitude_edges[1:]), np.maximum(
        latitude_edges[:-1], latitude_edges[1:]
    )
    west, south = np.meshgrid(west, south)
    east, north = np.meshgrid(east, north)
    cells = shapely.box(west.ravel(), south.ravel(), east.ravel(), north.ravel())
    tree = shapely.STRtree(cells)
    points = cells_for(provinces, latitudes, longitudes)
    result = []
    for province in provinces:
        geometry = transform(EQUAL_AREA.transform, shape(geometries[province["kaynak_ad"]]))
        geometry = shapely.make_valid(geometry)
        indices = tree.query(geometry, predicate="intersects")
        overlap = shapely.area(shapely.intersection(cells[indices], geometry))
        keep = overlap > 0
        indices, overlap = indices[keep], overlap[keep]
        if not len(overlap) or geometry.area <= 0:
            raise ValueError(f"İl için geçerli ızgara kesişimi yok: {province['ad']}")
        result.append((province, points[province["plaka"]], indices, overlap, geometry.area))
    return result


def read_raster(raw_file):
    with netCDF4.Dataset("daily.nc", memory=raw_file) as dataset:
        time = dataset["time"]
        day = netCDF4.num2date(time[0], time.units, getattr(time, "calendar", "standard"))
        lat = np.asarray(dataset["lat"][:], dtype=float)
        lon = np.asarray(dataset["lon"][:], dtype=float)
        values = dataset[VARIABLE][0].astype(float).filled(np.nan)
    values[values < 0] = np.nan
    return dt.date(day.year, day.month, day.day), lat, lon, values


def number(value):
    return round(float(value), 6) if np.isfinite(value) else ""


def export_year(source, output, year):
    provinces, geometries, geometry_digest = boundaries_and_provinces()
    expected_count = (dt.date(year + 1, 1, 1) - dt.date(year, 1, 1)).days
    observed = set()
    valid_by_province = dict.fromkeys(range(1, 82), 0)
    with zipfile.ZipFile(source) as archive, gzip.open(
        output / f"agera5_et0_81il_{year}.csv.gz", "wt", encoding="utf-8", newline=""
    ) as csv_file:
        writer = csv.writer(csv_file)
        writer.writerow(FIELDS)
        for name in sorted(member for member in archive.namelist() if member.endswith(".nc")):
            date, lat, lon, values = read_raster(archive.read(name))
            if date.year != year or date in observed:
                raise ValueError(f"Beklenmeyen veya tekrar eden gün: {date}")
            if not observed:
                weights = province_cells(provinces, geometries, lat, lon)
                sample_lat, sample_lon = lat, lon
            elif not (np.array_equal(lat, sample_lat) and np.array_equal(lon, sample_lon)):
                raise ValueError(f"Yıl içinde ızgara eksenleri değişti: {date}")
            observed.add(date)
            flat = values.ravel()
            for province, (i, j, point_lat, point_lon), indices, area, total in weights:
                observations = flat[indices]
                valid = np.isfinite(observations)
                valid_area = area[valid].sum()
                mean = np.average(observations[valid], weights=area[valid]) if valid_area else np.nan
                valid_by_province[province["plaka"]] += int(valid_area > 0)
                writer.writerow((
                    date.isoformat(), province["plaka"], province["ad"], number(values[i, j]),
                    point_lat, point_lon, number(mean), number(min(1.0, valid_area / total)),
                ))
    if len(observed) != expected_count or set(valid_by_province.values()) != {expected_count}:
        raise ValueError(f"Eksik günlük alan ortalaması: {year}, {len(observed)} gün")
    metadata = {
        "kaynak": CDS_DATASET, "surum": AGERA5_VERSION, "yil": year, "gun_sayisi": expected_count,
        "il_sayisi": len(provinces), "sınır_sha256": geometry_digest, "birim": "mm/gün",
        "yontem": "EPSG:6933 eş-alan izdüşümünde il × ızgara hücresi kesişimi",
    }
    (output / f"agera5_et0_{year}_metaveri.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"{year}: {expected_count} gün × {len(provinces)} il doğrulandı.", flush=True)


def main():
    args = argparse.ArgumentParser()
    # AgERA5 1979'da başlar. 2015–2025 iş akışı aynı komutu kullanır; 1981–2014 SPEI için ayrı iş akışındadır.
    args.add_argument("--year", type=int, required=True, choices=range(1979, 2026))
    args.add_argument("--out", type=Path, required=True)
    cli = args.parse_args()
    key = os.getenv("CDSAPI_KEY", "").strip()
    if not key or any(character.isspace() for character in key):
        raise SystemExit("CDSAPI_KEY GitHub Actions secret bulunamadı veya biçimi geçersiz.")
    print(f"::add-mask::{key}", flush=True)
    os.environ["CDSAPI_KEY"] = key
    cli.out.mkdir(parents=True, exist_ok=True)
    request = {
        "variable": "reference_evapotranspiration", "version": AGERA5_VERSION, "area": AREA,
        "year": [str(cli.year)], "month": [f"{month:02d}" for month in range(1, 13)],
        "day": [f"{day:02d}" for day in range(1, 32)],
    }
    with tempfile.TemporaryDirectory() as directory:
        response = Path(directory) / "response.zip"
        try:
            make_client().retrieve(CDS_DATASET, request, str(response))
        except Exception as exc:
            detail = cds_ayrinti(exc)
            raise SystemExit(f"CDS isteği başarısız: {(str(exc) + detail).replace(key, '[masked]')}") from None
        export_year(response, cli.out, cli.year)
        shutil.move(response, cli.out / f"agera5_et0_turkiye_grid_{cli.year}.zip")


if __name__ == "__main__":
    main()
