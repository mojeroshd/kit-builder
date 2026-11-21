// FROZEN FORMAT v1 — channel visual constants (from the approved E5/E6
// samples: dark graphite, muted gold, warm ivory; one grade for everything).
export const GOLD = '#c9aa73';
export const INK = '#f2ece1';
export const MUTED = '#b8b0a0';
export const CHARCOAL = '#14161a';
export const PLATE_BG = 'rgba(12,13,16,0.88)';
export const GRADE_FILTER = 'sepia(0.26) contrast(1.06) brightness(0.97) saturate(0.92)';

export const FONT_CSS: Record<string, React.CSSProperties> = {
  playfair700: { fontFamily: 'Playfair Display', fontWeight: 700 },
  playfair900: { fontFamily: 'Playfair Display', fontWeight: 900 },
  garamond400: { fontFamily: 'EB Garamond', fontWeight: 400 },
  garamond400i: { fontFamily: 'EB Garamond', fontWeight: 400, fontStyle: 'italic' },
  garamond700: { fontFamily: 'EB Garamond', fontWeight: 700 },
};

export const LINE_HEIGHT: Record<string, number> = {
  playfair700: 1.333,
  playfair900: 1.333,
  garamond400: 1.305,
  garamond400i: 1.305,
  garamond700: 1.305,
};
