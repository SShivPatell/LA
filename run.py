#!/usr/bin/env python3
"""
Reception Agent CLI entry point.

Usage examples:
    python run.py --business hvac
    python run.py --business roofing
    python run.py --business hotel
    python run.py --config configs/my_custom_business.json
    python run.py --business hvac --verbose
    python run.py --list
"""
import argparse
import json
import os
import sys


def main():
    parser = argparse.ArgumentParser(
        description="Reception Agent — AI-powered phone reception for small businesses",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python run.py --business hvac
  python run.py --business hotel --verbose
  python run.py --config configs/hvac_sample.json
  ANTHROPIC_API_KEY=sk-... python run.py --business roofing
        """,
    )
    parser.add_argument(
        "--business", "-b",
        choices=["hvac", "roofing", "hotel"],
        default="hvac",
        help="Built-in business type to use (default: hvac)",
    )
    parser.add_argument(
        "--config", "-c",
        metavar="PATH",
        help="Path to a custom business config JSON file (overrides --business)",
    )
    parser.add_argument(
        "--api-key",
        metavar="KEY",
        help="Anthropic API key (overrides ANTHROPIC_API_KEY env var)",
    )
    parser.add_argument(
        "--model",
        default="claude-opus-4-6",
        help="Claude model to use (default: claude-opus-4-6)",
    )
    parser.add_argument(
        "--storage",
        default="data/bookings.json",
        metavar="PATH",
        help="Path for bookings storage file (default: data/bookings.json)",
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show tool calls and results for debugging",
    )
    parser.add_argument(
        "--list", "-l",
        action="store_true",
        dest="list_businesses",
        help="List available built-in business types and exit",
    )
    args = parser.parse_args()

    # ── List business types ──────────────────────────────────────────────
    if args.list_businesses:
        from reception_agent.business_types import BUSINESS_CONFIGS
        print("\nAvailable built-in business types:\n")
        for key, cfg in BUSINESS_CONFIGS.items():
            print(f"  {key:12s} — {cfg['name']}")
            services = cfg.get("services", [])[:3]
            for svc in services:
                print(f"               • {svc['name']}")
            if len(cfg.get("services", [])) > 3:
                remaining = len(cfg["services"]) - 3
                print(f"               … and {remaining} more")
            print()
        return

    # ── Load business config ──────────────────────────────────────────────
    if args.config:
        config_path = args.config
        if not os.path.exists(config_path):
            print(f"Error: Config file not found: {config_path}", file=sys.stderr)
            sys.exit(1)
        with open(config_path) as f:
            try:
                config = json.load(f)
            except json.JSONDecodeError as e:
                print(f"Error: Invalid JSON in config file: {e}", file=sys.stderr)
                sys.exit(1)
        if "business_type" not in config or "name" not in config:
            print(
                "Error: Config file must include 'business_type' and 'name' fields.",
                file=sys.stderr,
            )
            sys.exit(1)
    else:
        from reception_agent.business_types import BUSINESS_CONFIGS
        config = BUSINESS_CONFIGS[args.business]

    # ── Resolve API key ───────────────────────────────────────────────────
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")
    if not api_key:
        print(
            "\nError: Anthropic API key is required.\n"
            "  Set ANTHROPIC_API_KEY environment variable, or use --api-key KEY\n"
            "\n  Get your key at: https://console.anthropic.com/\n",
            file=sys.stderr,
        )
        sys.exit(1)

    # ── Launch agent ──────────────────────────────────────────────────────
    from reception_agent.agent import ReceptionAgent

    agent = ReceptionAgent(
        business_config=config,
        api_key=api_key,
        model=args.model,
        storage_path=args.storage,
        verbose=args.verbose,
    )

    agent.run_cli()


if __name__ == "__main__":
    main()
