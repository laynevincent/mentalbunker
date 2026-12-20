import { layers, namedFlavor, type Flavor } from '@protomaps/basemaps';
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
import type { MapJump } from '../data/state-maps';

setWorkerUrl(workerUrl);

const SOURCE_ID = 'protomaps';

interface StateMapConfig {
  stateName: string;
  pmtilesUrl: string;
  pmtilesFilename: string;
  bounds: [number, number, number, number];
  minZoom: number;
  jumps: MapJump[];
}

function workshopFlavor(): Flavor {
  const light = namedFlavor('light');
  return {
    ...light,
    background: '#d5dee6',
    earth: '#f2f3ef',
    park_a: '#d5e0d4',
    park_b: '#c5d5c4',
    hospital: '#efe4dc',
    industrial: '#e4e6e2',
    school: '#efe8d8',
    wood_a: '#d3ddd0',
    wood_b: '#c3d1be',
    pedestrian: '#eceae3',
    scrub_a: '#d7ddd0',
    scrub_b: '#c9d3c0',
    sand: '#ebe4d2',
    beach: '#efe6cc',
    water: '#8fb0cc',
    buildings: '#d5d2c8',
    highway: '#d97706',
    highway_casing_early: '#1c2329',
    highway_casing_late: '#1c2329',
    bridges_highway: '#d97706',
    bridges_highway_casing: '#1c2329',
    tunnel_highway: '#c4842a',
    major: '#ffffff',
    major_casing_early: '#245682',
    major_casing_late: '#245682',
    minor_b: '#ffffff',
    minor_casing: '#c9ccc4',
    railway: '#4b5560',
    boundaries: '#245682',
    city_label: '#1c2329',
    city_label_halo: '#f2f3ef',
    state_label: '#245682',
    state_label_halo: '#f2f3ef',
    country_label: '#1c2329',
    ocean_label: '#245682',
    roads_label_major: '#1c2329',
    roads_label_major_halo: '#fbfcfb',
    roads_label_minor: '#4b5560',
    roads_label_minor_halo: '#fbfcfb',
    subplace_label: '#4b5560',
    subplace_label_halo: '#f2f3ef',
  };
}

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
  const cursorEl = root.querySelector<HTMLElement>('[data-map-cursor]');
  const paintZoom = () => {
    if (zoomEl) zoomEl.textContent = map.getZoom().toFixed(1);
  };
  paintZoom();
  map.on('zoom', paintZoom);
  map.on('mousemove', (event) => {
    if (!cursorEl) return;
    cursorEl.textContent = `${formatCoord(event.lngLat.lat, 'N', 'S')}  ${formatCoord(event.lngLat.lng, 'E', 'W')}`;
  });
  map.on('mouseout', () => {
    if (cursorEl) cursorEl.textContent = 'Move the pointer over the map';
  });
}

function bindJumps(map: MapLibreMap, root: HTMLElement, jumps: MapJump[]) {
  root.querySelectorAll<HTMLButtonElement>('[data-map-jump]').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.dataset.mapJump;
      const jump = jumps.find((item) => item.id === id);
      if (!jump) return;
      root.querySelectorAll('[data-map-jump]').forEach((other) => {
        other.setAttribute('aria-pressed', other === button ? 'true' : 'false');
      });
      map.flyTo({ center: jump.center, zoom: jump.zoom, essential: true });
    });
  });
}

function readConfig(root: HTMLElement): StateMapConfig | undefined {
  const node = root.querySelector('[data-state-map-config]');
  if (!node?.textContent) return undefined;
  return JSON.parse(node.textContent) as StateMapConfig;
}

export async function mountStateMap(root: HTMLElement) {
  const canvas = root.querySelector<HTMLElement>('[data-map-canvas]');
  const config = readConfig(root);
  if (!canvas || !config || config.jumps.length === 0) return;

  const paddedBounds: [[number, number], [number, number]] = [
    [config.bounds[0] - 0.55, config.bounds[1] - 0.4],
    [config.bounds[2] + 0.55, config.bounds[3] + 0.4],
  ];
  const start = config.jumps[0];

  setStatus(root, 'loading', `Checking the ${config.stateName} PMTiles archive on the downloads host…`);

  const protocol = new Protocol();
  addProtocol('pmtiles', protocol.tile);

  const reachable = await archiveReachable(config.pmtilesUrl);
  if (!reachable) {
    setStatus(
      root,
      'error',
      `The live street map could not load ${config.pmtilesFilename}. If you are offline, or the R2 object is not on the downloads host yet, use the Tier 1 atlas PDF and the download cards below. The canvas will fill in once the archive is reachable over HTTP Range requests.`,
    );
  }

  const origin = window.location.origin;
  const map = new Map({
    container: canvas,
    style: {
      version: 8,
      glyphs: `${origin}/maps/basemaps/fonts/{fontstack}/{range}.pbf`,
      sprite: `${origin}/maps/basemaps/sprites/v4/light`,
      sources: {
        [SOURCE_ID]: {
          type: 'vector',
          url: `pmtiles://${config.pmtilesUrl}`,
          attribution:
            '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL) · Protomaps (BSD) · Mental Bunker',
        },
      },
      layers: layers(SOURCE_ID, workshopFlavor(), { lang: 'en' }),
    },
    center: start.center,
    zoom: start.zoom,
    minZoom: config.minZoom,
    maxZoom: 14,
    maxBounds: paddedBounds,
    attributionControl: false,
    cooperativeGestures: false,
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
  bindJumps(map, root, config.jumps);

  const syncSize = () => map.resize();
  syncSize();
  requestAnimationFrame(syncSize);

  map.on('load', () => {
    syncSize();
    if (reachable) {
      setStatus(root, 'ready', `${config.stateName} street map ready.`);
    }
  });

  map.on('error', (event) => {
    const message = event.error?.message || 'The map style or tile archive reported an error.';
    if (!reachable) return;
    setStatus(
      root,
      'error',
      `${message} If the downloads host is blocked, the printable atlas and the download cards below still work.`,
    );
  });

  window.addEventListener('resize', () => map.resize());
}

const root = document.querySelector<HTMLElement>('[data-state-map]');
if (root) {
  mountStateMap(root).catch((error: unknown) => {
    const message = error instanceof Error ? error.message : 'The map viewer failed to start.';
    setStatus(root, 'error', message);
  });
}
