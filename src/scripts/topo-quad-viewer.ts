interface ViewerQuad {
  slug: string;
  name: string;
  filename: string;
  pdfUrl: string;
  pdfBytes: number;
  viewUrl: string;
  width: number;
  height: number;
  publicationDate: string;
}

interface ViewerPayload {
  defaultSlug: string;
  quads: ViewerQuad[];
}

const MIN_FIT_MULTIPLIER = 1;
const MAX_FIT_MULTIPLIER = 4;
const ZOOM_STEP = 1.25;

function clamp(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

function initViewer(root: HTMLElement): void {
  const dataNode = root.querySelector('[data-topo-data]');
  const viewport = root.querySelector<HTMLElement>('[data-topo-viewport]');
  const image = root.querySelector<HTMLImageElement>('[data-topo-image]');
  const loading = root.querySelector<HTMLElement>('[data-topo-loading]');
  const stage = root.querySelector<HTMLElement>('[data-topo-stage]');
  if (!dataNode?.textContent || !viewport || !image || !stage) return;

  const payload = JSON.parse(dataNode.textContent) as ViewerPayload;
  const quads = payload.quads;
  if (quads.length === 0) return;

  const thumbs = [...root.querySelectorAll<HTMLButtonElement>('[data-quad-slug]')];
  const nameEl = root.querySelector('[data-topo-name]');
  const dateEl = root.querySelector('[data-topo-date]');
  const zoomEl = root.querySelector('[data-topo-zoom]');
  const openPdf = root.querySelector<HTMLAnchorElement>('[data-topo-open-pdf]');
  const downloadPdf = root.querySelector<HTMLAnchorElement>('[data-topo-download-pdf]');
  const openView = root.querySelector<HTMLAnchorElement>('[data-topo-open-view]');
  const prevBtn = root.querySelector<HTMLButtonElement>('[data-topo-prev]');
  const nextBtn = root.querySelector<HTMLButtonElement>('[data-topo-next]');
  const zoomInBtn = root.querySelector<HTMLButtonElement>('[data-topo-zoom-in]');
  const zoomOutBtn = root.querySelector<HTMLButtonElement>('[data-topo-zoom-out]');
  const fitBtn = root.querySelector<HTMLButtonElement>('[data-topo-fit]');
  const hundredBtn = root.querySelector<HTMLButtonElement>('[data-topo-hundred]');
  const fullBtn = root.querySelector<HTMLButtonElement>('[data-topo-full]');

  let index = Math.max(
    0,
    quads.findIndex((quad) => quad.slug === payload.defaultSlug),
  );
  let scale = 1;
  let tx = 0;
  let ty = 0;
  let fitScale = 1;
  let dragging = false;
  let lastX = 0;
  let lastY = 0;
  let pinchStartDist = 0;
  let pinchStartScale = 1;
  const pointers = new Map<number, { x: number; y: number }>();
  let loadToken = 0;

  const current = () => quads[index] ?? quads[0];

  function imageSize(): { w: number; h: number } {
    return {
      w: image.naturalWidth || current().width,
      h: image.naturalHeight || current().height,
    };
  }

  function computeFitScale(): number {
    const { w, h } = imageSize();
    const vw = viewport.clientWidth;
    const vh = viewport.clientHeight;
    if (w <= 0 || h <= 0 || vw <= 0 || vh <= 0) return 1;
    return Math.min(vw / w, vh / h);
  }

  function applyTransform(): void {
    image.style.transform = `translate(${tx}px, ${ty}px) scale(${scale})`;
    if (zoomEl) {
      const pct = Math.round(scale * 100);
      zoomEl.textContent = `${pct}%`;
    }
  }

  function clampPan(): void {
    const { w, h } = imageSize();
    const vw = viewport.clientWidth;
    const vh = viewport.clientHeight;
    const iw = w * scale;
    const ih = h * scale;
    if (iw <= vw) tx = (vw - iw) / 2;
    else tx = clamp(tx, vw - iw, 0);
    if (ih <= vh) ty = (vh - ih) / 2;
    else ty = clamp(ty, vh - ih, 0);
  }

  function maxScale(): number {
    return Math.max(fitScale * MAX_FIT_MULTIPLIER, 1);
  }

  function setScale(next: number, originX?: number, originY?: number): void {
    const min = fitScale * MIN_FIT_MULTIPLIER;
    const max = maxScale();
    const clamped = clamp(next, min, max);
    const rect = viewport.getBoundingClientRect();
    const cx = originX ?? rect.left + rect.width / 2;
    const cy = originY ?? rect.top + rect.height / 2;
    const x = cx - rect.left;
    const y = cy - rect.top;
    const ix = (x - tx) / scale;
    const iy = (y - ty) / scale;
    scale = clamped;
    tx = x - ix * scale;
    ty = y - iy * scale;
    clampPan();
    applyTransform();
  }

  function fitView(): void {
    fitScale = computeFitScale();
    scale = fitScale;
    const { w, h } = imageSize();
    tx = (viewport.clientWidth - w * scale) / 2;
    ty = (viewport.clientHeight - h * scale) / 2;
    applyTransform();
  }

  function hundredView(): void {
    fitScale = computeFitScale();
    scale = clamp(1, fitScale * MIN_FIT_MULTIPLIER, maxScale());
    const { w, h } = imageSize();
    tx = (viewport.clientWidth - w * scale) / 2;
    ty = (viewport.clientHeight - h * scale) / 2;
    clampPan();
    applyTransform();
  }

  function setLoading(on: boolean): void {
    if (!loading) return;
    loading.hidden = !on;
    viewport.classList.toggle('is-loading', on);
  }

  function syncChrome(): void {
    const quad = current();
    thumbs.forEach((thumb) => {
      const active = thumb.dataset.quadSlug === quad.slug;
      thumb.setAttribute('aria-selected', active ? 'true' : 'false');
      thumb.classList.toggle('is-active', active);
    });
    if (nameEl) nameEl.textContent = quad.name;
    if (dateEl) dateEl.textContent = quad.publicationDate;
    if (openPdf) openPdf.href = quad.pdfUrl;
    if (downloadPdf) {
      downloadPdf.href = quad.pdfUrl;
      downloadPdf.setAttribute('download', quad.filename);
    }
    if (openView) openView.href = quad.viewUrl;
    viewport.setAttribute('aria-label', `${quad.name} topographic map viewer`);
    image.alt = `${quad.name} USGS 1:24,000 topographic map`;
  }

  function showQuad(nextIndex: number): void {
    index = (nextIndex + quads.length) % quads.length;
    const quad = current();
    syncChrome();
    if (image.getAttribute('src') === quad.viewUrl && image.complete && image.naturalWidth > 0) {
      setLoading(false);
      fitView();
      return;
    }
    const token = ++loadToken;
    setLoading(true);
    image.onload = () => {
      if (token !== loadToken) return;
      setLoading(false);
      fitView();
    };
    image.onerror = () => {
      if (token !== loadToken) return;
      setLoading(false);
    };
    image.src = quad.viewUrl;
    image.width = quad.width;
    image.height = quad.height;
  }

  thumbs.forEach((thumb) => {
    thumb.addEventListener('click', () => {
      const slug = thumb.dataset.quadSlug;
      const next = quads.findIndex((quad) => quad.slug === slug);
      if (next >= 0) showQuad(next);
    });
  });

  prevBtn?.addEventListener('click', () => showQuad(index - 1));
  nextBtn?.addEventListener('click', () => showQuad(index + 1));
  zoomInBtn?.addEventListener('click', () => setScale(scale * ZOOM_STEP));
  zoomOutBtn?.addEventListener('click', () => setScale(scale / ZOOM_STEP));
  fitBtn?.addEventListener('click', () => fitView());
  hundredBtn?.addEventListener('click', () => hundredView());
  fullBtn?.addEventListener('click', async () => {
    try {
      if (document.fullscreenElement === stage) await document.exitFullscreen();
      else await stage.requestFullscreen();
    } catch {
      stage.classList.toggle('is-expanded');
    }
    window.setTimeout(() => fitView(), 50);
  });

  viewport.addEventListener(
    'wheel',
    (event) => {
      event.preventDefault();
      const factor = event.deltaY < 0 ? 1.12 : 1 / 1.12;
      setScale(scale * factor, event.clientX, event.clientY);
    },
    { passive: false },
  );

  viewport.addEventListener('pointerdown', (event) => {
    viewport.setPointerCapture(event.pointerId);
    pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointers.size === 1) {
      dragging = true;
      lastX = event.clientX;
      lastY = event.clientY;
      viewport.classList.add('is-panning');
    } else if (pointers.size === 2) {
      dragging = false;
      const pts = [...pointers.values()];
      pinchStartDist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      pinchStartScale = scale;
    }
  });

  viewport.addEventListener('pointermove', (event) => {
    if (!pointers.has(event.pointerId)) return;
    pointers.set(event.pointerId, { x: event.clientX, y: event.clientY });
    if (pointers.size === 2) {
      const pts = [...pointers.values()];
      const dist = Math.hypot(pts[0].x - pts[1].x, pts[0].y - pts[1].y);
      if (pinchStartDist > 0) {
        const midX = (pts[0].x + pts[1].x) / 2;
        const midY = (pts[0].y + pts[1].y) / 2;
        setScale(pinchStartScale * (dist / pinchStartDist), midX, midY);
      }
      return;
    }
    if (!dragging) return;
    tx += event.clientX - lastX;
    ty += event.clientY - lastY;
    lastX = event.clientX;
    lastY = event.clientY;
    clampPan();
    applyTransform();
  });

  const endPointer = (event: PointerEvent) => {
    pointers.delete(event.pointerId);
    if (pointers.size < 2) pinchStartDist = 0;
    if (pointers.size === 0) {
      dragging = false;
      viewport.classList.remove('is-panning');
    }
  };
  viewport.addEventListener('pointerup', endPointer);
  viewport.addEventListener('pointercancel', endPointer);

  viewport.addEventListener('keydown', (event) => {
    if (event.key === '+' || event.key === '=') {
      event.preventDefault();
      setScale(scale * ZOOM_STEP);
    } else if (event.key === '-' || event.key === '_') {
      event.preventDefault();
      setScale(scale / ZOOM_STEP);
    } else if (event.key === '0') {
      event.preventDefault();
      fitView();
    } else if (event.key === 'ArrowLeft') {
      event.preventDefault();
      showQuad(index - 1);
    } else if (event.key === 'ArrowRight') {
      event.preventDefault();
      showQuad(index + 1);
    }
  });

  const onResize = () => {
    const previousFit = fitScale;
    fitScale = computeFitScale();
    if (Math.abs(scale - previousFit) < 0.001) fitView();
    else {
      scale = clamp(scale, fitScale, maxScale());
      clampPan();
      applyTransform();
    }
  };
  window.addEventListener('resize', onResize);
  document.addEventListener('fullscreenchange', () => {
    window.setTimeout(() => fitView(), 50);
  });

  syncChrome();
  if (image.complete && image.naturalWidth > 0) fitView();
  else {
    setLoading(true);
    image.addEventListener(
      'load',
      () => {
        setLoading(false);
        fitView();
      },
      { once: true },
    );
  }
}

document.querySelectorAll<HTMLElement>('[data-topo-viewer]').forEach((root) => initViewer(root));
