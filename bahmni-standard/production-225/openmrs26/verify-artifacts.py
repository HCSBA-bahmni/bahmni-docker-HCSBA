"""Validate the immutable packages and, optionally, the installed Docker image IDs."""

import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import subprocess
import tarfile


def hash_file(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_modules(path, expected):
    with tarfile.open(path) as archive:
        members = {item.name: item for item in archive.getmembers() if item.isfile()}
        check(set(members) == set(expected), "El archivo de módulos no coincide con la lista aprobada.")
        for name, digest in expected.items():
            with archive.extractfile(members[name]) as stream:
                check(hashlib.file_digest(stream, "sha256").hexdigest() == digest, f"SHA-256 incorrecto en {name}")


def verify_images(path, expected, loaded):
    with tarfile.open(path) as archive:
        def read_json(name, digest=None):
            with archive.extractfile(name) as stream:
                raw = stream.read()
            if digest:
                check("sha256:" + hashlib.sha256(raw).hexdigest() == digest, f"Digest OCI incorrecto para {name}")
            return json.loads(raw)

        def blob(digest):
            return read_json("blobs/" + digest.replace(":", "/", 1), digest)

        index = {item["digest"] for item in read_json("index.json")["manifests"]}
        configs = {tag: item["Config"] for item in read_json("manifest.json") for tag in item["RepoTags"]}
        for image in expected:
            tag, index_id, platform, config = (image[key] for key in ("tag", "id", "platformDigest", "configDigest"))
            check(index_id in index, f"Falta el índice OCI de {tag}")
            check(any(entry["digest"] == platform and entry.get("platform") == {"os": "linux", "architecture": "amd64"} for entry in blob(index_id)["manifests"]), f"Plataforma incoherente en {tag}")
            check(blob(platform)["config"]["digest"] == config, f"Config digest incoherente en {tag}")
            check(configs.get(tag) == "blobs/" + config.replace(":", "/", 1), f"Falta el tag {tag}")
            if loaded:
                actual = subprocess.check_output(["docker", "image", "inspect", tag, "--format", "{{.Id}}"], text=True).strip()
                check(actual in (index_id, config), f"Docker cargó una imagen distinta para {tag}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--loaded", action="store_true")
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("artifacts.json").read_text(encoding="utf-8"))
    for name, digest in manifest["archives"].items():
        check(hash_file(args.directory / name) == digest, f"SHA-256 incorrecto en {name}")
    modules = {str(PurePosixPath("modules-26") / item["filename"]): item["sha256"] for item in manifest["modules"].values()}
    verify_images(args.directory / "candidata-openmrs-next.tar", manifest["images"], args.loaded)
    verify_modules(args.directory / "modulos-openmrs26.tar", modules)
    print(f'{manifest["revision"]} · dos imágenes y {len(modules)} módulos verificados')


if __name__ == "__main__":
    main()
