"""Gate: subscribing to (or unsubscribing from) an agent pack never deletes the
subscriber's OWN agents.

A former "legacy orphan" rule treated every agent without the subscribe markers whose
tag matched a pack profile as a leftover of an old subscribe and removed it — on
subscribe (a pre-clean before the new profiles were added) and on unsubscribe/unpublish
(`_cleanup_subscriber_profiles`). That deleted agents the user had built themselves.

  S1  unsubscribe cleanup removes ONLY profiles stamped is_subscribed AND
      source_pack_installation_id == the pack's installation
  S2  an unmarked agent sharing a pack tag is kept (the user's own)
  S3  a subscribed agent of ANOTHER pack is kept
  S4  the subscribe route refuses a tag clash with 409 tag_conflict, naming the tags,
      BEFORE the grant is written
  S5  the subscribe route's clash check ignores this pack's own subscribed agents
      (so a repeat subscribe still answers "Already subscribed")
  S6  the subscribe route removes no profile before adding the new ones

Run: python3 test/test_pack_subscribe_keeps_own_agents.py
"""
from __future__ import annotations
import ast, inspect, os, sys, types

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))

PASS = FAIL = 0
def check(name, cond, detail=None):
    global PASS, FAIL
    if cond:
        PASS += 1
    else:
        FAIL += 1
        print(f"  FAIL {name}" + (f": {detail!r}" if detail is not None else ""))

from trusted_data_agent.api import agent_pack_routes as R  # noqa: E402
from trusted_data_agent.core import config_manager as CM  # noqa: E402


class _FakeConfig:
    def __init__(self, profiles):
        self._profiles = profiles
    def get_profiles(self, user_uuid):
        return list(self._profiles)


INSTALL = 42
profiles = [
    {"id": "own-fit", "tag": "FIT"},                                                    # the user's own agent, same tag
    {"id": "sub-fit", "tag": "FIT", "is_subscribed": True, "source_pack_installation_id": INSTALL},
    {"id": "sub-desk", "tag": "DESK", "is_subscribed": True, "source_pack_installation_id": INSTALL},
    {"id": "other-pack", "tag": "DESK", "is_subscribed": True, "source_pack_installation_id": 7},
    {"id": "unrelated", "tag": "UDERIA"},
]
resources = [
    {"resource_type": "profile", "resource_tag": "FIT"},
    {"resource_type": "profile", "resource_tag": "DESK"},
]

_orig = CM.get_config_manager
CM.get_config_manager = lambda: _FakeConfig(profiles)
try:
    out = R._cleanup_subscriber_profiles("u1", INSTALL, resources, save=False)
finally:
    CM.get_config_manager = _orig

removed = out["removed_ids"]
remaining = {p["id"] for p in out["remaining"]}
check("S1 removes this pack's subscribed profiles", removed == {"sub-fit", "sub-desk"}, removed)
check("S2 keeps the user's own same-tag agent", "own-fit" in remaining, remaining)
check("S3 keeps another pack's subscribed agent", "other-pack" in remaining, remaining)
check("S2 keeps unrelated agents", "unrelated" in remaining, remaining)

# ── The subscribe route (source-level: it needs a running app to call) ─────────
src = inspect.getsource(R)
tree = ast.parse(src)
route = next((n for n in ast.walk(tree)
              if isinstance(n, ast.AsyncFunctionDef) and n.name == "subscribe_marketplace_agent_pack"), None)
check("route exists", route is not None)
body = ast.get_source_segment(src, route) if route else ""

guard_at = body.find('"status": "tag_conflict"')
grant_at = body.find("MarketplaceSharingGrant(")
add_at = body.find("add_profile_locked(")
check("S4 the route answers tag_conflict", guard_at != -1)
check("S4 with 409", "}), 409" in body[guard_at:guard_at + 600])
check("S4 naming the tags", '"conflicting_tags"' in body[guard_at - 200:guard_at + 200])
check("S4 before the grant is written", guard_at != -1 and grant_at != -1 and guard_at < grant_at,
      (guard_at, grant_at))
check("S5 ignores this pack's own subscribed agents",
      'source_pack_installation_id") == source_installation_id' in body[:grant_at])
check("S6 removes no profile before adding the new ones",
      "remove_profile(" not in body[:add_at], body[:add_at].count("remove_profile("))

print(f"\ntest_pack_subscribe_keeps_own_agents: {PASS} passed, {FAIL} failed")
sys.exit(1 if FAIL else 0)
