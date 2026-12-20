/** Regional state map packs hosted on R2. Sizes are decimal MB, as labeled on the site. */

import type { TopoManifest } from '../lib/maps';
import arkansasTopos from './maps/arkansas-topos-manifest.json';
import coloradoTopos from './maps/colorado-topos-manifest.json';
import louisianaTopos from './maps/louisiana-topos-manifest.json';
import newMexicoTopos from './maps/new-mexico-topos-manifest.json';
import oklahomaTopos from './maps/oklahoma-topos-manifest.json';

export const MAPS_DOWNLOADS_ORIGIN = 'https://downloads.mentalbunker.com/maps';

export interface MapJump {
  id: string;
  label: string;
  center: [number, number];
  zoom: number;
}

export interface QuadNote {
  name: string;
  note: string;
}

export interface AdjacentState {
  slug: string;
  name: string;
}

export interface StateMapPack {
  slug: string;
  name: string;
  abbr: string;
  guideId: string;
  href: string;
  live: boolean;
  badge: string;
  subdivisionKind: 'counties' | 'parishes';
  subdivisionCount: number;
  atlasPagesCount: number;
  localFocus: string;
  localFocusCounty: string;
  defaultQuadSlug: string;
  defaultQuadName: string;
  bounds: [number, number, number, number];
  center: [number, number];
  statewideZoom: number;
  minZoom: number;
  tileEntries: number;
  atlas: {
    filename: string;
    bytes: number;
    sizeLabel: string;
    sha256: string;
    summary: string;
  };
  streets: {
    filename: string;
    bytes: number;
    sizeLabel: string;
    sha256: string;
    summary: string;
  };
  topos: {
    filename: string;
    bytes: number;
    sizeLabel: string;
    sha256: string;
    summary: string;
    zipLabel: string;
  };
  totalBytes: number;
  totalSizeLabel: string;
  atlasPages: string[];
  jumps: MapJump[];
  quadNotes: QuadNote[];
  adjacent: AdjacentState[];
  whyLocal: string;
  shelfBlurb: string;
}

function baseUrl(slug: string): string {
  return `${MAPS_DOWNLOADS_ORIGIN}/${slug}`;
}

export function stateAssetUrl(slug: string, filename: string): string {
  return `${baseUrl(slug)}/${filename}`;
}

export function stateManifestUrl(slug: string): string {
  return `${baseUrl(slug)}/${slug}-maps-manifest.json`;
}

export function stateUsgsIndexUrl(slug: string): string {
  return `${baseUrl(slug)}/usgs-${slug}-index.json`;
}

export function stateToposManifestUrl(slug: string): string {
  return `${baseUrl(slug)}/topos/manifest.json`;
}

