/* ==========================================================
   Research library: the single list the hub page reads.
   To add a page: build it at /<slug>/index.html (built by tools/build.py),
   save a 1200x750 screenshot to /assets/thumbs/<slug>.jpg,
   then add one object below. Order here = order in the deck.
   Status: "ready" | "draft" (drafts show a badge).
   ========================================================== */
window.LIBRARY = [
  {
    slug: "formidium",
    file: "TT-FRM-2612",
    company: "Formidium",
    sector: "Fund administration",
    preparedFor: "Formidium sales leadership",
    markets: "US first, then Europe",
    headline: "New fund managers for your AEs, priced on lifetime value, not the monthly ticket.",
    sources: 24,
    stats: [
      { v: "40", l: "SQLs, minimum" },
      { v: "$68K–$85K", l: "Year-1 revenue" },
      { v: "4.5x–5.7x", l: "4-year value vs fee" }
    ],
    status: "ready"
  },
  {
    slug: "vcp",
    file: "TT-VCP-2612",
    company: "VCP Ventures",
    sector: "Venture capital",
    preparedFor: "Whoever owns deal flow",
    markets: "New York, Miami, Bay Area, LA, Austin",
    headline: "Thesis-fit founders on your deal team's calendar, before they price a round.",
    sources: 15,
    stats: [
      { v: "20", l: "Founder introductions" },
      { v: "~16", l: "First meetings" },
      { v: "40–80%", l: "Entry stake" }
    ],
    status: "ready"
  },
  {
    slug: "lucidya",
    file: "TT-LUC-2612",
    company: "Lucidya",
    sector: "Arabic-native CX software",
    preparedFor: "William O'Neill and Khaled Sharaf",
    markets: "Saudi Arabia and Dubai only",
    headline: "More Gulf CX pipeline for your AEs, without touching your brand.",
    sources: 22,
    stats: [
      { v: "30", l: "SQLs, minimum" },
      { v: "$90K–$120K", l: "Year-1 new ARR" },
      { v: "$900K", l: "Qualified pipeline" }
    ],
    status: "ready"
  },
  {
    slug: "creware",
    file: "TT-CRW-2612",
    company: "Creware Technologies",
    sector: "Software services",
    preparedFor: "Arpit Soni and the sales team",
    markets: "US, Canada, UK",
    headline: "International clients for Creware, led by your voice agent.",
    sources: 10,
    stats: [
      { v: "30", l: "SQLs, minimum" },
      { v: "$75K–$100K", l: "First-project revenue" },
      { v: "665 · 81%", l: "Calls · connect rate" }
    ],
    status: "ready"
  }
];

/* Empty shelf slots shown after the last file (set to 0 to hide). */
window.LIBRARY_EMPTY_SLOTS = 2;
