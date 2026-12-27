"""Make the vendored BLE backend importable without Home Assistant."""

import sys
from pathlib import Path

sys.path.insert(
    0, str(Path(__file__).parents[1] / "custom_components" / "ooni_connect")
)
