import { regionalStateMaps, stateAssetUrl, texasShelfCard } from '../data/state-maps';
import { texasPacks } from './maps';

export interface MapDownloadRow {
  slug: string;
  name: string;
  href: string;
  subdivisionLabel: string;
  atlasHref: string;
  atlasSize: string;
  streetsHref: string;
  streetsSize: string;
  toposHref: string;
  toposSize: string;
  toposCounty: string;
  totalBytes: number;
  totalSize: string;
}

function texasRow(): MapDownloadRow {
  const atlas = texasPacks.find((pack) => pack.id === 'atlas');
  const streets = texasPacks.find((pack) => pack.id === 'pmtiles');
  const topos = texasPacks.find((pack) => pack.id === 'usgs');
  if (!atlas || !streets || !topos) {
    throw new Error('Texas map packs are incomplete');
  }
  return {
    slug: texasShelfCard.slug,
    name: texasShelfCard.name,
    href: texasShelfCard.href,
    subdivisionLabel: `${texasShelfCard.subdivisionCount} ${texasShelfCard.subdivisionKind}`,
    atlasHref: atlas.href,
    atlasSize: atlas.sizeLabel,
    streetsHref: streets.href,
    streetsSize: streets.sizeLabel,
    toposHref: topos.href,
    toposSize: topos.sizeLabel,
    toposCounty: texasShelfCard.localFocusCounty,
    totalBytes: atlas.bytes + streets.bytes + topos.bytes,
    totalSize: texasShelfCard.totalSizeLabel,
  };
}

export function liveMapDownloadRows(): MapDownloadRow[] {
  const regional = regionalStateMaps
    .filter((state) => state.live)
    .map((state) => ({
      slug: state.slug,
      name: state.name,
      href: state.href,
      subdivisionLabel: `${state.subdivisionCount} ${state.subdivisionKind}`,
      atlasHref: stateAssetUrl(state.slug, state.atlas.filename),
      atlasSize: state.atlas.sizeLabel,
      streetsHref: stateAssetUrl(state.slug, state.streets.filename),
      streetsSize: state.streets.sizeLabel,
      toposHref: stateAssetUrl(state.slug, state.topos.filename),
      toposSize: state.topos.sizeLabel,
      toposCounty: state.localFocusCounty,
      totalBytes: state.totalBytes,
      totalSize: state.totalSizeLabel,
    }));
  return [texasRow(), ...regional];
}
