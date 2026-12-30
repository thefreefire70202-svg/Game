"""Deterministic local simulation. Results are fictional test data."""
from __future__ import annotations
import random
from dataclasses import asdict, dataclass

@dataclass
class Player:
    player_id: str
    wins: int = 0
    matches: int = 0
    simulated_points: int = 0

def simulate(players: int = 5, matches: int = 1, seed: int | None = None) -> dict:
    if not 1 <= players <= 1000:
        raise ValueError("players must be between 1 and 1000")
    if not 1 <= matches <= 1000:
        raise ValueError("matches must be between 1 and 1000")
    rng = random.Random(seed)
    roster = [Player(f"sim-{i+1:04d}") for i in range(players)]
    match_rows = []
    for match_no in range(1, matches + 1):
        rng.shuffle(roster)
        winner = rng.choice(roster)
        for p in roster:
            p.matches += 1
            if p is winner:
                p.wins += 1
                p.simulated_points += rng.randint(8, 15)
            else:
                p.simulated_points += rng.randint(1, 5)
        match_rows.append({"match": match_no, "winner": winner.player_id,
                           "simulated_points_awarded": winner.simulated_points})
    return {"mode": "simulation", "players": players, "matches": matches,
            "total_simulated_points": sum(p.simulated_points for p in roster),
            "roster": [asdict(p) for p in roster], "match_log": match_rows,
            "notice": "Fictional local simulation; not a Free Fire match or real Guild Glory."}
