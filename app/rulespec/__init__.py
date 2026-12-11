"""rulespec: the `.rule` representation (schema, parser, validator, encodings).

See SCHEMA.md in this directory for the file format.
"""

from .encoding import Divergence, compare_encodings, to_dyadic
from .evaluate import Conflict, Evaluation, UnsupportedRule, evaluate
from .model import SCHEMA_VERSION, Atom, Compound, Const, Norm, Rule, RuleFile, Var
from .parser import RuleSpecError, dump, parse_file, parse_text
from .validate import Issue, has_errors, load_corpus, load_file, validate_corpus, validate_file

__all__ = [
    "SCHEMA_VERSION",
    "Atom",
    "Compound",
    "Conflict",
    "Const",
    "Divergence",
    "Evaluation",
    "Issue",
    "Norm",
    "Rule",
    "RuleFile",
    "RuleSpecError",
    "UnsupportedRule",
    "Var",
    "compare_encodings",
    "dump",
    "evaluate",
    "has_errors",
    "load_corpus",
    "load_file",
    "parse_file",
    "parse_text",
    "to_dyadic",
    "validate_corpus",
    "validate_file",
]
