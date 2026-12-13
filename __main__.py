"""Run the bundled helper with python3 -IB /path/to/plugin from the target project."""
import runpy

if __name__ == "__main__":
    runpy.run_module("slate", run_name="__main__")
