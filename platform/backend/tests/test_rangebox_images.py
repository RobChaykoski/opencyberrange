"""RangeBox image availability and error-path tests."""
from types import SimpleNamespace

import docker

from app.services.docker_manager import DockerManager, RangeBoxImageUnavailableError


class _FakeImages:
    def __init__(self, installed):
        self.installed = set(installed)

    def get(self, name):
        if name in self.installed:
            return object()
        raise docker.errors.ImageNotFound("missing")


class _FakeClient:
    def __init__(self, installed):
        self.images = _FakeImages(installed)


def _manager(installed):
    manager = DockerManager.__new__(DockerManager)
    manager.client = _FakeClient(installed)
    return manager


def test_availability_reports_missing_remnux_without_failing_others():
    manager = _manager({
        "opencyberrange/rangebox:full",
        "opencyberrange/ubuntubox:latest",
    })

    assert manager.rangebox_image_availability() == {
        "kali": True,
        "ubuntu": True,
        "remnux": False,
    }


def test_availability_is_false_when_docker_is_unavailable():
    manager = DockerManager.__new__(DockerManager)
    manager.client = None

    assert manager.rangebox_image_availability() == {
        "kali": False,
        "ubuntu": False,
        "remnux": False,
    }


def test_unavailable_image_error_names_the_image_and_shorthand():
    error = RangeBoxImageUnavailableError(
        "opencyberrange/remnuxbox:noble", "remnux"
    )

    assert error.image == "opencyberrange/remnuxbox:noble"
    assert error.shorthand == "remnux"
    assert "not installed" in str(error)


def test_rangebox_proxy_ip_is_not_the_docker_gateway():
    manager = DockerManager.__new__(DockerManager)
    manager.client = SimpleNamespace(
        networks=SimpleNamespace(
            get=lambda name: SimpleNamespace(
                attrs={"IPAM": {"Config": [{"Subnet": "10.200.214.0/29"}]}}
            )
        )
    )

    # Docker reserves .1 as the gateway on the proxy subnet. The desktop must
    # be reachable at a real container address, not the gateway.
    proxy_ip = manager.get_rangebox_ip(214, "beginning-cybersecurity-1-1-rangebox-first-steps")

    assert proxy_ip == "10.200.214.2"
    assert not proxy_ip.endswith(".1")


def test_rangebox_proxy_ip_is_none_without_a_client():
    manager = DockerManager.__new__(DockerManager)
    manager.client = None

    assert (
        manager.get_rangebox_ip(214, "beginning-cybersecurity-1-1-rangebox-first-steps")
        is None
    )
