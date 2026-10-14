"""Route the individual ``tree_sitter_*`` grammar modules through tree-sitter-language-pack.

Registers thin stand-ins in ``sys.modules`` so the per-language grammar imports
resolve to ``tree_sitter_language_pack.get_binding``. Imported first from
``skylos/__init__`` so the shims are in place before any grammar loads.

A new language needs one entry below; a missing entry fails with ImportError.
"""

from __future__ import annotations

import sys
import types
from importlib.machinery import ModuleSpec

try:
    from tree_sitter_language_pack import get_binding
except ImportError:  # no language-pack: leave the real modules in place
    get_binding = None

# upstream module name -> {factory function name: language-pack binding name}
_SHIMS: dict[str, dict[str, str]] = {
    "tree_sitter_typescript": {"language_typescript": "typescript", "language_tsx": "tsx"},
    "tree_sitter_go": {"language": "go"},
    "tree_sitter_java": {"language": "java"},
    "tree_sitter_php": {"language_php": "php"},
    "tree_sitter_rust": {"language": "rust"},
    "tree_sitter_cpp": {"language": "cpp"},
    "tree_sitter_ruby": {"language": "ruby"},
    "tree_sitter_swift": {"language": "swift"},
    # dart stays unshimmed: it is upstream's optional "skylos[dart]" extra, and
    # language-pack's dart grammar parses differently from tree-sitter-dart-orchard.
}


def _install() -> None:
    if get_binding is None:
        return
    for mod_name, factories in _SHIMS.items():
        if mod_name in sys.modules:
            continue
        module = types.ModuleType(mod_name)
        # a valid __spec__ keeps importlib.util.find_spec() working for callers
        module.__spec__ = ModuleSpec(mod_name, loader=None, origin=__name__)
        for factory_name, binding_name in factories.items():
            setattr(module, factory_name, (lambda b=binding_name: get_binding(b)))
        sys.modules[mod_name] = module


_install()