export const oklahomaMap: StateMapPack = {
  slug: 'oklahoma',
  name: 'Oklahoma',
  abbr: 'OK',
  guideId: 'MAPS-OK',
  href: '/vault/maps/oklahoma',
  live: true,
  badge: 'Live',
  subdivisionKind: 'counties',
  subdivisionCount: 77,
  atlasPagesCount: 7,
  localFocus: 'Oklahoma City',
  localFocusCounty: 'Oklahoma County',
  defaultQuadSlug: 'oklahoma-city',
  defaultQuadName: 'Oklahoma City',
  bounds: [-103.02, 33.6, -94.41, 37.02],
  center: [-97.52, 35.47],
  statewideZoom: 6.2,
  minZoom: 5,
  tileEntries: 99_598,
  atlas: {
    filename: 'oklahoma-printable-atlas.pdf',
    bytes: 2_491_410,
    sizeLabel: '2.49 MB',
    sha256: 'a5fbc4d0b969f6d87f29745f15da2bb4a4c652d0a05150be45086119a67fe67a',
    summary:
      '7-page US Letter landscape PDF. Highways, rivers, four regional sheets, and a city index covering all 77 counties.',
  },
  streets: {
    filename: 'oklahoma.pmtiles',
    bytes: 151_895_640,
    sizeLabel: '151.90 MB',
    sha256: 'ccade59ca2c3d117facdf7db41cee21b619d73448d0ba097af9381089aa1986a',
    summary:
      'Zoom 0–14 PMTiles archive. Highways, county roads, town streets, water, and place names for all 77 counties.',
  },
  topos: {
    filename: 'oklahoma-oklahoma-county-usgs-topos.zip',
    bytes: 230_126_758,
    sizeLabel: '230.13 MB',
    sha256: 'e01c1734459a502621c6d8adfe4f2ec94022b27b15d3cf13a16d468300f8b025',
    summary:
      'Six official USGS 7.5-minute US Topo GeoPDFs covering Oklahoma City and the surrounding Oklahoma County quads.',
    zipLabel: 'Download Oklahoma County topos',
  },
  totalBytes: 384_513_808,
  totalSizeLabel: '384.51 MB',
  atlasPages: [
    'Cover and index',
    'Statewide overview and grid',
    'Central Oklahoma and OKC metro',
    'Northeast Oklahoma, Tulsa, and Green Country',
    'Southeast Oklahoma, Ouachitas, and Red River',
    'Western Oklahoma, plains, and Panhandle',
    'City index and corridors',
  ],
  jumps: [
    { id: 'statewide', label: 'Oklahoma Statewide', center: [-98.72, 35.31], zoom: 6.2 },
    { id: 'okc', label: 'Oklahoma City', center: [-97.5164, 35.4676], zoom: 11.5 },
    { id: 'tulsa', label: 'Tulsa', center: [-95.9928, 36.154], zoom: 11 },
    { id: 'norman', label: 'Norman', center: [-97.4395, 35.2226], zoom: 12 },
    { id: 'lawton', label: 'Lawton', center: [-98.3959, 34.6036], zoom: 11.5 },
    { id: 'stillwater', label: 'Stillwater', center: [-97.0584, 36.1156], zoom: 12 },
    { id: 'enid', label: 'Enid', center: [-97.8784, 36.3956], zoom: 11.5 },
  ],
  quadNotes: [
    { name: 'Oklahoma City', note: 'State capital and the local focus sheet on the atlas' },
    { name: 'Britton', note: 'North Oklahoma City and the I-35 / I-44 approaches' },
    { name: 'Edmond', note: 'North county line toward Logan County' },
    { name: 'Spencer', note: 'East county, farm roads and the North Canadian River' },
    { name: 'Midwest City', note: 'East metro, Tinker approaches, and Crutcho Creek' },
    { name: 'Bethany', note: 'West metro toward Canadian County' },
  ],
  adjacent: [
    { slug: 'texas', name: 'Texas' },
    { slug: 'arkansas', name: 'Arkansas' },
    { slug: 'colorado', name: 'Colorado' },
    { slug: 'new-mexico', name: 'New Mexico' },
  ],
  whyLocal:
    'Oklahoma is a crossroads state: I-35, I-40, and I-44 meet in Oklahoma City, and most trips are still Edmond to Norman, not a Panhandle legend. Download the atlas for the glove box. Keep the street archive on a laptop. Print the USGS sheets if you need contour lines more than turn-by-turn confidence.',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and six Oklahoma County USGS 1:24,000 topos you can pan and zoom on the page. Oklahoma City is the local example.',
};

