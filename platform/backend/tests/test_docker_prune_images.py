"""Selective image pruning for the admin Disk Management panel.

The previous implementation called ``docker images prune`` with
``dangling: false``, which removed every unused image: on a host with 224
prebuilt lab images and a rollback tag per release, one click deleted both.
"""

from __future__ import annotations

from types import SimpleNamespace

from app.services.docker_manager import DockerManager


class _FakeImage:
    def __init__(self, image_id, tags, size=100, fail=False, created=""):
        self.id = image_id
        self.tags = tags
        self.attrs = {"Size": size, "Created": created}
        self.fail = fail


class _FakeImages:
    def __init__(self, images):
        self._images = images
        self.removed = []

    def list(self):
        return list(self._images)

    def remove(self, image_id, force=False, noprune=False):
        for image in self._images:
            if image.id == image_id:
                if image.fail:
                    raise RuntimeError("image is in use by a container")
                self.removed.append(image_id)
                self._images.remove(image)
                return
        raise RuntimeError("not found")


class _FakeClient:
    def __init__(self, images):
        self.images = _FakeImages(images)


def _manager(images):
    return SimpleNamespace(client=_FakeClient(images))


def _ids(images):
    return [i.id for i in images]


def test_prune_removes_dangling_and_superseded_digest_tags_only():
    digest = "a" * 12
    images = [
        _FakeImage("keep-latest", ["ocr-lab/web-1-1-target:latest"]),
        _FakeImage("keep-rollback", ["opencyberrange-backend:pre-v5.65.56"]),
        _FakeImage("old-digest", [f"ocr-lab/web-1-1-target:{digest}"]),
        _FakeImage("dangling", []),
        _FakeImage("in-use", []),
    ]
    in_use = images[-1]
    in_use.fail = True

    result = DockerManager.prune_all_images(_manager(images))

    assert result["images_removed"] == 2
    assert set(_ids(images)) == {"keep-latest", "keep-rollback", "in-use"}
    assert result["preserved"] == 2
    assert result["bytes_freed"] == 200


def test_prune_keeps_digest_tags_when_the_repo_has_no_latest():
    digest = "b" * 12
    images = [_FakeImage("only-digest", [f"ocr-lab/orphan-target:{digest}"])]

    result = DockerManager.prune_all_images(_manager(images))

    assert result["images_removed"] == 0
    assert _ids(images) == ["only-digest"]
    assert result["preserved"] == 1


def test_prune_keeps_non_digest_named_tags():
    images = [_FakeImage("named", ["ocr-lab/web-1-1-target:stable"])]

    result = DockerManager.prune_all_images(_manager(images))

    assert result["images_removed"] == 0
    assert _ids(images) == ["named"]
    assert result["preserved"] == 1


def test_prune_keeps_only_the_newest_rollback_tag_per_repository():
    images = [
        _FakeImage("old-backend", ["opencyberrange-backend:pre-v5.65.73"], created="2026-12-21T01:00:00Z"),
        _FakeImage("new-backend", ["opencyberrange-backend:pre-v5.65.74"], created="2026-12-21T02:00:00Z"),
        _FakeImage("old-frontend", ["ocr-frontend:pre-v5.65.73"], created="2026-12-21T01:00:00Z"),
        _FakeImage("new-frontend", ["ocr-frontend:pre-v5.65.74"], created="2026-12-21T02:00:00Z"),
        _FakeImage("latest", ["ocr-lab/web-1-1-target:latest"], created="2026-12-20T00:00:00Z"),
    ]

    result = DockerManager.prune_all_images(_manager(images))

    assert result["images_removed"] == 2
    assert set(_ids(images)) == {"new-backend", "new-frontend", "latest"}
    assert result["preserved"] == 3


def test_prune_reports_missing_client():
    result = DockerManager.prune_all_images(SimpleNamespace(client=None))
    assert result["error"] == "Docker client not available"
