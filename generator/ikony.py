"""Ikony SVG (obrys 1.8, 24x24) wstawiane do szablonów i treści przez {{icon:nazwa}}."""


ICONS = {
    "wozek": '<path d="M4.5 3.5h2.25l1.25 8h6.5"/><path d="M7.5 7.5h5"/><path d="M14.5 11.5l2 5h3"/><circle cx="10" cy="16.5" r="4.5"/><circle cx="10" cy="16.5" r="1"/><circle cx="18.5" cy="20" r="1.3"/>',
    "phone": '<path d="M5 4h3l2 5-2.5 1.5a11 11 0 0 0 6 6L15 14l5 2v3a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/>',
    "pin": '<path d="M12 21s-7-6.2-7-11.5a7 7 0 0 1 14 0C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/>',
    "calendar": '<rect x="3.5" y="5" width="17" height="15.5" rx="3"/><path d="M8 3v4M16 3v4M3.5 10h17"/>',
    "arrow": '<path d="M5 12h14M13 6l6 6-6 6"/>',
    "arrow-left": '<path d="M19 12H5M11 6l-6 6 6 6"/>',
    "chev": '<path d="m6 9 6 6 6-6"/>',
    "chev-right": '<path d="m9 6 6 6-6 6"/>',
    "menu": '<path d="M4 7h16M4 12h16M4 17h10"/>',
    "close": '<path d="M6 6l12 12M18 6 6 18"/>',
    "mail": '<rect x="3" y="5" width="18" height="14" rx="3"/><path d="m4 7 8 6 8-6"/>',
    "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
    "check": '<path d="m5 12.5 4.5 4.5L19 7.5"/>',
    "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.4 7.5 9.5 4.3-1.1 7.5-4.9 7.5-9.5V6z"/><path d="m8.5 12 2.5 2.5 4.5-5"/>',
    "users": '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.2a6.5 6.5 0 0 1 3.5 5.8"/>',
    "spine": '<rect x="8" y="2.5" width="8" height="3.5" rx="1.6"/><rect x="7" y="8" width="10" height="3.5" rx="1.6"/><rect x="7.5" y="13.5" width="9" height="3.5" rx="1.6"/><rect x="8.5" y="19" width="7" height="2.8" rx="1.4"/>',
    "foot": '<path d="M8.5 21c-2.4 0-3.5-1.7-3.5-4 0-3 2-4.5 2-8 0-2.5 1.5-4 3.5-4S14 6.6 14 9c0 3.5-1 4.5-1 7.5 0 2.5-1.6 4.5-4.5 4.5z"/><circle cx="16.5" cy="5" r="1.3"/><circle cx="19" cy="7.8" r="1.1"/><circle cx="19.8" cy="11" r="1"/>',
    "run": '<circle cx="14.5" cy="4.5" r="2"/><path d="M8 21l2.5-5.5 3 2.5V22M6 11.5l3-3.5 4.5.5 2.5 3.5 3 1M10.5 15.5 13 9"/>',
    "scan": '<path d="M4 8V5.5A1.5 1.5 0 0 1 5.5 4H8M16 4h2.5A1.5 1.5 0 0 1 20 5.5V8M20 16v2.5a1.5 1.5 0 0 1-1.5 1.5H16M8 20H5.5A1.5 1.5 0 0 1 4 18.5V16"/><path d="M12 7v10M9 9.5h6M9.5 14.5h5"/>',
    "leaf": '<path d="M5 19c0-8 5-13 15-14-1 10-6 15-14 15"/><path d="M5 19c3-4 6-7 10-9"/>',
    "sparkle": '<path d="M12 3.5 13.8 10 20.5 12l-6.7 2L12 20.5 10.2 14 3.5 12l6.7-2z"/><path d="M19 3v3M17.5 4.5h3"/>',
    "crutch": '<path d="M9 3h6M12 3v6M8.5 9h7M12 9v12M10 15h4"/>',
    "cart": '<path d="M3 4h2.5l2.3 11h10l2-8H7"/><circle cx="9.5" cy="19.5" r="1.5"/><circle cx="17" cy="19.5" r="1.5"/>',
    "stethoscope": '<path d="M6 3v6a4 4 0 0 0 8 0V3"/><path d="M10 13v2.5a5 5 0 0 0 10 0V13"/><circle cx="20" cy="11" r="2"/>',
    "child": '<circle cx="12" cy="5" r="2.5"/><path d="M8 11h8M12 9v6M9.5 21l2.5-6 2.5 6"/>',
    "home": '<path d="M4 11 12 4l8 7v9H4z"/><path d="M10 20v-5h4v5"/>',
    "star": '<path d="m12 4 2.4 5 5.4.6-4 3.8 1 5.4L12 16.3 7.2 18.8l1-5.4-4-3.8 5.4-.6z"/>',
    "nail": '<rect x="7" y="3.5" width="10" height="17" rx="5"/><path d="M9.5 9h5"/>',
    "drop": '<path d="M12 3.5s6 6.4 6 10.5a6 6 0 0 1-12 0C6 9.9 12 3.5 12 3.5z"/>',
    "map": '<path d="m3.5 6.5 5.5-2 6 2 5.5-2v13l-5.5 2-6-2-5.5 2z"/><path d="M9 4.5v13M15 6.5v13"/>',
    "a11y": '<circle cx="12" cy="4.5" r="1.8"/><path d="M4.5 8.5 12 10l7.5-1.5M12 10v4.5M12 14.5 9 21M12 14.5l3 6.5"/>',
    "text": '<path d="M4 7V5h11v2M9.5 5v14M7 19h5"/><path d="M14 12v-1.5h6V12M17 10.5V19M15.5 19h3"/>',
    "contrast": '<circle cx="12" cy="12" r="8.5"/><path d="M12 3.5a8.5 8.5 0 0 1 0 17z" fill="currentColor" stroke="none"/>',
    "link": '<path d="M9.5 6.5H7a3.5 3.5 0 0 0 0 7h2.5M14.5 6.5H17a3.5 3.5 0 0 1 0 7h-2.5M8.5 10h7M4 19h16"/>',
    "pause": '<circle cx="12" cy="12" r="8.5"/><path d="M10 9v6M14 9v6"/>',
    "spacing": '<path d="M11 6h9M11 12h9M11 18h9M5.5 4v16M3.5 6.5l2-2.5 2 2.5M3.5 17.5l2 2.5 2-2.5"/>',
    "font": '<path d="M2.5 19 7.5 5l5 14M4.3 14h6.4M20.5 11.5V19"/><circle cx="17.3" cy="15.8" r="3.2"/>',
    "cursor": '<path d="M5.5 3.5 19 11.2l-6.1 1.7 3.2 6.6-2.8 1.3-3.2-6.6-4.6 4z" fill="currentColor" fill-opacity=".18"/>',
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="3.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="3.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="3.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="3.2"/>',
    "layers": '<path d="M5 7.5c4.5-2 9.5-2 14 0M5 12c4.5-2 9.5-2 14 0M5 16.5c4.5-2 9.5-2 14 0"/>',
    "bed": '<path d="M3.5 18.5V7M3.5 15h17v3.5M20.5 15v-3a2.5 2.5 0 0 0-2.5-2.5h-7.5V15"/><circle cx="7" cy="11.5" r="1.8"/>',
    "search": '<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    "file-check": '<path d="M14 3.5H7.5a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2h9a2 2 0 0 0 2-2V8z"/><path d="M14 3.5V8h4.5M9 14l2 2 4-4"/>',
    "fb": '<path d="M14 21v-7.5h2.6l.4-3H14V8.7c0-.9.3-1.5 1.6-1.5H17V4.5a19 19 0 0 0-2.3-.1c-2.3 0-3.7 1.4-3.7 3.9v2.2H8.5v3H11V21"/>',
}


def icon(name, cls=""):
    """Ikona SVG z ICONS (dekoracyjna, aria-hidden); opcjonalna klasa CSS."""
    c = f' class="{cls}"' if cls else ""
    return (f'<svg{c} viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[name]}</svg>')