export const arkansasMap: StateMapPack = {
  slug: 'arkansas',
  name: 'Arkansas',
  abbr: 'AR',
  guideId: 'MAPS-AR',
  href: '/vault/maps/arkansas',
  live: true,
  badge: 'Live',
  subdivisionKind: 'counties',
  subdivisionCount: 75,
  atlasPagesCount: 7,
  localFocus: 'Little Rock',
  localFocusCounty: 'Pulaski County',
  defaultQuadSlug: 'little-rock',
  defaultQuadName: 'Little Rock',
  bounds: [-94.63, 32.99, -89.62, 36.52],
  center: [-92.29, 34.75],
  statewideZoom: 6.6,
  minZoom: 5,
  tileEntries: 60_437,
  atlas: {
    filename: 'arkansas-printable-atlas.pdf',
    bytes: 2_866_065,
    sizeLabel: '2.87 MB',
    sha256: '8143512f25eeb4b32b64be958002e2c98f6825a739e90d38898c975108f01875',
    summary:
      '7-page US Letter landscape PDF. Highways, rivers, four regional sheets, and a city index covering all 75 counties.',
  },
  streets: {
    filename: 'arkansas.pmtiles',
    bytes: 118_278_477,
    sizeLabel: '118.28 MB',
    sha256: 'de39c51f83382b942078d56a5d5c58e2a2aa0eb19b7eb9fe8a9bb9b5dde92cf8',
    summary:
      'Zoom 0–14 PMTiles archive. Highways, county roads, town streets, water, and place names for all 75 counties.',
  },
  topos: {
    filename: 'arkansas-pulaski-county-usgs-topos.zip',
    bytes: 268_015_607,
    sizeLabel: '268.02 MB',
    sha256: 'c614845f4d8521f67c8c4a17b67ca3c5e7d52f8a74c941a19ffaba799bb95c30',
    summary:
      'Six official USGS 7.5-minute US Topo GeoPDFs covering Little Rock and the surrounding Pulaski County quads.',
    zipLabel: 'Download Pulaski County topos',
  },
  totalBytes: 389_160_149,
  totalSizeLabel: '389.16 MB',
  atlasPages: [
    'Cover and index',
    'Statewide overview and grid',
    'Central Arkansas and Little Rock metro',
    'Northwest Arkansas, Ozarks, and River Valley',
    'Northeast Arkansas and Mississippi Delta',
    'South Arkansas, timberlands, and Red River',
    'City index and corridors',
  ],
  jumps: [
    { id: 'statewide', label: 'Arkansas Statewide', center: [-92.13, 34.76], zoom: 6.6 },
    { id: 'little-rock', label: 'Little Rock', center: [-92.2896, 34.7465], zoom: 11.5 },
    { id: 'fayetteville', label: 'Fayetteville', center: [-94.1574, 36.0626], zoom: 11.5 },
    { id: 'fort-smith', label: 'Fort Smith', center: [-94.3985, 35.3859], zoom: 11.5 },
    { id: 'jonesboro', label: 'Jonesboro', center: [-90.7043, 35.8423], zoom: 11.5 },
    { id: 'hot-springs', label: 'Hot Springs', center: [-93.0552, 34.5037], zoom: 12 },
    { id: 'texarkana', label: 'Texarkana', center: [-94.0477, 33.4418], zoom: 12 },
  ],
  quadNotes: [
    { name: 'Little Rock', note: 'State capital and the local focus sheet on the atlas' },
    { name: 'North Little Rock', note: 'North bank of the Arkansas River and the I-40 approaches' },
    { name: 'Pinnacle Mountain', note: 'West Pulaski County, river valley and park roads' },
    { name: 'Alexander', note: 'Southwest county toward Saline County' },
    { name: 'McAlmont', note: 'East metro and the river bottoms' },
    { name: 'Sweet Home', note: 'South county toward the Saline River' },
  ],
  adjacent: [
    { slug: 'texas', name: 'Texas' },
    { slug: 'oklahoma', name: 'Oklahoma' },
    { slug: 'louisiana', name: 'Louisiana' },
  ],
  whyLocal:
    'Arkansas is compact enough to hold in one atlas and varied enough that a vague plan still fails: Ozark two-lanes, Delta farm roads, and the river crossing at Little Rock are different trips. Download the atlas for the glove box. Keep the street archive on a laptop. Print the USGS sheets if you need contour lines more than turn-by-turn confidence.',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and six Pulaski County USGS 1:24,000 topos you can pan and zoom on the page. Little Rock is the local example.',
};

