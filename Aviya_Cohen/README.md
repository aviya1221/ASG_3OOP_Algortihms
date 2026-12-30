# Elevator allocation: the `weighted` method, with a simulator (Aviya Cohen)

When a passenger calls an elevator and enters the target floor, the method decides at once which car to send. The decision is final. The goal is the lowest total waiting time, measured for each passenger from the call until arrival at the target floor.

## The idea

For every car, try to insert the new pickup and drop-off at every position of the car's planned route, and give each try a score:

```
score = how much the total waiting time grows
        (the new passenger, and everyone already assigned to this car)
      + price x how much longer the car's route gets

price = 0.25 x (people waiting or on board in the whole building) / (number of cars)
```

The lowest score wins. It gives both the car and the place of the two new stops in its route.

- **Why a price.** A longer route also delays the calls that come later. In a busy building there are many people to delay, so the price is high; in an almost empty building it is close to 0.
- **Detours are allowed.** A car may carry a passenger away from the target floor for a while, if this lowers the score.
- **Same floor, same car.** A passenger who joins a stop the car already makes adds only the boarding time. This is how people going to the same floor end up in the same car.
- **Full cars.** A place in the route where the car would be too full is used only if every car would be too full. A tie goes to the car listed first, so the same input always gives the same answer.

The method is greedy: it uses only what is known at the time of the call and never changes the car of a passenger, so it does not guarantee the lowest possible total.

Two weights in `config/run.json` (`floor_weight`, `cabin_weight`) can make a second at the floor count more or less than a second in the car, and `allow_detour` switches the detours off. The results below use equal weights with detours.

The first version of this folder had the method `best_insertion`. It is still here: it has no price and no detours, and each car has only one possible place for the new stops.

## Example of one decision

From this folder, with Python 3 (tested with 3.13) and no packages to install:

```
python example.py
```

E1 is at floor 2, going up with 6 passengers to floors 12 and 15. E2 is empty at floor 9. A passenger calls from floor 4 to floor 8.

```
request: floor 4 to floor 8
nearest_car     scores: E1 2.0, E2 5.0  ->  E1
eta             scores: E1 6.0, E2 9.0  ->  E1
best_insertion  scores: E1 108.1, E2 18.7  ->  E2
weighted        scores: E1 80.7, E2 37.0  ->  E2
```

The scores are floors for `nearest_car` and seconds for the others. The two baselines, `nearest_car` and `eta`, send E1 because it is closer. `best_insertion` and `weighted` send E2, because two extra stops for E1 would delay its 6 passengers.

## Run the simulator

From this folder:

```
python -m pip install -r requirements.txt
python -m app.elevator_sim config/run.json
python -m app.elevator_sim config/run.json --method nearest_car --name mixed-nearest
python -m app.elevator_sim config/run.json --view --speed 60
```

The first run simulates one hour of mixed traffic in the default class building with `weighted`. The second gives the same requests to another method (`nearest_car`, `eta` or `best_insertion`), and the third shows the run in 3D. Each run writes `results/<name>.output.csv`, with every allocation, pickup and drop-off, and `results/<name>.summary.json`, with the waiting times.

To use your own files in the class formats, copy `config/run-example-small.json` and set `simulation_config` to your building JSON and `requests_file` to your request list CSV. To generate requests instead, copy `config/run.json` and change its `generator` section.

## Complexity

With K planned stops in a car, there are about K² pairs of places for the two new stops, and each one takes O(K) work. One decision takes O(K³) time per car, and nothing is kept between requests. K stays small: the longest route in the runs below had 22 stops. The same method runs on an ESP32, where the slowest decision took 5.3 ms.

## Results

Default class building (20 floors, 4 cars), one hour of traffic, average of 10 random seeds. Change in total waiting time of `weighted` against `nearest_car`:

| Traffic | 10 calls/min | 20 calls/min |
|---------|-------------:|-------------:|
| Up-peak | −25.9 % | −22.4 % |
| Mixed (lunchtime) | −12.5 % | −17.2 % |
| Down-peak | −15.9 % | −20.4 % |
| Inter-floor | −13.1 % | −11.9 % |

Against `best_insertion` the total is 5.3 % lower at 10 calls/min and 7.2 % lower at 20 calls/min. Only in up-peak at 10 calls/min is `best_insertion` better, by 1.3 %.

The gain has a cost. The cars drive 8 to 53 % more floors than with `nearest_car`, and about 4 % of the passengers at 10 calls/min and 11 % at 20 calls/min ride the wrong way for a while. In 10 small cases where all assignments could be checked, the method was on average 4.7 % above the lowest total of a fixed assignment without detours. Full tables: [comparison.md](results/evaluation/comparison.md) and [optimality-gap.md](results/evaluation/optimality-gap.md).

## Files

| Path | Content |
|------|---------|
| `app/elevator_sim/weighted.py` | The method `weighted` |
| `app/elevator_sim/allocation.py` | `best_insertion` and the baselines `nearest_car` and `eta` (earliest pickup) |
| `app/elevator_sim/route.py` | Where a new pickup and drop-off go in a car's route |
| `app/elevator_sim/engine.py` | The simulation: car motion, doors, boarding, capacity |
| `app/elevator_sim/requests.py` | Request list reader and generator |
| `app/elevator_sim/view3d.py` | The 3D view |
| `config/`, `schemas/` | Building and run files, and the JSON schemas that check them |
| `data/requests/`, `results/` | Request lists, their outputs and the evaluation reports |
| `example.py` | The example above |

This is a copy of the simulator from [aviya1221/ASG3_OOP](https://github.com/aviya1221/ASG3_OOP), which also has the design documents, the tests and the ESP32 firmware. Comments such as "doc 07" refer to the numbered files in its `docs/` folder.
