import json
import logging
from pathlib import Path
from typing import Optional

from gefyra.exceptions import MinikubeError

logger = logging.getLogger("gefyra")

MINIKUBE_CONFIG = "~/.minikube/profiles/{profile}/config.json"


def _read_minikube_config(profile: Optional[str] = "minikube") -> dict:
    config_file = Path(MINIKUBE_CONFIG.format(profile=profile)).expanduser()
    with open(config_file, "r") as f:
        data = json.load(f)
    return data


def _get_a_worker_ip(config: dict):
    nodes = config["Nodes"]
    for node in nodes:
        if not node["Worker"]:
            return node["IP"]
    raise RuntimeError("This Minikube cluster does not have a worker node.")


def detect_minikube_config(profile: Optional[str] = 'minikube') -> dict:
    """
    Read the config for a local Minikube cluster from its configuration
    file and set Gefyra accordingly.
    :return: a preped ClientConfiguration object
    """
    config = _read_minikube_config(profile)
    worker_ip = _get_a_worker_ip(config)
    return {
        "worker_ip": worker_ip,
        "profile": profile
    }
