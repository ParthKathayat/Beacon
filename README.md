# Beacon

Website and working demo app for Beacon, a plug-in device that reads a taxi's engine on every trip and tells the fleet owner what to fix. By Team TART, BITS Pilani.

Design: [Figma](https://www.figma.com/design/M7WVf5H01hjxrC5Y5djuJ8)

## Run it

No build step. On a Mac, double-click `start.command`. It starts a local server and opens the site.

Or do it by hand:

```sh
cd site
python3 -m http.server 8000
```

Then visit http://localhost:8000. To put it online, point Vercel, Netlify or GitHub Pages at `site`. Three.js loads from jsDelivr, so the live 3D taxi needs an internet connection. Without it, still pictures take its place and everything else works.

## What's here

| Folder | What it holds |
|---|---|
| `site/` | The website and the app. Plain HTML, CSS and JavaScript |
| `3d/` | The taxi model (`taxi.glb`) and the Blender scripts that built and rendered it |
| `fault-rule/` | The fault rule and how it was checked on real cars |
| `tests/` | A run through every button, on desktop and phone sizes |

Inside `site/`:

| File | Job |
|---|---|
| `home.js` | The website: hero slider, 52 trips, chat, plates, price |
| `app.js` | The app: owner pages and insurer pages |
| `store.js` | The shared record both sides read and change, saved in the browser |
| `data.js` | Real trip data at the top, sample data below it |
| `car3d.js` | The live 3D taxi |
| `taxi-model.js` | `3d/taxi.glb` as text, so it loads anywhere the page does |

## What is real and what is a sample

**Real:** the 52-trip chart and the 151-car chart. They come from the [Vehicle Energy Dataset](https://github.com/gsoh/VED) (petrol cars in Ann Arbor, US, 2017 to 2018).

**Sample or simulated:** the fleet, drivers, live readings, faults, trips in the app, crashes, customers, claims and prices. No real device, garage, WhatsApp message or insurer is connected.

## The fault rule

A car is flagged when the median of its long-term fuel trim over the last 10 trips goes past 10% either way. On 151 usable cars (14,450 trips) it flagged 14. No garage has confirmed those faults and no Indian cabs have been tested. An earlier version, which compared each car with its own start, also raised false alarms on 18 of 112 stable cars.

This is a fixed rule, not machine learning.

## Tests

```sh
npm install three@0.180.0
pip install playwright
(cd site && python3 -m http.server 8124) &
python3 tests/flow.py
```

It uses Chrome at `/usr/bin/google-chrome`; change the path in `tests/flow.py` if yours is elsewhere.

## Rebuilding the taxi

The scripts need Blender's `bpy` package and five models in `3d/models/`, which aren't included: `hatch.glb`, `engine.glb`, `air.glb`, `batt.glb` and `muff.glb`. See the credits for where they come from.

## Credits

- Car: "Hot Hatchback" by [vinish.dev](https://vinish.dev), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recoloured, made right-hand drive, split into parts and given new number plates.
- Engine, battery, air filter and exhaust: [grab3d](https://grab3d.com), CC0.
- Fonts: Barlow and Barlow Condensed, and Anek Latin for the rupee sign, all under the SIL Open Font License.
- [three.js](https://threejs.org), MIT.
