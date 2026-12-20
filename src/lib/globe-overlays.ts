import { layers, type Flavor } from '@protomaps/basemaps';
import type { HighZoomOverlay } from './globe-highzoom';

type StyleLayer = ReturnType<typeof layers>[number];

export const MAP_ATTRIBUTION =
  '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL) · Protomaps (BSD) · Mental Bunker';

export function pmtilesVectorSource(
  url: string,
  options: {
    minzoom?: number;
    maxzoom?: number;
    bounds?: [number, number, number, number];
  } = {},
) {
  const source: {
    type: 'vector';
    url: string;
    attribution: string;
    minzoom?: number;
    maxzoom?: number;
    bounds?: [number, number, number, number];
  } = {
    type: 'vector',
    url: `pmtiles://${url}`,
    attribution: MAP_ATTRIBUTION,
  };
  if (options.minzoom != null) source.minzoom = options.minzoom;
  if (options.maxzoom != null) source.maxzoom = options.maxzoom;
  if (options.bounds) source.bounds = options.bounds;
  return source;
}

export function overlaySources(overlays: HighZoomOverlay[]) {
  return Object.fromEntries(
    overlays.map((overlay) => [
      overlay.sourceId,
      pmtilesVectorSource(overlay.url, {
        minzoom: overlay.sourceMinZoom,
        maxzoom: overlay.sourceMaxZoom,
        bounds: overlay.bounds,
      }),
    ]),
  );
}

function withOpaqueFill(layer: StyleLayer): StyleLayer {
  if (layer.type !== 'fill') return layer;
  if (layer.id !== 'earth' && layer.id !== 'water' && !layer.id.endsWith('__earth') && !layer.id.endsWith('__water')) {
    return layer;
  }
  return {
    ...layer,
    paint: {
      ...layer.paint,
      'fill-opacity': 1,
    },
  };
}

/** Overlay Protomaps layers above a coarser base. Background is skipped so the rest of the map stays visible. */
export function overlayStyleLayers(
  overlay: HighZoomOverlay,
  flavor: Flavor,
): StyleLayer[] {
  return layers(overlay.sourceId, flavor, { lang: 'en' })
    .filter((layer) => layer.type !== 'background')
    .map((layer) => {
      const minzoom =
        layer.id === 'address_label' && overlay.addressMinZoom != null
          ? overlay.addressMinZoom
          : Math.max(layer.minzoom ?? 0, overlay.overlayMinZoom);
      const next: StyleLayer = {
        ...layer,
        id: `${overlay.sourceId}__${layer.id}`,
        minzoom,
      };
      return withOpaqueFill(next);
    });
}

export function stackedOverlayLayers(overlays: HighZoomOverlay[], flavor: Flavor): StyleLayer[] {
  return overlays.flatMap((overlay) => overlayStyleLayers(overlay, flavor));
}
