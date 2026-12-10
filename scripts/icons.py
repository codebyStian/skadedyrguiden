"""Ikonsett for Kryp.as: én enkel strektegning per type skadedyr (24 × 24, strek i currentColor).
Brukes inline (ingen ekstra nedlasting) i leksikonet, på temasidene, i diagnoseverktøyet og i søket.
icon(id) gir <svg> for en art i kb/species.json eller en gruppe (gnager, maur, veps, kre, tege, moll, kakerlakk, flatt, bille)."""

PATHS = {
    # gnager: kropp, øre, øye, hale
    "gnager": '<path d="M3.5 16.5c0-3.6 3.2-6.5 7.5-6.5 3.4 0 5.6 1.7 6.6 3.6l2.3.7c.7.2.9 1 .4 1.5l-1.3 1.2H5.4c-1 0-1.9-.2-1.9-.5z"/>'
              '<circle cx="14.6" cy="9.6" r="2.1"/><circle cx="18.3" cy="14" r=".55" fill="currentColor" stroke="none"/>'
              '<path d="M3.6 16.3c-1.4.2-2.1 1.5-1.2 2.6.9 1 2.6.6 3.6 2"/><path d="M8 17v2M13 17v2"/>',
    # maur: hode, bryst, bakkropp, bein og antenner
    "maur": '<circle cx="18.2" cy="7.6" r="2"/><ellipse cx="13.6" cy="11" rx="2.2" ry="1.5" transform="rotate(-35 13.6 11)"/>'
            '<ellipse cx="7.6" cy="15.4" rx="3.8" ry="2.9" transform="rotate(-35 7.6 15.4)"/>'
            '<path d="M19.6 6.2l1.6-2.4M18.6 5.7l.4-2.6M12.4 12.2l-1.6 4.6M14.2 12.2l.4 5M15 10.4l3.8 2.4"/>',
    # veps: stripet bakkropp, vinger, hode
    "veps": '<circle cx="18.6" cy="6.4" r="1.8"/><ellipse cx="14.8" cy="9.8" rx="2" ry="1.6" transform="rotate(-40 14.8 9.8)"/>'
            '<ellipse cx="8.6" cy="15.4" rx="4.8" ry="3" transform="rotate(-40 8.6 15.4)"/><path d="M6.1 14.3l3.1 3.7M8 12.8l3.1 3.7"/>'
            '<path d="M13.8 8.6c-1.6-3-4.4-4.6-7-4.2.8 2.6 3.4 4.4 7 4.6M19.8 5l1.2-2.2"/>',
    # kre (skjeggkre/sølvkre): avsmalnende kropp, lange antenner og tre halebørster
    "kre": '<path d="M18.4 7c-3.8.2-9.6 4.4-12.4 9.4 5.2-1.2 10.4-4.8 13-8.2.4-.7 0-1.2-.6-1.2z"/><path d="M10 11.6l1.8 2.2M13.2 9.4l1.6 2"/>'
           '<path d="M18.8 6.8c.8-1.8 1.8-3 3.2-3.8M18 6.6c0-1.8.4-3.2 1.2-4.6M6 16.4l-3.6 2.4M6.4 16.6L4.6 21M5.8 16.2l-4-.2"/>',
    # tege (veggedyr/svaletege): flat, rund kropp med ledd og seks bein
    "tege": '<ellipse cx="12" cy="13.6" rx="5.4" ry="6.2"/><path d="M10 6.6c.4-1.2 1.1-1.8 2-1.8s1.6.6 2 1.8"/>'
            '<path d="M7.2 11.4h9.6M6.8 14.4h10.4M7.4 17.2h9.2"/>'
            '<path d="M6.8 10.6L3.6 8.8M6.6 13.6H3M7 16.6l-3.2 2M17.2 10.6l3.2-1.8M17.4 13.6H21M17 16.6l3.2 2M11 5l-1.4-2M13 5l1.4-2"/>',
    # møll i hvilestilling: trekantede vinger og antenner
    "moll": '<path d="M12 6.4c-1.2 0-2 1-2.6 2.6L5.4 19.6c2.6.6 4.8-.2 6.6-2 1.8 1.8 4 2.6 6.6 2L14.6 9C14 7.4 13.2 6.4 12 6.4z"/>'
            '<path d="M12 8.6v8.6M11 6.6L8.6 3.6M13 6.6l2.4-3"/>',
    # kakerlakk: langstrakt kropp, skjold, lange antenner og bein
    "kakerlakk": '<path d="M12 6.6c-2.8 0-4.6 3-4.6 7s1.8 7 4.6 7 4.6-3 4.6-7-1.8-7-4.6-7z"/><path d="M8 10.4c2.6.8 5.4.8 8 0M12 10.8v9.6"/>'
                 '<path d="M10.8 6.8C9 4.6 7 3.4 4.4 3M13.2 6.8c1.8-2.2 3.8-3.4 6.4-3.8"/>'
                 '<path d="M7.6 12.6L4 11.4M7.4 15.4L3.6 16.6M8.2 18.2L5.4 21M16.4 12.6l3.6-1.2M16.6 15.4l3.8 1.2M15.8 18.2l2.8 2.8"/>',
    # flått: rund kropp, liten munndel og åtte bein
    "flatt": '<ellipse cx="12" cy="14" rx="5" ry="5.8"/><path d="M10.6 8.4c.2-1.4.7-2.4 1.4-2.4s1.2 1 1.4 2.4"/><path d="M9.4 12c1.6-.6 3.6-.6 5.2 0"/>'
             '<path d="M7.4 11.4L4.2 9.4M7 13.6l-3.6-.4M7.2 15.8l-3.4 1.4M8 17.8l-2.6 2.6M16.6 11.4l3.2-2M17 13.6l3.6-.4M16.8 15.8l3.4 1.4M16 17.8l2.6 2.6"/>',
    # bille (husbukk, borebille, barkbille, pelsbille)
    "bille": '<path d="M12 7.6c-3 0-5 3.2-5 6.8 0 3.4 2.2 6 5 6s5-2.6 5-6c0-3.6-2-6.8-5-6.8z"/><path d="M12 9.8v10.4"/>'
             '<path d="M10 7.8c.4-1.4 1.1-2.2 2-2.2s1.6.8 2 2.2M10.8 5.8L9 3.4M13.2 5.8L15 3.4"/>'
             '<path d="M7.2 12.4L4.2 11M7 15.4H3.6M7.6 18.2l-2.8 2M16.8 12.4l3-1.4M17 15.4h3.4M16.4 18.2l2.8 2"/>',
}

