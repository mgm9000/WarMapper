## The HIST 340 Greene preview, Session 2 (10 Dec 2026, Opus): the seaboard reconstruction

Built on branch `hist-340-greene-seaboard`; Morgan looks before Session 3. Choices made in this session, proposed by Opus for Morgan's review
(none is a standing rule until he says so):
- **The base map is a reconstruction of Sayer & Bennett 1776 (settled item 2), `seaboard-1776`.** Its coast, bays, lakes and main rivers are today's
  courses (Natural Earth, S136; the James, which Natural Earth lacks, from the elevation tiles, S185), because the map's own lines are out by 10 to 70 km
  at about 1:7,500,000; its roads are Sayer & Bennett's own, fitted and joined to the towns; its colony lines are today's state lines where they follow
  lines run before the war. Method of the fit: the map's graticule (a sinusoidal projection, central meridian 79.5 W of London) undone first, then a
  smoothed thin-plate spline on 29 controls (`pipeline/georef/sb1776_fit_2026_12_10.py`). Scope: this chapter.
- **The seam with `sc-1775` (Morgan's rule: in the Carolinas sc-1775's lines govern).** Nothing of `seaboard-1776` is drawn inside the Carolinas (the
  Savannah to the Virginia line and 77 W, and the sea sc-1775 closes off them); rivers sc-1775 draws in southside Virginia are left to it in its sheet;
  the road from Petersburg is followed into North Carolina only until it meets Mouzon's road from Hillsborough to Halifax (35 km). **Built in:**
  `bases[].region_lines: "keep"` (both maps' lines at every zoom), one relief (the seaboard's, zoom 7) under both, `bases[].region_zooms` (where the
  regional names come in), the region's names giving way only over the field's own sheet, and the map details describing both maps. Scope: any page
  that sets `region_lines` (only the brief); no other page changes.
- **The window (L-9): 85 W to 69.8 W, 30.8 N to 42.6 N**, from the places the brief draws (Savannah, Augusta and the Cherokee frontier to Boston and
  Newport) with about a degree of margin. Cut off: New England north of Boston, Canada (Quebec, Halifax), the Floridas (St. Augustine, Pensacola), the
  West Indies, the Ohio country west of 85 W. Relief and sea run on beyond it to 93 W to 61.5 W, 27 N to 46.5 N so the view fills any window.
- **Towns of the brief** (`Control places` CBP01-27): at their sites, Natural Earth or the chapter's own rows, each with its source, precision and
  confidence; a town may have no holder yet (`control` empty: a plain town mark; `battlefile.py` relaxed to allow it).
- **Other maps:** the fitted Sayer & Bennett scan is in the map details; Bonne 1781 and Lattré 1784 are linked there, not hosted (`other_maps`). (Since 23 Dec 2026 the scan is in the lead-up's map details; the brief is retired.)
- **The brief page** (`greene-operational-brief`) exists for now with its maps only, a camera plan from the theater (200 km bar, Savannah and Newport
  in view) to the regional window (100 km, Savannah to Petersburg; a placeholder moment, 22 Nov 1780, for Session 3 to set), `noindex` always
  (`tools/build.py PREVIEW_ONLY`), and no link from any existing page. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)

Morgan's answers to Session 2 (10 Dec 2026, evening):
- **Host the fitted Sayer & Bennett scan** ("Yes. comfortable hosting"), with the credit to Mount Vernon's Richard H. Brown collection (S241
  `may_host` updated). Scope: this map.
- **A names index for the brief** ("Yes. names index"), so the Period / Modern / Both place-names switch shows there; the switch reads
  "Period" for this war, not "Ancient". To be built in Session 3 with the journey's places. Scope: this chapter's new pages. (Retired on 23 Dec 2026, replaced by the lead-up, `greene-lead-up-1780`, View 1; D-426.)
