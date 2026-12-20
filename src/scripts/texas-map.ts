import { layers } from '@protomaps/basemaps';
import {
  AttributionControl,
  FullscreenControl,
  Map,
  NavigationControl,
  ScaleControl,
  addProtocol,
  setWorkerUrl,
  type Map as MapLibreMap,
} from 'maplibre-gl';
import { Protocol } from 'pmtiles';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import {
  GLOBE_VIEWER_MAX_ZOOM,
  activeDetailTier,
  maxZoomJumpsForViewer,
  overlaysForViewer,
} from '../lib/globe-highzoom';
import { overlaySources, pmtilesVectorSource, stackedOverlayLayers } from '../lib/globe-overlays';
import { bindMapPrintControls, MAP_PRINT_CONTEXT } from '../lib/map-print';
import { workshopFlavor } from '../lib/map-flavor';
import { texasBounds, texasJumps, texasPmtilesUrl } from '../lib/maps';

setWorkerUrl(workerUrl);

const SOURCE_ID = 'protomaps';
const PADDED_BOUNDS: [[number, number], [number, number]] = [
  [texasBounds[0] - 0.55, texasBounds[1] - 0.4],
  [texasBounds[2] + 0.55, texasBounds[3] + 0.4],
];
const texasOverlays = overlaysForViewer('texas');
const texasMaxZoomJumps = maxZoomJumpsForViewer('texas');

function setStatus(root: HTMLElement, kind: 'loading' | 'ready' | 'error', message: string) {
  const status = root.querySelector<HTMLElement>('[data-map-status]');
  if (!status) return;
  status.dataset.state = kind;
  status.textContent = message;
  status.hidden = kind === 'ready';
}

function formatCoord(value: number, pos: string, neg: string): string {
  const hemi = value >= 0 ? pos : neg;
  return `${Math.abs(value).toFixed(4)}° ${hemi}`;
}

async function archiveReachable(url: string): Promise<boolean> {
  try {
    const response = await fetch(url, {
      method: 'GET',
      headers: { Range: 'bytes=0-16383' },
    });
    return response.ok || response.status === 206;
  } catch {
    return false;
  }
}

function bindReadout(map: MapLibreMap, root: HTMLElement) {
  const zoomEl = root.querySelector<HTMLElement>('[data-map-zoom]');
  const tierEl = root.querySelector<HTMLElement>('[data-map-tier]');
  const cursorEl = root.querySelector<HTMLElement>('[data-map-cursor]');
  const paint = () => {
    const zoom = map.getZoom();
    const center = map.getCenter();
    if (zoomEl) zoomEl.textContent = zoom.toFixed(1);
    if (tierEl) {
      const tier = activeDetailTier(center.lng, center.lat, zoom, 'texas');
      tierEl.textContent = tier.label;
      tierEl.dataset.tier = tier.tier;
    }
  };
  paint();
  map.on('zoom', paint);
  map.on('move', paint);
  map.on('mousemove', (event) => {
    if (!cursorEl) return;
    cursorEl.textContent = `${formatCoord(event.lngLat.lat, 'N', 'S')}  ${formatCoord(event.lngLat.lng, 'E', 'W')}`;
  });
  map.on('mouseout', () => {
    if (cursorEl) cursorEl.textContent = 'Move the pointer over the map';
  });
}

function bindJumps(map: MapLibreMap, root: HTMLElement) {
  root.querySelectorAll<HTMLButtonElement>('[data-map-jump]').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.dataset.mapJump;
      const jump = texasJumps.find((item) => item.id === id);
      if (!jump) return;
      root.querySelectorAll('[data-map-jump]').forEach((other) => {
        other.setAttribute('aria-pressed', other === button ? 'true' : 'false');
      });
      root.querySelectorAll('[data-maxzoom-jump]').forEach((other) => {
        other.setAttribute('aria-pressed', 'false');
      });
      map.flyTo({ center: jump.center, zoom: jump.zoom, essential: true });
    });
  });

  root.querySelectorAll<HTMLButtonElement>('[data-maxzoom-jump]').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.dataset.maxzoomJump;
      const jump = texasMaxZoomJumps.find((item) => item.id === id);
      if (!jump) return;
      root.querySelectorAll('[data-maxzoom-jump]').forEach((other) => {
        other.setAttribute('aria-pressed', other === button ? 'true' : 'false');
      });
      root.querySelectorAll('[data-map-jump]').forEach((other) => {
        other.setAttribute('aria-pressed', 'false');
      });
      map.flyTo({ center: jump.center, zoom: jump.zoom, essential: true });
    });
  });
}

