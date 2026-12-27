import argparse
import sys

from .run import run

def main() -> None:
    parser = argparse.ArgumentParser(
            prog="publizist",
            description="An experimental static site generator (SSG)"
            )
    parser.add_argument("source_dir")
    parser.add_argument("-o", "--out-dir", default="site")

    args = parser.parse_args()

    try:
        run(args.source_dir, args.out_dir)
    except Exception as ex:
        print("publizist: error:", ex, file=sys.stderr)
        exit(1)

main()
