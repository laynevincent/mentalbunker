import type { Map as MapLibreMap } from 'maplibre-gl';
import {
  activeDetailTier,
  overlaysForViewer,
  pointInCoverage,
  type HighZoomViewer,
} from './globe-highzoom';

export interface MapPrintSnapshot {
  dataUrl: string;
  title: string;
  lat: number;
  lon: number;
  zoom: number;
  tierLabel: string;
  projectionLabel: string;
  printedAt: string;
  scaleLabel: string;
  scaleWidthPx: number;
  canvasWidth: number;
  canvasHeight: number;
  filename: string;
}

const PRINT_ROOT_ID = 'map-print-root';
const PRINT_IFRAME_ID = 'map-print-frame';
const PRINT_IFRAME_TIMEOUT_MS = 60_000;

function formatCoord(value: number, digits = 4): string {
  return value.toFixed(digits);
}

function metersPerPixel(lat: number, zoom: number): number {
  return (156543.03392 * Math.cos((lat * Math.PI) / 180)) / 2 ** zoom;
}

function niceScaleBar(lat: number, zoom: number, targetPx = 148): { label: string; widthPx: number } {
  const mpp = Math.max(metersPerPixel(lat, zoom), 0.0001);
  const targetFeet = mpp * targetPx * 3.280839895;
  const candidates = [10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000, 2640, 5280, 10560, 26400, 52800, 105600, 264000, 528000];
  let chosen = candidates[0];
  for (const feet of candidates) {
    if (feet <= targetFeet) chosen = feet;
  }
  const widthPx = Math.max(48, Math.round(chosen / 3.280839895 / mpp));
  const label = chosen >= 5280 ? `${(chosen / 5280).toFixed(chosen % 5280 === 0 ? 0 : 1)} mi` : `${chosen} ft`;
  return { label, widthPx };
}

function defaultTitle(map: MapLibreMap, root: HTMLElement, viewer: HighZoomViewer): string {
  const pressed = root.querySelector<HTMLButtonElement>('[data-maxzoom-jump][aria-pressed="true"]');
  if (pressed?.textContent) return pressed.textContent.trim();
  const jump = root.querySelector<HTMLButtonElement>('[data-map-jump][aria-pressed="true"]');
  if (jump?.textContent && jump.dataset.mapJump !== 'reset') return jump.textContent.trim();

  const center = map.getCenter();
  const zoom = map.getZoom();
  for (const overlay of overlaysForViewer(viewer).slice().reverse()) {
    if (zoom + 1e-6 < overlay.overlayMinZoom) continue;
    const box = overlay.coverageBoxes.find((item) => pointInCoverage(center.lng, center.lat, [item]));
    if (box) return box.label;
  }
  return viewer === 'texas' ? 'Texas' : 'World Globe';
}

function projectionLabel(map: MapLibreMap, root: HTMLElement): string {
  const fromDom = root.querySelector<HTMLElement>('[data-map-projection]')?.textContent?.trim();
  if (fromDom) return fromDom;
  const projection = map.getProjection?.();
  const type = typeof projection === 'object' && projection && 'type' in projection ? String(projection.type) : '';
  return type === 'globe' ? '3D Globe' : 'Flat Mercator';
}

function canvasLooksBlank(source: HTMLCanvasElement): boolean {
  const probe = document.createElement('canvas');
  probe.width = 32;
  probe.height = 32;
  const ctx = probe.getContext('2d');
  if (!ctx) return false;
  ctx.drawImage(source, 0, 0, 32, 32);
  const pixels = ctx.getImageData(0, 0, 32, 32).data;
  let opaque = 0;
  let varied = 0;
  const first = `${pixels[0]},${pixels[1]},${pixels[2]},${pixels[3]}`;
  for (let i = 0; i < pixels.length; i += 4) {
    if (pixels[i + 3] > 8) opaque += 1;
    if (`${pixels[i]},${pixels[i + 1]},${pixels[i + 2]},${pixels[i + 3]}` !== first) varied += 1;
  }
  return opaque < 8 || varied < 4;
}

async function waitForRender(map: MapLibreMap): Promise<void> {
  await new Promise<void>((resolve) => {
    const done = () => resolve();
    map.once('render', done);
    map.triggerRepaint();
    window.setTimeout(done, 1200);
  });
}

