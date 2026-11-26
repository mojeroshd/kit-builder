#!/usr/bin/env python3
"""FROZEN FORMAT — quota guard + reservation store
(v2.11, Singleton 42).

Two scarce pools feed a render: GitHub Actions minutes
(2,000/month on this account — and there is no credit card,
so an overage is not a bill, it is a wall) and Boxes.dev
box-minutes (3 Pro accounts x 300 box-hours). Before this
module, dispatch decisions were made from memory: the E10
round burned 1,801 of 2,000 Actions minutes before anyone
counted. The guard makes the decision from the store:

  * `decide_route(estimate)` returns the pool a job may run
    on. Boxes are the DEFAULT route. Actions is spent only
    as an explicit exception (allow_actions=True) — the
    caller must ask for it by name.
  * An estimate larger than a pool's remaining capacity is
    refused for that pool; larger than every allowed pool
    is refused outright (None).
  * `reserve()` takes the estimate OUT of the pool
    atomically before dispatch, so two concurrent
    dispatches cannot both proceed past the guard on the
    same minutes: the read-modify-write runs under an
    flock on the store's lock file, and the state is
    re-read inside the lock. `release()` returns a
    reservation that did not run; `commit()` converts a
    reservation into used minutes once the run's real cost
    is known.

State: one JSON file, {"pools": {name: {"capacity",
"used", "reserved"}}}, all values in MINUTES. Written in
binary mode from the canonical encoding (K2a: the bytes on
disk are the bytes hashed, on any OS).
"""
import fcntl
import json
import os
from pathlib import Path

# Minutes. Boxes: 3 accounts x 300 box-hours x 60.
DEFAULT_POOLS = {
    "actions": {"capacity": 2000, "used": 0, "reserved": 0},
    "boxes": {"capacity": 54000, "used": 0, "reserved": 0},
}


def _encode(state) -> bytes:
    return (json.dumps(state, sort_keys=True, indent=1)
            + "\n").encode("utf-8")


class QuotaStore:
    def __init__(self, path, initial=None):
        self.path = Path(path)
        self.lock_path = self.path.with_suffix(
            self.path.suffix + ".lock")
        if not self.path.exists():
            pools = {}
            for name, spec in (initial or DEFAULT_POOLS).items():
                pools[name] = {
                    "capacity": int(spec["capacity"]),
                    "used": int(spec.get("used", 0)),
                    "reserved": int(spec.get("reserved", 0))}
            self._save({"pools": pools})

    # -- persistence (always under the caller's lock) --------
    def _load(self):
        return json.loads(self.path.read_bytes().decode("utf-8"))

    def _save(self, state):
        tmp = self.path.with_suffix(self.path.suffix + ".tmp")
        tmp.write_bytes(_encode(state))
        os.replace(tmp, self.path)

    def _locked(self, fn):
        self.lock_path.parent.mkdir(parents=True, exist_ok=True)
        with open(self.lock_path, "a+b") as lock_fh:
            fcntl.flock(lock_fh, fcntl.LOCK_EX)
            try:
                state = self._load()
                out = fn(state)
                self._save(state)
                return out
            finally:
                fcntl.flock(lock_fh, fcntl.LOCK_UN)

    # -- reads ------------------------------------------------
    def remaining(self, pool) -> int:
        state = self._load()
        p = state["pools"][pool]
        return p["capacity"] - p["used"] - p["reserved"]

    # -- decisions --------------------------------------------
    def decide_route(self, estimate, allow_actions=False):
        """The pool a job of `estimate` minutes may run on,
        or None when no allowed pool can carry it. Boxes are
        the default; Actions only as the explicit exception
        (allow_actions=True asks for Actions by name)."""
        if allow_actions and self.remaining("actions") >= estimate:
            return "actions"
        if self.remaining("boxes") >= estimate:
            return "boxes"
        return None

    # -- reservations ------------------------------------------
    def reserve(self, pool, amount) -> bool:
        """Atomically reserve `amount` minutes. False when
        the pool cannot carry it — the caller must not
        dispatch."""
        def _take(state):
            p = state["pools"][pool]
            if p["used"] + p["reserved"] + amount > p["capacity"]:
                return False
            p["reserved"] += int(amount)
            return True
        return self._locked(_take)

    def release(self, pool, amount):
        def _give_back(state):
            p = state["pools"][pool]
            p["reserved"] = max(0, p["reserved"] - int(amount))
        self._locked(_give_back)

    def commit(self, pool, reserved_amount, actual_amount):
        """A finished run: drop its reservation and charge
        the minutes it actually used."""
        def _settle(state):
            p = state["pools"][pool]
            p["reserved"] = max(
                0, p["reserved"] - int(reserved_amount))
            p["used"] += int(actual_amount)
        self._locked(_settle)
