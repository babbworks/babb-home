"""Git access, safe paths and hashing."""
import hashlib
import os
import subprocess
from pathlib import Path

MAIN = "origin/main"  # fallback for repositories without origin/HEAD metadata


class Refused(Exception):
    """A rule of the record forbids this. The message says which, and why."""


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def inside(root, relative):
    """`relative` under `root`, refusing symbolic links and paths that leave it."""
    root = Path(root).resolve()
    path = root / relative
    if path.resolve() != path or root not in path.parents:
        raise Refused(f"will not use {relative}: it is a symbolic link or leaves {root.name}")
    return path


class Repo:
    def __init__(self, root, main_ref=None, project_id=""):
        self.root = Path(root).resolve()
        self._main_ref = main_ref
        self.project_id = project_id

    def main_ref(self):
        """The registered default branch's remote-tracking ref; never fetches."""
        if self._main_ref:
            return self._main_ref
        done = self.run("symbolic-ref", "--quiet", "--short", "refs/remotes/origin/HEAD")
        if not done.returncode:
            return done.stdout.decode().strip()
        for branch in ("origin/main", "origin/master"):
            if not self.run("rev-parse", "--verify", "--quiet", branch).returncode:
                return branch
        return MAIN

    def run(self, *args, env=None, cwd=None, data=None):
        """Run Git in `cwd` (default: the repository). Output is bytes."""
        return subprocess.run(["git", "-C", str(cwd or self.root), *args], capture_output=True, input=data,
                              env={**os.environ, **env} if env else None)

    def git(self, *args, env=None, cwd=None, data=None):
        done = self.run(*args, env=env, cwd=cwd, data=data)
        if done.returncode:
            raise Refused(f"git {args[0]} failed: {done.stderr.decode(errors='replace').strip()}")
        return done.stdout.decode("utf-8", errors="surrogateescape")

    def commit(self, ref):
        """The full id of the commit `ref` names."""
        done = self.run("rev-parse", "--verify", "--quiet", "--end-of-options", f"{ref}^{{commit}}")
        if done.returncode:
            raise Refused(f"no commit {ref} here")
        return done.stdout.decode().strip()

    def has_main(self):
        return self.run("rev-parse", "--verify", "--quiet", self.main_ref()).returncode == 0

    def on_main(self, sha):
        if not self.has_main():
            raise Refused(f"{self.main_ref()} is not here; fetch it first")
        return self.run("merge-base", "--is-ancestor", sha, self.main_ref()).returncode == 0

    def file_at(self, sha, path):
        """The bytes of `path` in a commit or tree, or None."""
        done = self.run("cat-file", "blob", f"{sha}:{path}")
        return None if done.returncode else done.stdout
