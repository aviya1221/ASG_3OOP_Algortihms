# Elevator allocation: Best Insertion, with a simulator (Aviya Cohen)

When a passenger calls an elevator and enters the target floor, the method decides at once which car to send. The decision is final. The goal is the lowest total waiting time, measured for each passenger from the call until arrival at the target floor.

## The idea

For every car, insert the new pickup and drop-off into the car's planned route, and add up what that costs:

```
cost(car) = estimated time from the call until the new passenger arrives
          + for each passenger already assigned to this car: how much later they now arrive
```

The car with the lowest cost gets the request. A car that would be full at the pickup is skipped, unless all of them would be. A tie goes to the car listed first, so the same input always gives the same answer.

A passenger who joins a stop the car already makes adds only the boarding time. This is how people going to the same floor end up in the same car.

The method is greedy: it uses only what is known at the time of the call and never changes an earlier decision, so it does not guarantee the lowest possible total.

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
```

The scores are floors for `nearest_car` and seconds for the other two. The two baselines send E1 because it is closer. `best_insertion` sends E2, because two extra stops for E1 would delay its 6 passengers.

## Run the simulator

From this folder:

```
python -m pip install -r requirements.txt
python -m app.elevator_sim config/run.json
python -m app.elevator_sim config/run.json --method nearest_car --name mixed-nearest
python -m app.elevator_sim config/run.json --view --speed 60
```

The first run simulates one hour of mixed traffic in the default class building with `best_insertion`. The second gives the same requests to another method (`nearest_car` or `eta`), and the third shows the run in 3D. Each run writes `results/<name>.output.csv`, with every allocation, pickup and drop-off, and `results/<name>.summary.json`, with the waiting times.

To use your own files in the class formats, copy `config/run-example-small.json` and set `simulation_config` to your building JSON and `requests_file` to your request list CSV. To generate requests instead, copy `config/run.json` and change its `generator` section.

## Complexity

With M cars and N floors, one decision takes O(M·N) time and O(M·N) memory including the state of the cars, and nothing is kept between requests. The same method runs on an ESP32, where the slowest of 43,956 decisions took 2.95 ms.

## Results

Default class building (20 floors, 4 cars), one hour of traffic, average of 10 random seeds. Change in total waiting time against `nearest_car`:

| Traffic | 10 calls/min | 20 calls/min |
|---------|-------------:|-------------:|
| Up-peak | −26.8 % | −18.8 % |
| Mixed (lunchtime) | −6.1 % | −10.9 % |
| Down-peak | −9.6 % | −12.5 % |
| Inter-floor | −5.1 % | −4.4 % |

The price is more travel: the cars drive 19 to 88 % more floors. In 10 small cases where all assignments could be checked, the method was on average 7.7 % above the lowest possible total. Full tables: [comparison.md](results/evaluation/comparison.md) and [optimality-gap.md](results/evaluation/optimality-gap.md).

## Files

| Path | Content |
|------|---------|
| `app/elevator_sim/allocation.py` | The three methods: `best_insertion` and the baselines `nearest_car` and `eta` (earliest pickup) |
| `app/elevator_sim/route.py` | Where a new pickup and drop-off go in a car's route |
| `app/elevator_sim/engine.py` | The simulation: car motion, doors, boarding, capacity |
| `app/elevator_sim/requests.py` | Request list reader and generator |
| `app/elevator_sim/view3d.py` | The 3D view |
| `config/`, `schemas/` | Building and run files, and the JSON schemas that check them |
| `data/requests/`, `results/` | Request lists, their outputs and the evaluation reports |
| `example.py` | The example above |

This is a copy of the simulator from [aviya1221/ASG3_OOP](https://github.com/aviya1221/ASG3_OOP), which also has the design documents, the tests and the ESP32 firmware. Comments such as "doc 07" refer to the numbered files in its `docs/` folder.
