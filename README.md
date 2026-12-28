<img src="brand/app-icon.svg" width="88" alt="Beacon logo">

# Beacon

Website and working demo app for Beacon, a plug-in device that reads a taxi's engine on every trip and tells the fleet owner what to fix. The site and the app run in English and Hindi. By Team TART, BITS Pilani.

Design: [Figma](https://www.figma.com/design/M7WVf5H01hjxrC5Y5djuJ8)

## Run it

No build step. On a Mac, double-click `start.command`. It starts a local server and opens the site.

Or do it by hand:

```sh
cd site
python3 -m http.server 8000
```

Then visit http://localhost:8000. To put it online, point Vercel, Netlify or GitHub Pages at `site`. Three.js loads from jsDelivr, so the live 3D cars need an internet connection. Without it, still pictures take their place and everything else works.

## What's here

| Folder | What it holds |
|---|---|
| `site/` | The website and the app. Plain HTML, CSS and JavaScript |
| `3d/` | The taxi model (`taxi.glb`) and the Blender scripts that built and rendered it |
| `3d/cars/` | The small car, the SUV and the luxury car: Blender files and the scripts that build them |
| `model/` | The fault model: a rule that raises the alert and machine learning that names the cause. Has its own README with the test results |
| `brand/` | The logo as SVG and PNG |
| `fault-rule/` | The first version of the rule, kept for reference |
| `tests/` | A run through every button, on desktop and phone sizes |

Inside `site/`:

| File | Job |
|---|---|
| `home.js` | The website: hero slider, one car's 116 trips, chat, driver screen, plates, crash countdown, test results, price |
| `app.js` | The app: owner pages and insurer pages |
| `store.js` | The shared record both sides read and change, saved in the browser |
| `data.js` | Real trip data and test results at the top, sample data below |
| `model.js` | The model demo and the "How we built it" section |
| `model-data.js` | The trained model, one real car to try it on, and 15,558 real trips for the picture. Written by `model/export_js.py` |
| `i18n.js` | The language slider. Swaps English for Hindi as text appears |
| `hi.js` | Every Hindi translation. Edit the right-hand side to change one |
| `car3d.js` | The live 3D cars |
| `taxi-model.js` | `3d/taxi.glb` as text, so it loads anywhere the page does |
| `small-model.js`, `suv-model.js`, `luxury-model.js` | The other three cars, loaded only when someone picks one |

## What is real and what is a sample

**Real:** the 116-trip chart and the 151-car chart. They come from the [Vehicle Energy Dataset](https://github.com/gsoh/VED) (petrol and hybrid cars in Ann Arbor, US, 2017 to 2018).

**Real cars, simulated faults:** the "we hid faults in them" results. See `model/README.md`.

**Sample or simulated:** the fleet, drivers, emergency contacts, live readings, faults, trips in the app, crashes and their messages, customers, claims and prices. No real device, garage, WhatsApp message or insurer is connected.

## Kits and prices

| Kit | Price | What's in it |
|---|---|---|
| **Pro** (main product) | ₹5,999 | Everything: the plug, a dashcam, one screen for both, crash messages, video proof for claims |
| Plug with screen | ₹4,200 | The plug and a driver screen (₹1,200 add-on) |
| Plug | ₹3,000 | Early warnings, the fleet board, crash messages |

Each cab then costs ₹250 a month. Car owners pay ₹7,499 for Pro with the first year of service, then ₹999 a year. Prices live in `KITS`, `FEE` and `OWN` in `site/data.js`, and the website and app both read them from there. The hardware is at concept stage.

## Crash messages

Every kit, including the plug alone, is meant to do this. A hard hit followed by a stop counts as a possible crash. The fleet manager is told straight away and the driver is asked if they're okay, on their screen if the cab has one or on their phone. With no answer in 15 seconds, the cab's emergency contacts are messaged with the time and place, without anyone pressing a button. Change the wait with `WAIT` in `site/data.js`.

This is a simulation of the plan. The sensor isn't built, the way it tells a crash from a pothole hasn't been tested, and a badly damaged plug or no phone signal could stop a message going out.

## The fault model

Each cab is compared with its own normal, learned over its first 25 trips. On 151 real cars (15,558 trips) it raised 11 alerts, about one for every 1,000 trips. No garage checked those cars, so all 11 are counted as false alarms. With simulated faults added, it caught 86% of 3 mm air leaks and every 4 mm one within ten trips. No Indian cabs have been tested.

A plain rule raises the alert. Machine learning names the cause. The full results and limits are in `model/README.md`.

The website runs the trained model in the browser, in the "Now you break the car" section. `model/export_js.py` writes it to `site/model-data.js`, and `site/model.js` uses it. On 600 test cases it gave the same answers as the Python version.

The app does **not** run this model. Its faults are sample data, so the "break something" buttons work without a car.

## Tests

```sh
npm install three@0.180.0
pip install playwright
(cd site && python3 -m http.server 8124) &
python3 tests/flow.py
```

It uses Chrome at `/usr/bin/google-chrome`; change the path in `tests/flow.py` if yours is elsewhere.

## The other three cars

`3d/cars/build.py` draws the bodies from scratch and takes the engine, battery, seats and running gear from `3d/taxi.glb`, moved to fit each car. Every part keeps the same name as on the taxi, so the site can pull any car apart, see through it and light up a fault.

```
blender --background --python 3d/cars/build.py -- suv small luxury
```

It saves a `.blend` file for each car, and `.glb` files and pictures in `3d/cars/out/`. Before one goes on the site, shrink it with `gltf-transform` (prune, weld, simplify at 0.0003, quantize) and save it as text in `site/<name>-model.js`. Its wheel size and number plate positions are in `out/<name>.json`, and go in `MODELS` at the top of `site/car3d.js`.

## Rebuilding the taxi

The scripts need Blender's `bpy` package and five models in `3d/models/`, which aren't included: `hatch.glb`, `engine.glb`, `air.glb`, `batt.glb` and `muff.glb`. See the credits for where they come from.

## Credits

- Car: "Hot Hatchback" by [vinish.dev](https://vinish.dev), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Recoloured, made right-hand drive, split into parts and given new number plates.
- Engine, battery, air filter and exhaust: [grab3d](https://grab3d.com), CC0.
- Fonts: Barlow and Barlow Condensed, Anek Latin for the rupee sign and Anek Devanagari for Hindi, all under the SIL Open Font License.
- [three.js](https://threejs.org), MIT.