export const louisianaMap: StateMapPack = {
  slug: 'louisiana',
  name: 'Louisiana',
  abbr: 'LA',
  guideId: 'MAPS-LA',
  href: '/vault/maps/louisiana',
  live: true,
  badge: 'Live',
  subdivisionKind: 'parishes',
  subdivisionCount: 64,
  atlasPagesCount: 7,
  localFocus: 'Baton Rouge',
  localFocusCounty: 'East Baton Rouge Parish',
  defaultQuadSlug: 'baton-rouge-west',
  defaultQuadName: 'Baton Rouge West',
  bounds: [-94.06, 28.9, -88.8, 33.04],
  center: [-91.19, 30.45],
  statewideZoom: 6.6,
  minZoom: 5,
  tileEntries: 61_561,
  atlas: {
    filename: 'louisiana-printable-atlas.pdf',
    bytes: 2_559_350,
    sizeLabel: '2.56 MB',
    sha256: '6074e47ae8252355192c54b0886822a2123041cc5e654ce94e513e586d4808ee',
    summary:
      '7-page US Letter landscape PDF. Highways, rivers, four regional sheets, and a city index covering all 64 parishes.',
  },
  streets: {
    filename: 'louisiana.pmtiles',
    bytes: 147_746_191,
    sizeLabel: '147.75 MB',
    sha256: 'd178ab8a3b9320dc93a78b53cb44f28f0e1f81538b9b1f6c743c019e3fa96c21',
    summary:
      'Zoom 0–14 PMTiles archive. Highways, parish roads, town streets, water, and place names for all 64 parishes.',
  },
  topos: {
    filename: 'louisiana-east-baton-rouge-parish-usgs-topos.zip',
    bytes: 268_015_992,
    sizeLabel: '268.02 MB',
    sha256: '5b692622408b013d2012d5bc491491a13e4749367ed98d3b3f5aa1d9736b7ad1',
    summary:
      'Six official USGS 7.5-minute US Topo GeoPDFs covering Baton Rouge and the surrounding East Baton Rouge Parish quads.',
    zipLabel: 'Download East Baton Rouge Parish topos',
  },
  totalBytes: 418_321_533,
  totalSizeLabel: '418.32 MB',
  atlasPages: [
    'Cover and index',
    'Statewide overview and grid',
    'Capital Region, Baton Rouge, and Florida Parishes',
    'Greater New Orleans, River Parishes, and bayou country',
    'Acadiana, Lake Charles, and southwest prairies',
    'North and Central Louisiana',
    'City index and corridors',
  ],
  jumps: [
    { id: 'statewide', label: 'Louisiana Statewide', center: [-91.43, 30.97], zoom: 6.6 },
    { id: 'baton-rouge', label: 'Baton Rouge', center: [-91.1871, 30.4515], zoom: 11.5 },
    { id: 'new-orleans', label: 'New Orleans', center: [-90.0715, 29.9511], zoom: 11 },
    { id: 'shreveport', label: 'Shreveport', center: [-93.7502, 32.5252], zoom: 11.5 },
    { id: 'lafayette', label: 'Lafayette', center: [-92.0198, 30.2241], zoom: 11.5 },
    { id: 'lake-charles', label: 'Lake Charles', center: [-93.2174, 30.2266], zoom: 11.5 },
    { id: 'monroe', label: 'Monroe', center: [-92.1193, 32.5093], zoom: 11.5 },
  ],
  quadNotes: [
    { name: 'Baton Rouge West', note: 'West bank approaches and the local focus sheet on the atlas' },
    { name: 'Baton Rouge East', note: 'State capital, downtown, and the east-bank street grid' },
    { name: 'Scotlandville', note: 'North Baton Rouge and the Mississippi River industrial corridor' },
    { name: 'Comite', note: 'North parish toward the Comite River' },
    { name: 'Zachary', note: 'Northwest parish towns and parish roads' },
    { name: 'Saint Gabriel', note: 'South parish along the river toward Iberville Parish' },
  ],
  adjacent: [
    { slug: 'texas', name: 'Texas' },
    { slug: 'arkansas', name: 'Arkansas' },
  ],
  whyLocal:
    'Louisiana punishes a map that ignores water. Parish roads, river crossings, and the difference between Baton Rouge and the next levee town matter more than a statewide cartoon. Download the atlas for the glove box. Keep the street archive on a laptop. Print the USGS sheets if you need contour lines more than turn-by-turn confidence.',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and six East Baton Rouge Parish USGS 1:24,000 topos you can pan and zoom on the page. Baton Rouge is the local example.',
};

