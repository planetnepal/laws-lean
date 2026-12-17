"""Phase 2: Argument mapping and encoding/reading divergence analysis."""

from .divergence import analyze_divergence
from .map import (
    ArgumentEdge,
    ArgumentNode,
    build_argument_map,
    build_finding_argument,
    build_rights_nodes,
    draft_counter_argument,
)

__all__ = [
    "ArgumentEdge",
    "ArgumentNode",
    "analyze_divergence",
    "build_argument_map",
    "build_finding_argument",
    "build_rights_nodes",
    "draft_counter_argument",
]
