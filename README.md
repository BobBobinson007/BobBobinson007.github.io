# minx – Vanilla Survival Server

Interaktive Server-Seite: https://bobbobinson007.github.io/

Inhalt:

- **Beitreten** – Einrichtungs-Guide als **Overlay-Wizard** (wie das Spieler-
  Dashboard): poppt bei „Kopieren“ neben der IP auf (auch per Nav-Link),
  „Weiter“ führt Schritt für Schritt: Discord & Whitelist → Version
  (**26.2 empfohlen**, alle Versionen 1.8–26.3 möglich) → **Simple Voice
  Chat** (empfohlen) → Server beitreten. Keine Mods nötig.
- **Statistiken** – Spielerstatistiken aus aktueller und alter Welt,
  automatisch pro Spieler zusammengeführt. Jeder Spieler bekommt automatisch
  ein persönliches Dashboard: Skin, Kennzahlen, Distanz-Aufschlüsselung,
  Lieblingsblöcke/-Items und Fakten. Animiert, mobil-optimiert, per Link teilbar.
- **Gebäude** – Bildergalerie. Bilder in `galerie/` legen und in
  `daten/galerie.json` eintragen, sie erscheinen automatisch auf der Seite.
- **Regeln** – die Serverregeln.
- **Server-IP** – `minxserver.duckdns.org`, mit Live-Status (online/offline,
  Spielerzahl) und Online-Badge ganz oben im Header (Hover zeigt, wer online ist).

## Daten

Die JSON-Dateien in `daten/` werden vom Exporter auf dem Server erzeugt
(lokal auf dem Server) und automatisch gepusht.
Nur freigegebene Felder, keine Koordinaten, keine IPs. Details: SCHNITTSTELLE.md.

## Redesign (2026-12)

- Die Server-Seite liegt unter `minx/index.html`, Wrapped-Übersicht und -Stories
  unter `minx/spieler/`. Quest-Kalender, Schutz, Uptime und Filmstreifen sind
  von der Seite entfernt; die Galerie-Bilder laufen als Graustufen-Hintergrund.
- **Wrapped bauen:** `python3 scripts/wrapped_bauen.py` erzeugt aus
  `daten/statistiken.json` alle Story-Seiten (Vorlage `minx/wrapped-vorlage.html`)
  und die Übersicht. Der Exporter sollte das nach jedem Export aufrufen.
- **Ton:** `audio/ton.js` – Effekte aus Kenney „Interface Sounds“ (CC0,
  `audio/KENNEY-LICENSE.txt`). Musik läuft als eingebetteter Player der
  offiziellen C418-Uploads auf YouTube, nichts wird mitgeliefert.
- In `minx/index.html` aktualisiert der Exporter weiterhin den Block zwischen
  `/*DATEN-BEGIN*/` und `/*DATEN-END*/`.