export const newMexicoMap: StateMapPack = {
  slug: 'new-mexico',
  name: 'New Mexico',
  abbr: 'NM',
  guideId: 'MAPS-NM',
  href: '/vault/maps/new-mexico',
  live: true,
  badge: 'Live',
  subdivisionKind: 'counties',
  subdivisionCount: 33,
  atlasPagesCount: 6,
  localFocus: 'Santa Fe',
  localFocusCounty: 'Santa Fe County',
  defaultQuadSlug: 'santa-fe',
  defaultQuadName: 'Santa Fe',
  bounds: [-109.07, 31.31, -102.98, 37.02],
  center: [-105.94, 35.69],
  statewideZoom: 6.1,
  minZoom: 5,
  tileEntries: 114_586,
  atlas: {
    filename: 'new-mexico-printable-atlas.pdf',
    bytes: 1_728_763,
    sizeLabel: '1.73 MB',
    sha256: '9f734828d34186a2dc43e4efde1c8200f0cc35ae41f470dc83c5dff52a3811cb',
    summary:
      '6-page US Letter landscape PDF. Highways, rivers, three regional sheets, and a city index covering all 33 counties.',
  },
  streets: {
    filename: 'new-mexico.pmtiles',
    bytes: 135_586_063,
    sizeLabel: '135.59 MB',
    sha256: '6b8569d0c20bbf6e652232b8e4b3923ea054d2c639f9f65ba84d7e6a26a35ebe',
    summary:
      'Zoom 0–14 PMTiles archive. Highways, county roads, town streets, water, and place names for all 33 counties.',
  },
  topos: {
    filename: 'new-mexico-santa-fe-county-usgs-topos.zip',
    bytes: 305_332_217,
    sizeLabel: '305.33 MB',
    sha256: '24393f82b19faad5a2ac6d3a497b9bb624e042db5df4b6a28061b73af8297bdb',
    summary:
      'Six official USGS 7.5-minute US Topo GeoPDFs covering Santa Fe and the surrounding Santa Fe County quads.',
    zipLabel: 'Download Santa Fe County topos',
  },
  totalBytes: 442_647_043,
  totalSizeLabel: '442.65 MB',
  atlasPages: [
    'Cover and index',
    'Statewide overview and grid',
    'North-Central New Mexico — Santa Fe, Albuquerque, and Taos',
    'Southern New Mexico — Las Cruces, Alamogordo, and the southwest',
    'Eastern New Mexico — High Plains, Pecos, and Permian',
    'City index and corridors',
  ],
  jumps: [
    { id: 'statewide', label: 'New Mexico Statewide', center: [-106.03, 34.17], zoom: 6.1 },
    { id: 'santa-fe', label: 'Santa Fe', center: [-105.9378, 35.687], zoom: 12 },
    { id: 'albuquerque', label: 'Albuquerque', center: [-106.6504, 35.0844], zoom: 11 },
    { id: 'las-cruces', label: 'Las Cruces', center: [-106.7637, 32.3199], zoom: 11.5 },
    { id: 'farmington', label: 'Farmington', center: [-108.2187, 36.7281], zoom: 11.5 },
    { id: 'roswell', label: 'Roswell', center: [-104.523, 33.3943], zoom: 11.5 },
    { id: 'taos', label: 'Taos', center: [-105.5731, 36.4072], zoom: 12 },
  ],
  quadNotes: [
    { name: 'Santa Fe', note: 'State capital and the local focus sheet on the atlas' },
    { name: 'Tesuque', note: 'North of Santa Fe along the Rio Tesuque and US-84/285' },
    { name: 'McClure Reservoir', note: 'East county, Santa Fe River headwaters and mountain roads' },
    { name: 'Seton Village', note: 'South of Santa Fe toward the Galisteo Basin' },
    { name: 'Agua Fria', note: 'Southwest metro and the Santa Fe River valley' },
    { name: 'Turquoise Hill', note: 'Cerrillos hills and the county line toward Sandoval and Bernalillo' },
  ],
  adjacent: [
    { slug: 'texas', name: 'Texas' },
    { slug: 'oklahoma', name: 'Oklahoma' },
    { slug: 'colorado', name: 'Colorado' },
  ],
  whyLocal:
    'New Mexico is dry country with long gaps between towns. A phone map that dies on US-285 is a different problem from a dead phone in a city grid. Download the atlas for the glove box. Keep the street archive on a laptop. Print the USGS sheets if you need contour lines more than turn-by-turn confidence.',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and six Santa Fe County USGS 1:24,000 topos you can pan and zoom on the page. Santa Fe is the local example.',
};