export function escapePrintHtml(value: string): string {
  return value
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function sheetTitle(title: string): string {
  return title.trim() || 'Custom Map Print';
}

function scaleBarPercent(snapshot: MapPrintSnapshot): string {
  const canvasWidth = Math.max(snapshot.canvasWidth, 1);
  const percent = Math.max(8, Math.min(42, (snapshot.scaleWidthPx / canvasWidth) * 100));
  return `${percent.toFixed(2)}%`;
}

export async function captureMapPng(map: MapLibreMap): Promise<string> {
  if (!map.loaded()) {
    await new Promise<void>((resolve) => map.once('idle', () => resolve()));
  }
  await waitForRender(map);
  let dataUrl = map.getCanvas().toDataURL('image/png');
  if (canvasLooksBlank(map.getCanvas())) {
    await waitForRender(map);
    dataUrl = map.getCanvas().toDataURL('image/png');
  }
  if (canvasLooksBlank(map.getCanvas()) || dataUrl.length < 2000) {
    throw new Error('The map canvas capture was blank. Wait for the tiles to finish drawing, then try Print View again.');
  }
  return dataUrl;
}

export async function buildPrintSnapshot(
  map: MapLibreMap,
  root: HTMLElement,
  viewer: HighZoomViewer,
): Promise<MapPrintSnapshot> {
  const dataUrl = await captureMapPng(map);
  const canvas = map.getCanvas();
  const center = map.getCenter();
  const zoom = map.getZoom();
  const tier = activeDetailTier(center.lng, center.lat, zoom, viewer);
  const scale = niceScaleBar(center.lat, zoom);
  const lat = Number(center.lat.toFixed(4));
  const lon = Number(center.lng.toFixed(4));
  return {
    dataUrl,
    title: defaultTitle(map, root, viewer),
    lat,
    lon,
    zoom,
    tierLabel: tier.label,
    projectionLabel: projectionLabel(map, root),
    printedAt: new Date().toLocaleString('en-US', { dateStyle: 'medium', timeStyle: 'short' }),
    scaleLabel: scale.label,
    scaleWidthPx: scale.widthPx,
    canvasWidth: canvas.width,
    canvasHeight: canvas.height,
    filename: `mental-bunker-map-z${zoom.toFixed(1)}-${formatCoord(lat)}-${formatCoord(lon)}.png`,
  };
}

export function downloadSnapshotPng(snapshot: MapPrintSnapshot) {
  const link = document.createElement('a');
  link.href = snapshot.dataUrl;
  link.download = snapshot.filename;
  document.body.appendChild(link);
  link.click();
  link.remove();
}

const PRINT_DOCUMENT_CSS = `
  @page { size: letter landscape; margin: 0.35in; }
  html, body {
    margin: 0;
    padding: 0;
    width: 100%;
    height: 100%;
    overflow: hidden;
    background: #fff;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }
  .sheet {
    height: 7.7in;
    max-height: 7.7in;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    gap: 8pt;
    page-break-inside: avoid;
    break-inside: avoid;
    color: #1c2329;
    font-family: "IBM Plex Sans", "Segoe UI", Helvetica, Arial, sans-serif;
  }
  .kicker {
    margin: 0;
    font-family: "IBM Plex Mono", ui-monospace, Consolas, monospace;
    font-size: 8.5pt;
    letter-spacing: 0.08em;
    text-transform: uppercase;
    color: #245682;
  }
  h1 {
    margin: 1pt 0 0;
    font-size: 16pt;
    line-height: 1.1;
    text-transform: uppercase;
  }
  .meta {
    display: flex;
    flex-wrap: nowrap;
    align-items: stretch;
    gap: 6pt;
    margin: 0;
  }
  .meta div {
    flex: 1 1 0;
    min-width: 0;
    border: 0.6pt solid #cbd5e1;
    padding: 3pt 5pt;
  }
  .meta dt {
    margin: 0;
    font-family: "IBM Plex Mono", ui-monospace, Consolas, monospace;
    font-size: 7pt;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    color: #4b5560;
  }
  .meta dd {
    margin: 1pt 0 0;
    font-size: 8pt;
    line-height: 1.15;
    white-space: normal;
    overflow-wrap: anywhere;
  }
  .meta div:nth-child(3) { flex: 1.6 1 0; }
  .frame {
    flex: 1 1 auto;
    min-height: 0;
    position: relative;
    overflow: hidden;
    border: 1pt solid #cbd5e1;
    background: #e8eef3;
  }
  .frame img {
    width: 100%;
    height: 100%;
    object-fit: contain;
    display: block;
  }
  .compass {
    position: absolute;
    top: 8pt;
    right: 8pt;
    padding: 3pt;
    background: rgba(255, 255, 255, 0.92);
    border: 0.8pt solid #1c2329;
  }
  .scale {
    position: absolute;
    left: 8pt;
    bottom: 8pt;
    display: grid;
    gap: 2pt;
    padding: 4pt 6pt;
    background: rgba(255, 255, 255, 0.92);
    border: 0.8pt solid #1c2329;
    font-family: "IBM Plex Mono", ui-monospace, Consolas, monospace;
    font-size: 8pt;
  }
  .scale span {
    display: block;
    height: 6pt;
    border: 0.8pt solid #1c2329;
    border-top: 0;
    background: linear-gradient(90deg, #1c2329 0 50%, #fff 50% 100%);
  }
  .scale em { font-style: normal; }
  footer {
    margin: 0;
    font-family: "IBM Plex Mono", ui-monospace, Consolas, monospace;
    font-size: 8pt;
    color: #4b5560;
    white-space: nowrap;
  }
`;

export function buildPrintDocumentHtml(snapshot: MapPrintSnapshot, title = snapshot.title): string {
  const heading = escapePrintHtml(sheetTitle(title));
  const center = escapePrintHtml(`${formatCoord(snapshot.lat)}, ${formatCoord(snapshot.lon)}`);
  const zoom = escapePrintHtml(`z${snapshot.zoom.toFixed(1)}`);
  const tier = escapePrintHtml(snapshot.tierLabel);
  const projection = escapePrintHtml(snapshot.projectionLabel);
  const printed = escapePrintHtml(snapshot.printedAt);
  const scaleLabel = escapePrintHtml(snapshot.scaleLabel);
  const scaleWidth = scaleBarPercent(snapshot);
  const imageSrc = snapshot.dataUrl;

  return `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <title>${heading} — Mental Bunker Map Print</title>
  <style>${PRINT_DOCUMENT_CSS}</style>
</head>
<body>
  <article class="sheet">
    <header>
      <p class="kicker">MENTAL BUNKER — CUSTOM MAP PRINT</p>
      <h1>${heading}</h1>
    </header>
    <dl class="meta">
      <div><dt>Center</dt><dd>${center}</dd></div>
      <div><dt>Zoom</dt><dd>${zoom}</dd></div>
      <div><dt>Detail</dt><dd>${tier}</dd></div>
      <div><dt>Projection</dt><dd>${projection}</dd></div>
      <div><dt>Printed</dt><dd>${printed}</dd></div>
    </dl>
    <div class="frame">
      <img data-print-image alt="Captured map view" src="${imageSrc}" />
      <div class="compass" aria-hidden="true">
        <svg viewBox="0 0 48 72" width="28" height="42">
          <polygon points="24,4 34,40 24,34 14,40" fill="#1c2329"></polygon>
          <polygon points="24,68 34,40 24,46 14,40" fill="#8a939c"></polygon>
          <text x="24" y="22" text-anchor="middle" font-size="11" font-family="IBM Plex Sans, sans-serif" fill="#fff">N</text>
        </svg>
      </div>
      <div class="scale">
        <span style="width:${scaleWidth}"></span>
        <em>${scaleLabel}</em>
      </div>
    </div>
    <footer>mentalbunker.com · © OpenStreetMap contributors · Natural Earth</footer>
  </article>
</body>
</html>`;
}

function removePrintIframe() {
  document.getElementById(PRINT_IFRAME_ID)?.remove();
}

async function waitForDecodedImage(image: HTMLImageElement | null): Promise<void> {
  if (!image) throw new Error('The print sheet image is missing.');
  if (!image.complete || image.naturalWidth < 1) {
    await new Promise<void>((resolve, reject) => {
      image.onload = () => resolve();
      image.onerror = () => reject(new Error('The captured map image failed to load for printing.'));
    });
  }
  if (typeof image.decode === 'function') {
    await image.decode();
  }
  if (image.naturalWidth < 1) {
    throw new Error('The captured map image failed to decode for printing.');
  }
}

export async function printSnapshotViaIframe(
  snapshot: MapPrintSnapshot,
  title = snapshot.title,
): Promise<void> {
  removePrintIframe();

  const iframe = document.createElement('iframe');
  iframe.id = PRINT_IFRAME_ID;
  iframe.setAttribute('data-map-print-frame', '');
  iframe.setAttribute('aria-hidden', 'true');
  iframe.setAttribute('tabindex', '-1');
  iframe.style.position = 'fixed';
  iframe.style.width = '0';
  iframe.style.height = '0';
  iframe.style.border = '0';
  document.body.appendChild(iframe);

  const doc = iframe.contentDocument;
  const win = iframe.contentWindow;
  if (!doc || !win) {
    iframe.remove();
    throw new Error('Could not create the print frame.');
  }

  doc.open();
  doc.write(buildPrintDocumentHtml(snapshot, title));
  doc.close();

  try {
    await waitForDecodedImage(doc.querySelector<HTMLImageElement>('[data-print-image]'));
  } catch (error) {
    iframe.remove();
    throw error;
  }

  iframe.dataset.ready = 'true';

  let cleaned = false;
  const cleanup = () => {
    if (cleaned) return;
    cleaned = true;
    win.removeEventListener('afterprint', onAfterPrint);
    window.removeEventListener('afterprint', onAfterPrint);
    iframe.remove();
  };
  const onAfterPrint = () => {
    window.setTimeout(cleanup, 1000);
  };
  win.addEventListener('afterprint', onAfterPrint);
  window.addEventListener('afterprint', onAfterPrint);
  window.setTimeout(cleanup, PRINT_IFRAME_TIMEOUT_MS);

  win.focus();
  win.print();
}

function ensurePrintRoot(): HTMLElement {
  let root = document.getElementById(PRINT_ROOT_ID);
  if (root) return root;
  root = document.createElement('div');
  root.id = PRINT_ROOT_ID;
  root.className = 'map-print-root';
  root.hidden = true;
  root.innerHTML = `
    <div class="map-print-chrome">
      <label>
        Sheet title
        <input type="text" data-print-title maxlength="80" />
      </label>
      <div class="map-print-actions">
        <button type="button" data-print-now>Print</button>
        <button type="button" data-print-save>Save PNG</button>
        <button type="button" data-print-close>Close</button>
      </div>
    </div>
    <article class="map-print-sheet">
      <header class="map-print-hd">
        <p class="map-print-kicker">Mental Bunker — Custom Map Print</p>
        <h1 data-print-heading>World Globe</h1>
      </header>
      <dl class="map-print-meta">
        <div><dt>Center</dt><dd data-print-center></dd></div>
        <div><dt>Zoom</dt><dd data-print-zoom></dd></div>
        <div><dt>Detail</dt><dd data-print-tier></dd></div>
        <div><dt>Projection</dt><dd data-print-projection></dd></div>
        <div><dt>Printed</dt><dd data-print-date></dd></div>
      </dl>
      <div class="map-print-frame">
        <img data-print-image alt="Captured map view" />
        <div class="map-print-compass" aria-hidden="true">
          <svg viewBox="0 0 48 72" width="36" height="54">
            <polygon points="24,4 34,40 24,34 14,40" fill="#1c2329"></polygon>
            <polygon points="24,68 34,40 24,46 14,40" fill="#8a939c"></polygon>
            <text x="24" y="22" text-anchor="middle" font-size="11" font-family="IBM Plex Sans, sans-serif" fill="#fff">N</text>
          </svg>
        </div>
        <div class="map-print-scale">
          <span data-print-scale-bar></span>
          <em data-print-scale-label></em>
        </div>
      </div>
      <footer class="map-print-ft">mentalbunker.com · © OpenStreetMap contributors · Natural Earth</footer>
    </article>
  `;
  document.body.appendChild(root);
  return root;
}

function fillPrintRoot(root: HTMLElement, snapshot: MapPrintSnapshot) {
  const titleInput = root.querySelector<HTMLInputElement>('[data-print-title]');
  const heading = root.querySelector<HTMLElement>('[data-print-heading]');
  const image = root.querySelector<HTMLImageElement>('[data-print-image]');
  if (titleInput) titleInput.value = snapshot.title;
  if (heading) heading.textContent = snapshot.title;
  const center = root.querySelector('[data-print-center]');
  if (center) center.textContent = `${formatCoord(snapshot.lat)}, ${formatCoord(snapshot.lon)}`;
  const zoom = root.querySelector('[data-print-zoom]');
  if (zoom) zoom.textContent = `z${snapshot.zoom.toFixed(1)}`;
  const tier = root.querySelector('[data-print-tier]');
  if (tier) tier.textContent = snapshot.tierLabel;
  const projection = root.querySelector('[data-print-projection]');
  if (projection) projection.textContent = snapshot.projectionLabel;
  const date = root.querySelector('[data-print-date]');
  if (date) date.textContent = snapshot.printedAt;
  const scaleBar = root.querySelector<HTMLElement>('[data-print-scale-bar]');
  if (scaleBar) scaleBar.style.width = `${snapshot.scaleWidthPx}px`;
  const scaleLabel = root.querySelector('[data-print-scale-label]');
  if (scaleLabel) scaleLabel.textContent = snapshot.scaleLabel;
  if (image) image.src = snapshot.dataUrl;
}

function currentSheetTitle(root: HTMLElement, snapshot: MapPrintSnapshot): string {
  const titleInput = root.querySelector<HTMLInputElement>('[data-print-title]');
  return sheetTitle(titleInput?.value || snapshot.title);
}

function bindPrintRoot(root: HTMLElement, snapshotRef: { current: MapPrintSnapshot | null }) {
  if (root.dataset.bound === 'true') return;
  root.dataset.bound = 'true';
  const titleInput = root.querySelector<HTMLInputElement>('[data-print-title]');
  const heading = root.querySelector<HTMLElement>('[data-print-heading]');
  titleInput?.addEventListener('input', () => {
    if (heading) heading.textContent = titleInput.value.trim() || 'Custom Map Print';
  });
  root.querySelector('[data-print-now]')?.addEventListener('click', async () => {
    const snapshot = snapshotRef.current;
    if (!snapshot) return;
    const button = root.querySelector<HTMLButtonElement>('[data-print-now]');
    if (button) button.disabled = true;
    try {
      await printSnapshotViaIframe(snapshot, currentSheetTitle(root, snapshot));
    } catch (error) {
      const message = error instanceof Error ? error.message : 'Print failed.';
      window.alert(message);
    } finally {
      if (button) button.disabled = false;
    }
  });
  root.querySelector('[data-print-save]')?.addEventListener('click', () => {
    if (snapshotRef.current) downloadSnapshotPng(snapshotRef.current);
  });
  root.querySelector('[data-print-close]')?.addEventListener('click', () => {
    root.hidden = true;
    document.body.classList.remove('map-print-open');
  });
}

export async function openPrintView(
  map: MapLibreMap,
  host: HTMLElement,
  viewer: HighZoomViewer,
): Promise<MapPrintSnapshot> {
  const snapshot = await buildPrintSnapshot(map, host, viewer);
  const root = ensurePrintRoot();
  const snapshotRef = ((root as HTMLElement & { snapshotRef?: { current: MapPrintSnapshot | null } }).snapshotRef ??= {
    current: null,
  });
  snapshotRef.current = snapshot;
  bindPrintRoot(root, snapshotRef);
  fillPrintRoot(root, snapshot);
  root.hidden = false;
  document.body.classList.add('map-print-open');

  const image = root.querySelector<HTMLImageElement>('[data-print-image]');
  await new Promise<void>((resolve, reject) => {
    if (!image) {
      reject(new Error('Print preview image is missing.'));
      return;
    }
    if (image.complete && image.naturalWidth > 0) {
      resolve();
      return;
    }
    image.onload = () => resolve();
    image.onerror = () => reject(new Error('The captured map image failed to load for printing.'));
  });

  return snapshot;
}

export function bindMapPrintControls(map: MapLibreMap, host: HTMLElement, viewer: HighZoomViewer) {
  const printButtons = host.querySelectorAll<HTMLButtonElement>('[data-map-print]');
  const saveButtons = host.querySelectorAll<HTMLButtonElement>('[data-map-save-png]');

  printButtons.forEach((button) => {
    button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        await openPrintView(map, host, viewer);
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Print View failed.';
        window.alert(message);
      } finally {
        button.disabled = false;
      }
    });
  });

  saveButtons.forEach((button) => {
    button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        const snapshot = await buildPrintSnapshot(map, host, viewer);
        downloadSnapshotPng(snapshot);
      } catch (error) {
        const message = error instanceof Error ? error.message : 'Save PNG failed.';
        window.alert(message);
      } finally {
        button.disabled = false;
      }
    });
  });
}

export const MAP_PRINT_CONTEXT = { preserveDrawingBuffer: true } as const;
