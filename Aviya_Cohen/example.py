"""One allocation decision, scored by the four methods. Run: python example.py"""
from app.elevator_sim.allocation import REGISTRY
from app.elevator_sim.config import Building, ElevatorSpec
from app.elevator_sim.requests import Request
from app.elevator_sim.route import PlanStop
from app.elevator_sim.state import BuildingState, ElevatorState

FLOORS = range(20)


def car(name: str) -> ElevatorSpec:
    return ElevatorSpec(id=name, served_floors=frozenset(FLOORS), initial_floor=0,
                        max_speed=1.0, acceleration=0.5, door_open_s=2.0, door_close_s=2.5,
                        max_persons=13, max_weight_kg=1000, boarding_mean_s=1.2,
                        boarding_std_s=0.3, boarding_min_s=0.3)


building = Building(name="example", floors=tuple(FLOORS), lobby=0, seed=0,
                    elevators=(car("E1"), car("E2")))

# E1 is at floor 2, going up with 6 passengers: 3 leave at floor 12 and 3 at floor 15.
# E2 is empty and idle at floor 9.
state = BuildingState(time_s=100.0, cars=(
    ElevatorState("E1", position=2.0, next_floor=3, direction=1, load=6,
                  stops=(PlanStop(12, 1, on=0, off=3), PlanStop(15, 1, on=0, off=3))),
    ElevatorState("E2", position=9.0, next_floor=9, direction=0, load=0, stops=()),
))
request = Request("R1", time_s=100.0, src=4, dst=8)

print(f"request: floor {request.src} to floor {request.dst}")
for name in REGISTRY.names():
    method = REGISTRY.get(name, building, passenger_weight_kg=75)
    scores = ", ".join(f"{c.elevator_id} {method.evaluate_in(request, c, state)[0]:.1f}" for c in state.cars)
    print(f"{name:15} scores: {scores}  ->  {method.allocate(request, state)}")
