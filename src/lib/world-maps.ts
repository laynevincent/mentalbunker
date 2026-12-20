/** Worldwide zoom 0–10 globe archive hosted on R2. Sizes are decimal, as labeled on the site. */

export const WORLD_MAPS_BASE_URL = 'https://downloads.mentalbunker.com/maps/world';

export const worldPmtilesUrl = `${WORLD_MAPS_BASE_URL}/world-z0-10.pmtiles`;
export const worldManifestUrl = `${WORLD_MAPS_BASE_URL}/world-maps-manifest.json`;

export const worldGlobePack = {
  filename: 'world-z0-10.pmtiles',
  href: worldPmtilesUrl,
  bytes: 3_846_434_813,
  sizeLabel: '3.85 GB',
  sha256: 'f708b2ed2593ca726e4c6ce2f444b8c08acad0152eea3ff0258115525bf0d5a1',
  minZoom: 0,
  maxZoom: 10,
  addressedTiles: 1_398_101,
  sourceBuild: 'Protomaps 20261219.pmtiles',
  summary:
    'Worldwide zoom 0–10 PMTiles archive. Full-Earth globe view down to regional roads and towns. Inside Texas the live globe stacks statewide zoom 11–14 streets and z15 metro building detail.',
} as const;

export const worldStart = {
  center: [-97, 32] as [number, number],
  zoom: 2.2,
};

export interface WorldJump {
  id: string;
  label: string;
  center: [number, number];
  zoom: number;
}

export const worldJumps: WorldJump[] = [
  { id: 'whole-earth', label: 'Whole Earth', center: [10, 18], zoom: 1.15 },
  { id: 'north-america', label: 'North America', center: [-100, 42], zoom: 3.1 },
  { id: 'south-central-us', label: 'South-Central US (6 Live States)', center: [-99.4, 35.7], zoom: 4.55 },
  { id: 'europe', label: 'Europe', center: [12, 50], zoom: 3.4 },
  { id: 'east-asia', label: 'East Asia', center: [118, 32], zoom: 3.3 },
  { id: 'reset', label: 'Reset', center: worldStart.center, zoom: worldStart.zoom },
];

export interface WorldLiveState {
  slug: string;
  name: string;
  abbr: string;
  href: string;
  center: [number, number];
}

export const worldLiveStates: WorldLiveState[] = [
  { slug: 'texas', name: 'Texas', abbr: 'TX', href: '/vault/maps/texas', center: [-99.3, 31.2] },
  { slug: 'oklahoma', name: 'Oklahoma', abbr: 'OK', href: '/vault/maps/oklahoma', center: [-97.52, 35.47] },
  { slug: 'arkansas', name: 'Arkansas', abbr: 'AR', href: '/vault/maps/arkansas', center: [-92.29, 34.75] },
  { slug: 'louisiana', name: 'Louisiana', abbr: 'LA', href: '/vault/maps/louisiana', center: [-91.19, 30.45] },
  { slug: 'new-mexico', name: 'New Mexico', abbr: 'NM', href: '/vault/maps/new-mexico', center: [-105.94, 35.69] },
  { slug: 'colorado', name: 'Colorado', abbr: 'CO', href: '/vault/maps/colorado', center: [-105.55, 39.0] },
];
