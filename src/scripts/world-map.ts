import { layers, namedFlavor, type Flavor } from '@protomaps/basemaps';
import {
  AttributionControl,
  FullscreenControl,
  Map,
  Marker,
  NavigationControl,
  ScaleControl,
  addProtocol,
  setWorkerUrl,
  type Map as MapLibreMap,
} from 'maplibre-gl';
import { Protocol } from 'pmtiles';
import 'maplibre-gl/dist/maplibre-gl.css';
import workerUrl from 'maplibre-gl/dist/maplibre-gl-worker.mjs?worker&url';
import { worldJumps, worldLiveStates, worldPmtilesUrl, worldStart } from '../lib/world-maps';

setWorkerUrl(workerUrl);

const SOURCE_ID = 'protomaps';
const MARKER_MIN_ZOOM = 4.2;
const stateMarkers: HTMLElement[] = [];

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
  const zoomEls = root.querySelectorAll<HTMLElement>('[data-map-zoom]');
  const cursorEl = root.querySelector<HTMLElement>('[data-map-cursor]');
  const paintZoom = () => {
    const label = map.getZoom().toFixed(1);
    zoomEls.forEach((el) => {
      el.textContent = label;
    });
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

function setPressed(root: HTMLElement, selector: string, active: Element | null) {
  root.querySelectorAll(selector).forEach((node) => {
    node.setAttribute('aria-pressed', node === active ? 'true' : 'false');
  });
}

function applyProjection(map: MapLibreMap, root: HTMLElement, type: 'globe' | 'mercator') {
  map.setProjection({ type });
  const canvas = root.querySelector<HTMLElement>('[data-map-canvas]');
  if (canvas) canvas.dataset.projection = type;
  const frame = root.querySelector<HTMLElement>('.map-frame');
  if (frame) frame.dataset.projection = type;
  const projEl = root.querySelector<HTMLElement>('[data-map-projection]');
  if (projEl) projEl.textContent = type === 'globe' ? '3D Globe' : 'Flat Mercator';
  root.querySelectorAll<HTMLButtonElement>('[data-projection]').forEach((button) => {
    button.setAttribute('aria-pressed', button.dataset.projection === type ? 'true' : 'false');
  });
}

function bindProjection(map: MapLibreMap, root: HTMLElement) {
  root.querySelectorAll<HTMLButtonElement>('[data-projection]').forEach((button) => {
    button.addEventListener('click', () => {
      const type = button.dataset.projection === 'mercator' ? 'mercator' : 'globe';
      applyProjection(map, root, type);
    });
  });
}

function bindJumps(map: MapLibreMap, root: HTMLElement) {
  root.querySelectorAll<HTMLButtonElement>('[data-map-jump]').forEach((button) => {
    button.addEventListener('click', () => {
      const id = button.dataset.mapJump;
      const jump = worldJumps.find((item) => item.id === id);
      if (!jump) return;
      setPressed(root, '[data-map-jump]', button);
      if (id === 'reset') {
        applyProjection(map, root, 'globe');
      }
      map.flyTo({ center: jump.center, zoom: jump.zoom, essential: true });
    });
  });
}

function syncMarkerVisibility(map: MapLibreMap) {
  const show = map.getZoom() >= MARKER_MIN_ZOOM;
  stateMarkers.forEach((marker) => {
    marker.hidden = !show;
  });
}

function addStateMarkers(map: MapLibreMap) {
  worldLiveStates.forEach((state) => {
    const marker = document.createElement('a');
    marker.className = 'world-state-marker';
    marker.href = state.href;
    marker.title = `${state.name} street map, zoom 0–14`;
    marker.setAttribute('aria-label', `Open the ${state.name} street map, printable atlas, and USGS topos`);
    marker.innerHTML = `<span class="abbr">${state.abbr}</span>`;
    new Marker({ element: marker, anchor: 'center' }).setLngLat(state.center).addTo(map);
    stateMarkers.push(marker);
  });
  syncMarkerVisibility(map);
  map.on('zoom', () => syncMarkerVisibility(map));
}

export async function mountWorldMap(root: HTMLElement) {
  const canvas = root.querySelector<HTMLElement>('[data-map-canvas]');
  if (!canvas) return;

  setStatus(root, 'loading', 'Checking the worldwide PMTiles archive on the downloads host…');

  const protocol = new Protocol();
  addProtocol('pmtiles', protocol.tile);

  const reachable = await archiveReachable(worldPmtilesUrl);
  if (!reachable) {
    setStatus(
      root,
      'error',
      'The live globe could not load world-z0-10.pmtiles. If you are offline, or the R2 object is not on the downloads host yet, use the download card below. The canvas will fill in once the archive is reachable over HTTP Range requests.',
    );
  }

  const origin = window.location.origin;
  const map = new Map({
    container: canvas,
    style: {
      version: 8,
      projection: { type: 'globe' },
      glyphs: `${origin}/maps/basemaps/fonts/{fontstack}/{range}.pbf`,
      sprite: `${origin}/maps/basemaps/sprites/v4/light`,
      sources: {
        [SOURCE_ID]: {
          type: 'vector',
          url: `pmtiles://${worldPmtilesUrl}`,
          attribution:
            '© <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors (ODbL) · Protomaps (BSD) · Mental Bunker',
        },
      },
      layers: layers(SOURCE_ID, workshopFlavor(), { lang: 'en' }),
      sky: {
        'atmosphere-blend': ['interpolate', ['linear'], ['zoom'], 0, 1, 5, 1, 7, 0],
      },
      light: {
        anchor: 'map',
        position: [1.5, 90, 80],
      },
    },
    center: worldStart.center,
    zoom: worldStart.zoom,
    minZoom: 0,
    maxZoom: 14,
    attributionControl: false,
    cooperativeGestures: false,
  });

  map.addControl(new NavigationControl({ visualizePitch: true }), 'top-right');
  map.addControl(new FullscreenControl(), 'top-right');
  map.addControl(new ScaleControl({ maxWidth: 140, unit: 'imperial' }), 'bottom-left');
  map.addControl(
    new AttributionControl({
      compact: true,
      customAttribution: 'Worldwide preview · no third-party tile API',
    }),
    'bottom-right',
  );

  bindReadout(map, root);
  bindProjection(map, root);
  bindJumps(map, root);

  const syncSize = () => map.resize();
  syncSize();
  requestAnimationFrame(syncSize);

  let markersAdded = false;
  const onStyleReady = () => {
    applyProjection(map, root, 'globe');
    if (!markersAdded) {
      addStateMarkers(map);
      markersAdded = true;
    }
    syncSize();
    if (reachable) {
      setStatus(root, 'ready', 'World globe ready.');
    }
  };

  map.once('style.load', onStyleReady);

  map.on('error', (event) => {
    const message = event.error?.message || 'The map style or tile archive reported an error.';
    if (!reachable) return;
    setStatus(
      root,
      'error',
      `${message} If the downloads host is blocked, the download card below still works.`,
    );
  });

  window.addEventListener('resize', () => map.resize());
}

const root = document.querySelector<HTMLElement>('[data-world-map]');
if (root) {
  mountWorldMap(root).catch((error: unknown) => {
    const message = error instanceof Error ? error.message : 'The globe viewer failed to start.';
    setStatus(root, 'error', message);
  });
}