function isIgnorableMapError(message: string): boolean {
  return /glyph|pbf|could not load|AJAXError|Not Found|404|tile/i.test(message);
}

export async function mountTexasMap(root: HTMLElement) {
  const canvas = root.querySelector<HTMLElement>('[data-map-canvas]');
  if (!canvas) return;

  setStatus(root, 'loading', 'Checking the Texas PMTiles archive on the downloads host…');

  const protocol = new Protocol();
  addProtocol('pmtiles', protocol.tile);

  const reachable = await archiveReachable(texasPmtilesUrl);
  if (!reachable) {
    setStatus(
      root,
      'error',
      'The live street map could not load texas.pmtiles. If you are offline, or the R2 object is not on the downloads host yet, use the Tier 1 atlas PDF and the download cards below. The canvas will fill in once the archive is reachable over HTTP Range requests.',
    );
  }

  const origin = window.location.origin;
  const flavor = workshopFlavor();
  const map = new Map({
    container: canvas,
    style: {
      version: 8,
      glyphs: `${origin}/maps/basemaps/fonts/{fontstack}/{range}.pbf`,
      sprite: `${origin}/maps/basemaps/sprites/v4/light`,
      sources: {
        [SOURCE_ID]: pmtilesVectorSource(texasPmtilesUrl, {
          minzoom: 0,
          maxzoom: 14,
        }),
        ...overlaySources(texasOverlays),
      },
      layers: [...layers(SOURCE_ID, flavor, { lang: 'en' }), ...stackedOverlayLayers(texasOverlays, flavor)],
    },
    center: texasJumps[0].center,
    zoom: texasJumps[0].zoom,
    minZoom: 5,
    maxZoom: GLOBE_VIEWER_MAX_ZOOM,
    maxBounds: PADDED_BOUNDS,
    attributionControl: false,
    cooperativeGestures: false,
    canvasContextAttributes: MAP_PRINT_CONTEXT,
  });

  map.addControl(new NavigationControl({ visualizePitch: false }), 'top-right');
  map.addControl(new FullscreenControl(), 'top-right');
  map.addControl(new ScaleControl({ maxWidth: 140, unit: 'imperial' }), 'bottom-left');
  map.addControl(
    new AttributionControl({
      compact: true,
      customAttribution: 'Offline preview · no third-party tile API',
    }),
    'bottom-right',
  );

  bindReadout(map, root);
  bindJumps(map, root);
  bindMapPrintControls(map, root, 'texas');

  const syncSize = () => map.resize();
  syncSize();
  requestAnimationFrame(syncSize);

  map.on('load', () => {
    syncSize();
    if (reachable) {
      setStatus(root, 'ready', 'Texas street map ready.');
    }
  });

  map.on('error', (event) => {
    const message = event.error?.message || 'The map style or tile archive reported an error.';
    if (!reachable) return;
    if (isIgnorableMapError(message)) return;
    setStatus(
      root,
      'error',
      `${message} If the downloads host is blocked, the printable atlas and the download cards below still work.`,
    );
  });

  window.addEventListener('resize', () => map.resize());
}

const root = document.querySelector<HTMLElement>('[data-texas-map]');
if (root) {
  mountTexasMap(root).catch((error: unknown) => {
    const message = error instanceof Error ? error.message : 'The map viewer failed to start.';
    setStatus(root, 'error', message);
  });
}
