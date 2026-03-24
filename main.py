import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from demo.demo_scenario import run_executive_demo


if __name__ == "__main__":
    run_executive_demo()
