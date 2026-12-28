# Beacon early-fault model

Finds a slow engine fault before the warning light, using readings any OBD plug can take. It needs no lab equipment and no labelled faults from the cab itself.

## How it works

An engine computer keeps correcting how much fuel it adds. A healthy car's correction stays near its own usual value. Faults push it away.

1. **Learn.** The first 25 trips teach the model what is normal for this cab.
2. **Alarm (a plain rule).** The last 5 trips are compared with the 20 before them. If the correction has moved well outside this cab's usual spread two trips running, an alert opens.
3. **Cause (machine learning).** The model looks at how the change differs between idling and hard driving, then says *air leak*, *air sensor reads low*, *air sensor reads high* or *not sure*.
4. The alert stays open until the reading comes back to normal or `repaired()` is called.

## Try it

    python3 -m pip install scikit-learn numpy pandas    # trained with scikit-learn 1.9.1
    python3 demo.py

```python
from beacon_model import load
new_cab = load()
cab = new_cab()
cab.add([2.3, 1.6, 0.8, 0.8], 31)   # fuel correction % at idle, gentle, normal and hard driving; outside temperature
```

`battery()` in the same file is a separate plain rule for charging voltage.

## Results

Tested on 151 real cars, each scored by a model that had never seen it. The faults were added by us to real trips.

| Fault | Caught within 10 trips |
|---|---|
| Air leak, 2 mm hole | 29% |
| Air leak, 3 mm hole | 86% |
| Air leak, 4 mm or 6 mm hole | 100% |
| Air sensor 5% low / 10% low / 15% low | 52% / 97% / 99% |
| Air sensor 5% high / 10% high / 15% high | 33% / 74% / 87% |
| Weak fuel supply (never trained on) | 57% |

For faults that build up over 15 trips, the 10 trips are counted from the end of the build-up.

False alarms: 11 in about 12,000 real trips with no fault added, 0.92 per 1,000. Some may be real faults, since nobody inspected the cars.

Cause named, 10 trips after the alert (right / not sure / wrong):

| Real cause | Beacon model | Simple hand-written rule |
|---|---|---|
| Air leak | 85 / 10 / 5 | 66 / 0 / 34 |
| Air sensor reads low | 93 / 6 / 1 | 95 / 1 / 3 |
| Air sensor reads high | 99 / 0 / 0 | 99 / 0 / 1 |

**What the machine learning adds:** we also tried it for raising the alarm. It caught only slightly more than the plain rule, so the plain rule does that job. The machine learning earns its place by naming air leaks correctly.

**One limit against each car's own normal:** on the same practice faults, a fixed 10% limit for every car caught 44% of 3 mm leaks with 5.8 false alarms per 1,000 trips. Comparing each car with itself caught 86% with 0.9. Run `python3 test_fixed_limit.py` after `train.py` to repeat it.

**A different car:** on one healthy Toyota Etios (80 trips, 56 of them after learning) it raised no alerts. That car has no airflow meter, so airflow was worked out from manifold pressure and engine speed.

## What it can't claim yet

- The faults are simulated. Their shapes were measured on one test-bench engine with real leaks and sensor errors, then added to real trips.
- The 151 cars are American, and their trips are short. No Indian cab has been tested.
- It can't see faults that barely change fuel correction, such as a wrong pressure sensor.
- A fault already there when the plug is fitted looks normal to it.
- The "not sure" cut-offs were adjusted using these same cars, so expect slightly weaker cause results on new ones.
- `car478.csv` is a real car whose correction climbed over months. It rose most at idle, which hints at an air leak, but the model ends on *not sure* and no garage checked it.

## Rebuild it

    python3 prep.py <folder of VED weekly csv files>
    export VED_STATIC=<path to VED_Static_Data_ICE&HEV.xlsx>
    python3 train.py
    python3 test.py
    python3 test_etios.py <carOBD folder>

## In the browser

`export_js.py` writes the trained model to `site/model-data.js` for the website's demo:

    python3 export_js.py 530 108

The two numbers are the VED car to show and the trip to stop at. Run it from the folder that holds `trips.pkl`.

## Data

- **VED** (Vehicle Energy Dataset, Ann Arbor, Apache 2.0): the 151 cars and `car478.csv`.
- **LiU-ICE** (Linköping University engine benchmark): the shape of each fault. Its page states no licence, so none of its data is copied here.
- **carOBD**: the Toyota Etios trips.
- **LEVIN** (Indian cars): used to check the battery rule. Its fault-code column is empty placeholders.
- **Chinese fleet fault dataset**: not used. Its records are computer-generated.
