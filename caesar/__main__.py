import sys

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--web":
        from .web import main
    else:
        from .cli import main
    raise SystemExit(main())
