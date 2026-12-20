export const wings = {
  'field-guides': {
    id: 'field-guides',
    label: 'Wing 1',
    title: 'The Field Guides',
    kicker: 'Original · 6 tracks · Web + PDF',
    lede: 'Original Mental Bunker sheets: practical, illustrated, and written to be read on a normal Tuesday. Every guide ships with a print-ready PDF.',
  },
  vault: {
    id: 'vault',
    label: 'Wing 2',
    title: 'The Vault',
    kicker: 'Public domain · Classics & manuals · Web + PDF',
    lede: 'Public-domain classics and U.S. government manuals, reset into the same sheet format. Each one opens with a short note on why it still earns a place in the binder.',
  },
} as const;

export type WingId = keyof typeof wings;

/** Pagefind wing filter values. Field guide pages must stay findable beside long Vault texts. */
export const pagefindWing: Record<WingId, string> = {
  'field-guides': 'Field Guides',
  vault: 'The Vault',
};

export interface Category {
  slug: string;
  code: string;
  title: string;
  summary: string;
  track: string;
  wing: WingId;
}

/** Homepage order matches the Workshop Blueprint catalog. */
export const categories: Category[] = [
  {
    slug: 'first-72-hours',
    code: 'W1-72',
    title: 'First 72 Hours',
    summary: 'Power, food, temperature, first aid, and a family plan for the first three days.',
    track: 'Fundamentals',
    wing: 'field-guides',
  },
  {
    slug: 'food-water-wildcraft',
    code: 'W1-FW',
    title: 'Food, Water & Wildcraft',
    summary: 'Purification, foraging, gardening, preservation, hunting, livestock, pasture, and farm operations.',
    track: 'Provisions',
    wing: 'field-guides',
  },
  {
    slug: 'health-first-aid',
    code: 'W1-HA',
    title: 'Health & First Aid',
    summary: 'Field trauma care, sanitation, hygiene, basic medicine.',
    track: 'Care',
    wing: 'field-guides',
  },
  {
    slug: 'craft-trades',
    code: 'W1-CT',
    title: 'Craft, Trades & “Vanishing Tech”',
    summary: 'Woodworking, timber, homestead construction, engines, pumps, repairs.',
    track: 'Shop Manuals',
    wing: 'field-guides',
  },
  {
    slug: 'power-comms',
    code: 'W1-PC',
    title: 'Power & Comms',
    summary: 'Off-grid electricity, radio, land navigation, mechanics.',
    track: 'Systems',
    wing: 'field-guides',
  },
  {
    slug: 'rebuilding-civilization',
    code: 'W1-RC',
    title: 'Rebuilding & Civilization',
    summary: 'Math, science, measures, history, trade, governance.',
    track: 'Foundations',
    wing: 'field-guides',
  },
  {
    slug: 'literature-classics',
    code: 'W2-LIT',
    title: 'Literature & Classics',
    summary: 'Pre-1931 novels, essays, and poetry, cleanly reset.',
    track: 'Reading',
    wing: 'vault',
  },
  {
    slug: 'foundational-science',
    code: 'W2-SCI',
    title: 'Foundational Science',
    summary: 'The books that explained how the world works.',
    track: 'Science',
    wing: 'vault',
  },
  {
    slug: 'philosophy',
    code: 'W2-PHI',
    title: 'Philosophy',
    summary: 'Clear thinking for long evenings and short candles.',
    track: 'Thought',
    wing: 'vault',
  },
  {
    slug: 'historic-documents',
    code: 'W2-HIS',
    title: 'Historic Documents',
    summary: 'Charters, declarations, and records of civic life.',
    track: 'Records',
    wing: 'vault',
  },
  {
    slug: 'government-military',
    code: 'W2-GOV',
    title: 'Government & Military Manuals',
    summary: 'FEMA, USDA, CDC, and military field manuals.',
    track: 'Manuals',
    wing: 'vault',
  },
  {
    slug: 'homestead-agriculture',
    code: 'W2-AGR',
    title: 'Homestead & Agriculture',
    summary: 'Classic extension bulletins for soils, canning, livestock.',
    track: 'Bulletins',
    wing: 'vault',
  },
];

export const categorySlugs = categories.map((c) => c.slug) as [string, ...string[]];

export const provenanceLabel = {
  original: '100% Original',
  'us-public-domain-pre-1931': 'U.S. Public Domain · Pre-1931',
  'us-gov-public-domain': 'U.S. Government Public Domain',
  'open-license': 'Open License',
} as const;

export type Provenance = keyof typeof provenanceLabel;

export function categoriesFor(wing: WingId): Category[] {
  return categories.filter((c) => c.wing === wing);
}

export function findCategory(wing: string, slug: string): Category | undefined {
  return categories.find((c) => c.wing === wing && c.slug === slug);
}

export const nav = [
  { href: '/field-guides', label: 'Field Guides' },
  { href: '/vault', label: 'The Vault' },
  { href: '/vault/maps', label: 'Maps' },
  { href: '/shop-manuals', label: 'Shop Manuals' },
  { href: '/downloads', label: 'Downloads' },
  { href: '/contribute', label: 'Contribute' },
] as const;
