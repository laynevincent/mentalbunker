import registry from '../data/globe-highzoom-layers.json';

export type BBox = [number, number, number, number];
export type HighZoomViewer = 'world' | 'texas';
export type HighZoomTier = 'global-base' | 'statewide' | 'metro-maxzoom';

export interface CoverageBox {
  id: string;
  label: string;
  bbox: BBox;
}

export interface HighZoomJump {
  id: string;
  label: string;
  center: [number, number];
  zoom: number;
}

export interface HighZoomBase {
  id: string;
  sourceId: string;
  label: string;
  tier: 'global-base';
  url: string;
  filename: string;
  minzoom: number;
  maxzoom: number;
}

export interface HighZoomOverlay {
  id: string;
  sourceId: string;
  label: string;
  tier: Exclude<HighZoomTier, 'global-base'>;
  url: string;
  filename: string;
  manifestUrl?: string;
  minzoom: number;
  maxzoom: number;
  sourceMinZoom: number;
  sourceMaxZoom: number;
  overlayMinZoom: number;
  addressMinZoom?: number;
  bounds: BBox;
  coverageBoxes: CoverageBox[];
  quickJumps: HighZoomJump[];
  viewers: HighZoomViewer[];
  bytes: number;
  sizeLabel: string;
  sha256: string;
}

export interface GlobeHighZoomRegistry {
  viewerMaxZoom: number;
  base: HighZoomBase;
  overlays: HighZoomOverlay[];
}

export interface ActiveDetailTier {
  id: string;
  label: string;
  tier: HighZoomTier;
}

export const globeHighZoomRegistry = registry as GlobeHighZoomRegistry;
export const GLOBE_VIEWER_MAX_ZOOM = globeHighZoomRegistry.viewerMaxZoom;
export const texasStatewideOverlay = overlayById('texas-statewide');
export const texasCitiesMaxZoomPack = (() => {
  const pack = overlayById('texas-cities-maxzoom');
  if (!pack.manifestUrl) {
    throw new Error('texas-cities-maxzoom overlay is missing manifestUrl');
  }
  return { ...pack, manifestUrl: pack.manifestUrl };
})();

export function overlayById(id: string): HighZoomOverlay {
  const overlay = globeHighZoomRegistry.overlays.find((item) => item.id === id);
  if (!overlay) throw new Error(`Unknown high-zoom overlay: ${id}`);
  return overlay;
}

export function overlaysForViewer(viewer: HighZoomViewer): HighZoomOverlay[] {
  return globeHighZoomRegistry.overlays
    .filter((overlay) => overlay.viewers.includes(viewer))
    .slice()
    .sort((a, b) => a.overlayMinZoom - b.overlayMinZoom);
}

export function maxZoomJumpsForViewer(viewer: HighZoomViewer): HighZoomJump[] {
  return overlaysForViewer(viewer).flatMap((overlay) => overlay.quickJumps);
}

export function pointInBounds(lng: number, lat: number, bounds: BBox): boolean {
  return lng >= bounds[0] && lng <= bounds[2] && lat >= bounds[1] && lat <= bounds[3];
}

export function pointInCoverage(lng: number, lat: number, boxes: CoverageBox[]): boolean {
  return boxes.some((box) => pointInBounds(lng, lat, box.bbox));
}

/** Pick the highest overlay whose zoom and coverage boxes contain the map center. */
export function activeDetailTier(
  lng: number,
  lat: number,
  zoom: number,
  viewer: HighZoomViewer = 'world',
): ActiveDetailTier {
  const overlays = overlaysForViewer(viewer)
    .slice()
    .sort((a, b) => b.overlayMinZoom - a.overlayMinZoom);

  for (const overlay of overlays) {
    if (zoom + 1e-6 < overlay.overlayMinZoom) continue;
    if (pointInCoverage(lng, lat, overlay.coverageBoxes)) {
      return { id: overlay.id, label: overlay.label, tier: overlay.tier };
    }
  }

  if (viewer === 'texas') {
    return {
      id: texasStatewideOverlay.id,
      label: texasStatewideOverlay.label,
      tier: texasStatewideOverlay.tier,
    };
  }

  return {
    id: globeHighZoomRegistry.base.id,
    label: globeHighZoomRegistry.base.label,
    tier: globeHighZoomRegistry.base.tier,
  };
}
