import asyncio
import argparse
from core.engine import MJEngine
from core.config import DATA_DIR

def main():
    parser = argparse.ArgumentParser(description="MJ Personal Assistant")
    parser.add_argument("--server", action="store_true", help="Start the Web API server")
    args = parser.parse_args()
    
    print(f"Starting MJ Initialization... (Data Dir: {DATA_DIR})")
    
    if args.server:
        from server.app import run_server
        run_server()
    else:
        engine = MJEngine()
        try:
            asyncio.run(engine.run_cli_loop())
        except KeyboardInterrupt:
            print("\nShutting down MJ.")

if __name__ == "__main__":
    main()
