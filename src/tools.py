"""
Tools for the Ride Price Comparison agent.
Simulates Uber and Rapido pricing for Indian cities.
"""
import random
from langchain_core.tools import tool

# --- Distance simulation for common Indian city routes ---
KNOWN_ROUTES: dict[tuple[str, str], float] = {
    ("koramangala", "whitefield"): 18.5,
    ("whitefield", "koramangala"): 18.5,
    ("koramangala", "airport"): 35.0,
    ("airport", "koramangala"): 35.0,
    ("indiranagar", "electronic city"): 22.0,
    ("electronic city", "indiranagar"): 22.0,
    ("mg road", "hebbal"): 14.0,
    ("hebbal", "mg road"): 14.0,
    ("marathahalli", "whitefield"): 8.0,
    ("whitefield", "marathahalli"): 8.0,
    ("hsr layout", "silk board"): 3.5,
    ("silk board", "hsr layout"): 3.5,
    ("jayanagar", "rajajinagar"): 12.0,
    ("rajajinagar", "jayanagar"): 12.0,
    ("btm layout", "yelahanka"): 26.0,
    ("yelahanka", "btm layout"): 26.0,
    ("bandra", "andheri"): 8.0,
    ("andheri", "bandra"): 8.0,
    ("bandra", "airport"): 10.0,
    ("airport", "bandra"): 10.0,
    ("dadar", "kurla"): 5.5,
    ("kurla", "dadar"): 5.5,
    ("connaught place", "gurgaon"): 30.0,
    ("gurgaon", "connaught place"): 30.0,
    ("hauz khas", "saket"): 4.0,
    ("saket", "hauz khas"): 4.0,
}

# Pricing configs
UBER_VEHICLES = {
    "Uber Moto": {"base": 20, "per_km": 4.0, "min_fare": 30, "eta_min": 2, "eta_max": 6},
    "Uber Auto": {"base": 30, "per_km": 8.0, "min_fare": 50, "eta_min": 3, "eta_max": 8},
    "UberGo":    {"base": 50, "per_km": 12.0, "min_fare": 80, "eta_min": 4, "eta_max": 10},
    "Uber Premier": {"base": 80, "per_km": 18.0, "min_fare": 120, "eta_min": 5, "eta_max": 12},
}

RAPIDO_VEHICLES = {
    "Rapido Bike": {"base": 15, "per_km": 3.5, "min_fare": 25, "eta_min": 1, "eta_max": 5},
    "Rapido Auto": {"base": 25, "per_km": 7.0, "min_fare": 40, "eta_min": 3, "eta_max": 7},
    "Rapido Cab":  {"base": 60, "per_km": 14.0, "min_fare": 100, "eta_min": 4, "eta_max": 10},
}


def _get_distance(pickup: str, dropoff: str) -> float:
    """Look up known route or estimate based on string hash."""
    key = (pickup.lower().strip(), dropoff.lower().strip())
    if key in KNOWN_ROUTES:
        return KNOWN_ROUTES[key]
    # Deterministic fallback using string lengths (simulated, not real GPS)
    seed = sum(ord(c) for c in pickup + dropoff)
    random.seed(seed)
    return round(random.uniform(3.0, 40.0), 1)


def _surge_multiplier() -> float:
    """Simulate surge pricing: 80% chance normal, 20% surge."""
    random.seed()  # Reset seed for true randomness on surge
    if random.random() < 0.2:
        return round(random.uniform(1.2, 2.0), 1)
    return 1.0


def _calculate_fare(distance_km: float, config: dict, surge: float) -> int:
    fare = config["base"] + config["per_km"] * distance_km
    fare = max(fare, config["min_fare"])
    return round(fare * surge)


@tool
def estimate_distance(pickup: str, dropoff: str) -> str:
    """
    Estimate the distance in km between two locations.

    Args:
        pickup: Pickup location name
        dropoff: Drop-off location name
    """
    dist = _get_distance(pickup, dropoff)
    return f"Estimated distance from {pickup} to {dropoff}: {dist} km"


@tool
def get_uber_prices(pickup: str, dropoff: str) -> str:
    """
    Get Uber ride price estimates for all vehicle categories between two locations.

    Args:
        pickup: Pickup location name
        dropoff: Drop-off location name
    """
    distance = _get_distance(pickup, dropoff)
    surge = _surge_multiplier()

    lines = [f"**Uber** — {pickup} → {dropoff} ({distance} km)"]
    if surge > 1.0:
        lines.append(f"⚡ Surge active: {surge}x")

    for vehicle, config in UBER_VEHICLES.items():
        fare = _calculate_fare(distance, config, surge)
        eta = random.randint(config["eta_min"], config["eta_max"])
        lines.append(f"  • {vehicle}: ₹{fare}  |  ETA ~{eta} min")

    return "\n".join(lines)


@tool
def get_rapido_prices(pickup: str, dropoff: str) -> str:
    """
    Get Rapido ride price estimates for all vehicle categories between two locations.

    Args:
        pickup: Pickup location name
        dropoff: Drop-off location name
    """
    distance = _get_distance(pickup, dropoff)
    surge = _surge_multiplier()

    lines = [f"**Rapido** — {pickup} → {dropoff} ({distance} km)"]
    if surge > 1.0:
        lines.append(f"⚡ Surge active: {surge}x")

    for vehicle, config in RAPIDO_VEHICLES.items():
        fare = _calculate_fare(distance, config, surge)
        eta = random.randint(config["eta_min"], config["eta_max"])
        lines.append(f"  • {vehicle}: ₹{fare}  |  ETA ~{eta} min")

    return "\n".join(lines)


@tool
def compare_all_rides(pickup: str, dropoff: str) -> str:
    """
    Compare ride prices across Uber and Rapido for all vehicle categories.
    Returns a ranked list from cheapest to most expensive.

    Args:
        pickup: Pickup location name
        dropoff: Drop-off location name
    """
    distance = _get_distance(pickup, dropoff)

    all_rides = []

    # Uber
    uber_surge = _surge_multiplier()
    for vehicle, config in UBER_VEHICLES.items():
        fare = _calculate_fare(distance, config, uber_surge)
        eta = random.randint(config["eta_min"], config["eta_max"])
        surge_note = f" (surge {uber_surge}x)" if uber_surge > 1.0 else ""
        all_rides.append((fare, "Uber", vehicle, eta, surge_note))

    # Rapido
    rapido_surge = _surge_multiplier()
    for vehicle, config in RAPIDO_VEHICLES.items():
        fare = _calculate_fare(distance, config, rapido_surge)
        eta = random.randint(config["eta_min"], config["eta_max"])
        surge_note = f" (surge {rapido_surge}x)" if rapido_surge > 1.0 else ""
        all_rides.append((fare, "Rapido", vehicle, eta, surge_note))

    all_rides.sort(key=lambda x: x[0])

    lines = [
        f"**Price Comparison** — {pickup} → {dropoff} ({distance} km)",
        f"{'Rank':<5} {'Platform':<10} {'Vehicle':<18} {'Fare':>8}  {'ETA':>8}",
        "-" * 55,
    ]
    for i, (fare, platform, vehicle, eta, surge) in enumerate(all_rides, 1):
        medal = "🥇" if i == 1 else ("🥈" if i == 2 else f"#{i}")
        lines.append(f"{medal:<5} {platform:<10} {vehicle:<18} ₹{fare:>6}  ~{eta} min{surge}")

    cheapest = all_rides[0]
    lines.append(f"\n✅ Best deal: {cheapest[1]} {cheapest[2]} at ₹{cheapest[0]}")
    return "\n".join(lines)
