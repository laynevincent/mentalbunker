/** Texas prototype map packs hosted on R2. Sizes are decimal MB, as labeled on the site. */

export const MAPS_BASE_URL = 'https://downloads.mentalbunker.com/maps/texas';

export const texasBounds: [number, number, number, number] = [-106.65, 25.83, -93.5, 36.5];

export const texasPmtilesUrl = `${MAPS_BASE_URL}/texas.pmtiles`;
export const texasManifestUrl = `${MAPS_BASE_URL}/texas-maps-manifest.json`;
export const texasUsgsIndexUrl = `${MAPS_BASE_URL}/usgs-texas-index.json`;
export const texasToposManifestUrl = `${MAPS_BASE_URL}/topos/manifest.json`;

export interface TopoBoundingBox {
  minX: number;
  maxX: number;
  minY: number;
  maxY: number;
}

export interface TopoQuad {
  slug: string;
  name: string;
  title: string;
  filename: string;
  pdfUrl: string;
  pdfBytes: number;
  pdfSha256: string;
  thumbUrl: string;
  thumbBytes: number;
  thumbWidth: number;
  thumbHeight: number;
  thumbSha256: string;
  viewUrl: string;
  viewBytes: number;
  width: number;
  height: number;
  viewSha256: string;
  publicationDate: string;
  lastUpdated: string;
  extent: string;
  scale: string;
  format: string;
  boundingBox: TopoBoundingBox;
  sourceDownloadURL: string;
  metaUrl: string;
}

export interface TopoManifest {
  collection: string;
  source: string;
  license: string;
  generatedFrom: string;
  baseUrl: string;
  quadCount: number;
  quads: TopoQuad[];
}

/** Decimal megabytes, matching the rest of the maps shelf. */
export function formatTopoPdfSize(bytes: number): string {
  return `${(bytes / 1_000_000).toFixed(1)} MB`;
}

export interface MapPackFile {
  id: 'atlas' | 'pmtiles' | 'usgs';
  tier: 1 | 2 | 3;
  title: string;
  filename: string;
  href: string;
  bytes: number;
  sizeLabel: string;
  sha256: string;
  summary: string;
}

export const texasPacks: MapPackFile[] = [
  {
    id: 'atlas',
    tier: 1,
    title: 'Printable Texas State & Regional Atlas',
    filename: 'texas-printable-atlas.pdf',
    href: `${MAPS_BASE_URL}/texas-printable-atlas.pdf`,
    bytes: 4_485_558,
    sizeLabel: '4.5 MB',
    sha256: '8491142e232806e6574ff77d05b29adbb971b389b904eb0fc1eb600e2c0dc8ae',
    summary: '10-page US Letter landscape PDF. Highways, rail, seven regions, and a Waxahachie local sheet.',
  },
  {
    id: 'pmtiles',
    tier: 2,
    title: 'Full-State Offline Street-Level Vector Map',
    filename: 'texas.pmtiles',
    href: texasPmtilesUrl,
    bytes: 664_072_412,
    sizeLabel: '664.1 MB',
    sha256: 'f05817c6e99521e06907eb38a094f6d808509504fad8eb72e315b1d3e6a16900',
    summary: 'Zoom 0–14 PMTiles archive. Highways, county roads, town streets, water, and place names for all 254 counties.',
  },
  {
    id: 'usgs',
    tier: 3,
    title: 'Ellis County USGS 1:24,000 Topographic Pack',
    filename: 'texas-ellis-county-usgs-topos.zip',
    href: `${MAPS_BASE_URL}/texas-ellis-county-usgs-topos.zip`,
    bytes: 224_243_642,
    sizeLabel: '224.2 MB',
    sha256: 'cdd9d9f0c3103dab4a056c0a564f27ce63cdb362e61b2e284586e789836452d6',
    summary: 'Eight official USGS 7.5-minute US Topo GeoPDFs covering Waxahachie and the surrounding Ellis County quads.',
  },
];

export const texasAtlasPages = [
  'Cover and index',
  'Statewide highway and rail corridor overview',
  'Dallas–Fort Worth and North Texas',
  'Austin–San Antonio I-35 corridor',
  'Houston and the upper Gulf Coast',
  'West Texas and Big Bend',
  'Texas Panhandle',
  'East Texas Piney Woods',
  'Rio Grande Valley and South Texas',
  'Waxahachie and Ellis County local focus',
] as const;

export const ellisQuads = [
  { name: 'Waxahachie', note: 'County seat and the local focus sheet on the atlas' },
  { name: 'Midlothian', note: 'Northwest Ellis County, cement-plant country and FM roads' },
  { name: 'Ennis West', note: 'West half of Ennis and the I-45 approaches' },
  { name: 'Ennis East', note: 'East half of Ennis and the Trinity River bottoms' },
  { name: 'Ferris', note: 'North county line toward Dallas County' },
  { name: 'Palmer', note: 'I-45 corridor between Waxahachie and Ferris' },
  { name: 'Maypearl', note: 'West county, farm roads and creek drainages' },
  { name: 'Italy', note: 'South county toward Hill County' },
] as const;

export const texasJumps = [
  { id: 'statewide', label: 'Texas Statewide', center: [-99.3, 31.2] as [number, number], zoom: 5.4 },
  { id: 'waxahachie', label: 'Waxahachie & Ellis County', center: [-96.8483, 32.3865] as [number, number], zoom: 12.5 },
  { id: 'dfw', label: 'Dallas–Fort Worth', center: [-96.95, 32.78] as [number, number], zoom: 10.5 },
  { id: 'austin', label: 'Austin', center: [-97.7431, 30.2672] as [number, number], zoom: 11.5 },
  { id: 'houston', label: 'Houston', center: [-95.3698, 29.7604] as [number, number], zoom: 10.5 },
  { id: 'san-antonio', label: 'San Antonio', center: [-98.4936, 29.4241] as [number, number], zoom: 11.5 },
  { id: 'el-paso', label: 'El Paso', center: [-106.485, 31.7619] as [number, number], zoom: 11.5 },
  { id: 'big-bend', label: 'Big Bend', center: [-103.25, 29.25] as [number, number], zoom: 9.5 },
] as const;

export function packById(id: MapPackFile['id']): MapPackFile {
  const pack = texasPacks.find((item) => item.id === id);
  if (!pack) throw new Error(`Unknown Texas map pack: ${id}`);
  return pack;
}