export const coloradoMap: StateMapPack = {
  slug: 'colorado',
  name: 'Colorado',
  abbr: 'CO',
  guideId: 'MAPS-CO',
  href: '/vault/maps/colorado',
  live: true,
  badge: 'Live',
  subdivisionKind: 'counties',
  subdivisionCount: 64,
  atlasPagesCount: 7,
  localFocus: 'Colorado Springs',
  localFocusCounty: 'El Paso County',
  defaultQuadSlug: 'colorado-springs',
  defaultQuadName: 'Colorado Springs',
  bounds: [-109.08, 36.97, -102.02, 41.02],
  center: [-104.82, 38.83],
  statewideZoom: 6.0,
  minZoom: 5,
  tileEntries: 101_437,
  atlas: {
    filename: 'colorado-printable-atlas.pdf',
    bytes: 2_087_882,
    sizeLabel: '2.09 MB',
    sha256: 'f88bc2f4c15c15ff5b95de053b10fe1793e053de2249a8034e4b78a4e7ffc26a',
    summary:
      '7-page US Letter landscape PDF. Highways, rivers, four regional sheets, and a city index covering all 64 counties.',
  },
  streets: {
    filename: 'colorado.pmtiles',
    bytes: 254_333_932,
    sizeLabel: '254.33 MB',
    sha256: '7164b0f2394d2ca144dbff4d593a7c815e6a6d94ff093a0431f8936ad5083419',
    summary:
      'Zoom 0–14 PMTiles archive. Highways, county roads, town streets, water, and place names for all 64 counties.',
  },
  topos: {
    filename: 'colorado-el-paso-county-usgs-topos.zip',
    bytes: 237_997_208,
    sizeLabel: '238.00 MB',
    sha256: '9e49c93f767468185c60f2cb8abc2d99157bebb2369fb72c1fb2e53eb1c05df0',
    summary:
      'Six official USGS 7.5-minute US Topo GeoPDFs covering Colorado Springs and the surrounding El Paso County quads.',
    zipLabel: 'Download El Paso County topos',
  },
  totalBytes: 494_419_022,
  totalSizeLabel: '494.42 MB',
  atlasPages: [
    'Cover and index',
    'Statewide overview and grid',
    'Front Range and Denver metro',
    'Southern Colorado — Colorado Springs, Pueblo, and San Luis Valley',
    'Western Slope and mountain counties',
    'Eastern Plains',
    'City index and corridors',
  ],
  jumps: [
    { id: 'statewide', label: 'Colorado Statewide', center: [-105.55, 39.0], zoom: 6.0 },
    { id: 'colorado-springs', label: 'Colorado Springs', center: [-104.8214, 38.8339], zoom: 11.5 },
    { id: 'denver', label: 'Denver', center: [-104.9903, 39.7392], zoom: 11 },
    { id: 'fort-collins', label: 'Fort Collins', center: [-105.0844, 40.5853], zoom: 11.5 },
    { id: 'pueblo', label: 'Pueblo', center: [-104.6091, 38.2544], zoom: 11.5 },
    { id: 'grand-junction', label: 'Grand Junction', center: [-108.5506, 39.0639], zoom: 11.5 },
    { id: 'durango', label: 'Durango', center: [-107.8801, 37.2753], zoom: 12 },
  ],
  quadNotes: [
    { name: 'Colorado Springs', note: 'County seat and the local focus sheet on the atlas' },
    { name: 'Pikeview', note: 'North Colorado Springs and the I-25 corridor' },
    { name: 'Manitou Springs', note: 'West metro, Fountain Creek, and the Pikes Peak approaches' },
    { name: 'Cheyenne Mountain', note: 'South county, mountain roads and Fort Carson approaches' },
    { name: 'Elsmere', note: 'East metro toward the plains' },
    { name: 'Falcon NW', note: 'Northeast county, Falcon and the Black Forest edge' },
  ],
  adjacent: [
    { slug: 'oklahoma', name: 'Oklahoma' },
    { slug: 'new-mexico', name: 'New Mexico' },
  ],
  whyLocal:
    'Colorado is two maps in one state: Front Range cities on I-25, and mountain or plains roads where the next town is a real distance. Download the atlas for the glove box. Keep the street archive on a laptop. Print the USGS sheets if you need contour lines more than turn-by-turn confidence.',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and six El Paso County USGS 1:24,000 topos you can pan and zoom on the page. Colorado Springs is the local example.',
};

