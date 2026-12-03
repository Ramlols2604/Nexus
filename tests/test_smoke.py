import nexus
from nexus import config


def test_config_loads():
    assert nexus is not None
    for name in ("EDGAR_USER_AGENT", "NEO4J_URI", "NEO4J_USER", "NEO4J_PASSWORD"):
        assert isinstance(getattr(config, name), str)
