"""Main entry point for the fleet optimization program."""

import argparse
import sys
from pathlib import Path

from .tasks import (
    run_task_11,
    run_task_12,
    run_task_13,
    run_task_14,
    run_heterogeneous_fleet
)
from .data.fleet_loader import (
    save_fleet_to_csv,
    make_homogeneous_fleet,
    make_heterogeneous_fleet
)


def main():
    """Main function to run fleet optimization tasks."""
    parser = argparse.ArgumentParser(
        description="NexDash Fleet Charging Optimization"
    )
    parser.add_argument(
        "--task",
        type=str,
        choices=["1.1", "1.2", "1.3", "1.4", "hetero"],
        default="1.2",
        help="Task to run (default: 1.2)"
    )
    parser.add_argument(
        "--fleet-csv",
        type=str,
        default=None,
        help="Path to fleet CSV file"
    )
    parser.add_argument(
        "--n-trucks",
        type=int,
        default=10,
        help="Number of trucks for homogeneous fleet (default: 10)"
    )
    parser.add_argument(
        "--generate-sample-csv",
        type=str,
        default=None,
        help="Generate a sample fleet CSV file at the specified path"
    )
    
    args = parser.parse_args()
    
    # Generate sample CSV if requested
    if args.generate_sample_csv:
        arrival_pattern = [0, 2, 5, 1, 3, 4, 6, 0, 3, 2]
        fleet = make_heterogeneous_fleet(
            args.n_trucks,
            arrival_slots=arrival_pattern[:args.n_trucks]
        )
        save_fleet_to_csv(fleet, args.generate_sample_csv)
        print(f"Sample fleet CSV saved to: {args.generate_sample_csv}")
        return
    
    # Run the specified task
    if args.task == "1.1":
        run_task_11(fleet_csv=args.fleet_csv)
    elif args.task == "1.2":
        run_task_12(n_fleet=args.n_trucks, fleet_csv=args.fleet_csv)
    elif args.task == "1.3":
        run_task_13(n_fleet=args.n_trucks, fleet_csv=args.fleet_csv)
    elif args.task == "1.4":
        run_task_14(fleet_csv=args.fleet_csv)
    elif args.task == "hetero":
        run_heterogeneous_fleet(n_fleet=args.n_trucks, fleet_csv=args.fleet_csv)
    else:
        print(f"Unknown task: {args.task}")
        sys.exit(1)


if __name__ == "__main__":
    main()
