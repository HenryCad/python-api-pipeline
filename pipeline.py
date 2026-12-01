import logging, sys, time
from dataclasses import dataclass, field
from pathlib import Path

import panda as pd
import requests

logging.basicConfig(level=logging.Info, format="%(asctime)s [%(levelname)s] %(message)s")
log = logging.getLogger("pipeline")