# art-id i kb/species.json (og noen artikkeltemaer) → ikon
SPECIES = {"mus": "gnager", "skogmus": "gnager", "rotte": "gnager", "veggedyr": "tege", "svaletege": "tege",
           "skjeggkre": "kre", "solvkre": "kre", "veps": "veps", "kjempetreveps": "veps", "stokkmaur": "maur",
           "skogsmaur": "maur", "jordmaur": "maur", "faraomaur": "maur", "melmoll": "moll", "klesmoll": "moll",
           "kakerlakk": "kakerlakk", "markkakerlakk": "kakerlakk", "flatt": "flatt", "husbukk": "bille",
           "borebille": "bille", "pelsbille": "bille", "barkbille": "bille",
           "brunpelsbille": "bille", "vand": "gnager", "rodmus": "gnager", "humle": "veps",
           "klatremus": "gnager", "pelsmoll": "moll", "brodbille": "bille"}


def icon(key, size=24, cls="ico", label=None):
    """Inline-SVG. Uten label er ikonet pynt (aria-hidden), med label får det role=img og tittel."""
    k = SPECIES.get(key, key)
    if k not in PATHS: return ""
    a11y = f'role="img" aria-label="{label}"' if label else 'aria-hidden="true" focusable="false"'
    return (f'<svg class="{cls}" width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
            f'stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" {a11y}>{PATHS[k]}</svg>')
