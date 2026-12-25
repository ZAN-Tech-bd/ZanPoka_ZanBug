/** One look for every screen. Kids see big shapes and pictures; adults get small, calm text. */
export const color = {
  floor: '#D6ECEF', // screen background, the classroom floor
  card: '#FFFFFF',
  ink: '#17324D',
  inkSoft: '#4F6B84', // 5.6:1 on card
  line: '#B9D3DA',
  sun: '#FFC531', // the robot's body, highlights
  sea: '#0F6E8C', // main buttons, white text on it is 5.9:1
  leaf: '#1F8A5B', // charging, done
  berry: '#C8324F', // trouble
  shade: 'rgba(23, 50, 77, 0.14)',
} as const;

/** Mat cells take these in turn, so neighbours never match. */
export const cellColors = ['#FFE08A', '#BFE8CC', '#FFCDBD', '#C0DCF8', '#E4D3F5', '#DCEFB6'] as const;

export const space = { xs: 4, s: 8, m: 12, l: 16, xl: 24, xxl: 32 } as const;
export const radius = { s: 10, m: 18, l: 28, round: 999 } as const;
export const type = { small: 14, body: 16, lead: 20, title: 28, hero: 40 } as const;

/** Smallest thing a finger may press: adults 48, children 64. */
export const touch = { adult: 48, child: 64 } as const;