export const texasShelfCard = {
  slug: 'texas',
  name: 'Texas',
  href: '/vault/maps/texas',
  badge: 'Prototype — Live',
  subdivisionKind: 'counties' as const,
  subdivisionCount: 254,
  atlasSizeLabel: '4.5 MB',
  streetsSizeLabel: '664.1 MB',
  toposSizeLabel: '224.2 MB',
  totalSizeLabel: '892.80 MB',
  localFocus: 'Waxahachie',
  localFocusCounty: 'Ellis County',
  shelfBlurb:
    'Live MapLibre preview of the statewide street archive, a viewable printable atlas, and eight Ellis County USGS 1:24,000 topos you can pan and zoom on the page. Waxahachie is the local example because a map of everywhere is less useful than a map of the roads you actually drive.',
  adjacent: [
    { slug: 'oklahoma', name: 'Oklahoma' },
    { slug: 'arkansas', name: 'Arkansas' },
    { slug: 'louisiana', name: 'Louisiana' },
    { slug: 'new-mexico', name: 'New Mexico' },
  ],
};

/** New regional packs rendered by `/vault/maps/[state]`. Texas stays on its own showcase page. */
export const regionalStateMaps: StateMapPack[] = [
  oklahomaMap,
  arkansasMap,
  louisianaMap,
  newMexicoMap,
  coloradoMap,
];

export const liveStateMaps = [texasShelfCard, ...regionalStateMaps];

export const regionalTopoManifests: Record<string, TopoManifest> = {
  oklahoma: oklahomaTopos as TopoManifest,
  arkansas: arkansasTopos as TopoManifest,
  louisiana: louisianaTopos as TopoManifest,
  'new-mexico': newMexicoTopos as TopoManifest,
  colorado: coloradoTopos as TopoManifest,
};

export function regionalStateBySlug(slug: string): StateMapPack | undefined {
  return regionalStateMaps.find((state) => state.slug === slug);
}

export function subdivisionLabel(state: Pick<StateMapPack, 'subdivisionKind' | 'subdivisionCount'>): string {
  const noun = state.subdivisionKind === 'parishes' ? 'parishes' : 'counties';
  return `${state.subdivisionCount} ${noun}`;
}
