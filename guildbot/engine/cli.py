from __future__ import annotations
import argparse, asyncio, json
from .store import Store
from .simulation import simulate
from .orchestrator import Orchestrator

def main():
    parser = argparse.ArgumentParser(prog="guildbot", description="Local bot orchestration and simulation")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init")
    sub.add_parser("accounts")
    add = sub.add_parser("add-account"); add.add_argument("label"); add.add_argument("--mode", choices=["simulation","real"], default="simulation")
    sim = sub.add_parser("simulate"); sim.add_argument("--players", type=int, default=5); sim.add_argument("--matches", type=int, default=1); sim.add_argument("--seed", type=int)
    sub.add_parser("status")
    args = parser.parse_args()
    store = Store()
    if args.command == "init":
        print(f"Initialized local database: {store.path}")
    elif args.command == "accounts":
        print(json.dumps(store.accounts(), indent=2))
    elif args.command == "add-account":
        print(f"Added local account label #{store.add_account(args.label, args.mode)} (no credentials stored)")
    elif args.command == "simulate":
        result = simulate(args.players, args.matches, args.seed)
        results = asyncio.run(Orchestrator().run_many(args.players))
        result["session_results"] = results
        run_id = store.save_run("simulation", args.players, args.matches, result["total_simulated_points"], result)
        result["run_id"] = run_id
        print(json.dumps(result, indent=2))
    elif args.command == "status":
        print(json.dumps({"accounts": store.accounts(), "recent_runs": store.recent_runs()}, indent=2))
if __name__ == "__main__":
    main()
