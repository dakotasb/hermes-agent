"""MemPalace memory provider (Kiri OS) — thin bridge to MemPalace's own plugin.

MemPalace ships its Hermes ``MemoryProvider`` in-package
(``mempalace.integrations.hermes``). Kiri installs MemPalace in its own venv
(``$MEMPALACE_HOME/.venv``, default ``/opt/mempalace``) so it can't perturb the
sealed Hermes venv. This bridge APPENDS that venv's site-packages to
``sys.path`` (Hermes' own packages keep precedence on any shared dependency;
both venvs come from the same CPython build) and re-exports the upstream
provider. Selected with ``memory.provider: mempalace``.

If MemPalace isn't installed, the import below raises and the loader reports the
provider unavailable instead of breaking the agent.

Kiri delta: additive directory, upstream ships no ``plugins/memory/mempalace``.
"""

from __future__ import annotations

import glob
import os
import sys


def _add_mempalace_site_packages() -> None:
    home = os.environ.get("MEMPALACE_HOME") or "/opt/mempalace"
    for site in sorted(glob.glob(os.path.join(home, ".venv", "lib", "python3*", "site-packages"))):
        if site not in sys.path:
            sys.path.append(site)


_add_mempalace_site_packages()

from mempalace.integrations.hermes import MempalaceProvider  # noqa: E402  (MemoryProvider subclass)


def register(ctx) -> None:
    ctx.register_memory_provider(MempalaceProvider())
