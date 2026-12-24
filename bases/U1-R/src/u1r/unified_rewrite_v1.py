"""Versioned U1-R unified-basis candidate UR-1 (not current u1r.step).

Minimal material-rule rewrite hypothesis (H-U initial executable construction):
  * State is a finite multiset of tokens.  There is one token value space:
    symbolic atoms and rule tokens (priority, lhs multiset, rhs multiset).
  * Rule tokens are ordinary state tokens and persist unless their own lhs
    consumes them.  Material, condition, contribution, product and history are
    not separate host stores: they are tokens/patterns in the same state.
  * One fixed rewrite law: scan every token for rules, deterministically test
    rules in (priority, canonical-encoding) order, apply the first rule whose
    lhs multiset is contained in the state, consume lhs tokens and add rhs
    tokens.  There are no role-specific handlers for material/condition/history.
  * No separate history field: unconsumed tokens persist; consumed tokens are
    gone.  History distinction exists exactly as surviving token differences.
  * Full step resource accounting includes discovery scan, failed and
    successful match checks, deterministic resolution, actual rewrite and state
    maintenance; NO_MATCH still charges discovery/match/resolve/maintenance.
  * Bounded token capacity and cumulative credit envelope.

This is an executable candidate hypothesis/prototype, not a claim that old U1-R
functionality or natural formation/recursion is preserved or derived.
Execution requires independent D pre-admission and explicit user authorization.
"""
from dataclasses import dataclass
from collections import Counter
import hashlib
import json

CANDIDATE_ID = "U1-R-UR-1"
LAW_NAME = "unified-multiset-rewrite-v1"
CANDIDATE_CHECKPOINT_SCHEMA = "U1-R-G1-UR1/v1"
MAX_TOKENS = 64
GRANT = 4096
RULE_TAG = "rule"


def _token_key(token):
    return json.dumps(_token_to_json(token), separators=(",", ":"), sort_keys=True)


def _token_to_json(tok):
    if type(tok) is str:
        if not tok:
            raise ValueError("empty atom token")
        return tok
    if (type(tok) is tuple and len(tok) == 4 and tok[0] == RULE_TAG and
            type(tok[1]) is int and type(tok[2]) is tuple and type(tok[3]) is tuple):
        def pairs(items):
            out = []
            for item in items:
                if type(item) is not tuple or len(item) != 2:
                    raise ValueError("bad rule multiset item")
                t, c = item
                if type(c) is not int or c <= 0:
                    raise ValueError("bad rule count")
                out.append([_token_to_json(t), c])
            return out
        return [RULE_TAG, tok[1], pairs(tok[2]), pairs(tok[3])]
    raise ValueError("invalid token")


def _freeze_token(obj):
    if type(obj) is str:
        if not obj:
            raise ValueError("empty atom")
        return obj
    if (type(obj) is list and len(obj) == 4 and obj[0] == RULE_TAG and
            type(obj[1]) is int):
        def pairs(items):
            if type(items) is not list:
                raise ValueError("bad rule multiset")
            out = []
            for item in items:
                if type(item) is not list or len(item) != 2:
                    raise ValueError("bad rule item")
                t = _freeze_token(item[0])
                c = item[1]
                if type(c) is not int or c <= 0:
                    raise ValueError("bad rule count")
                out.append((t, c))
            return tuple(sorted(out, key=lambda p: _token_key(p[0])))
        return (RULE_TAG, obj[1], pairs(obj[2]), pairs(obj[3]))
    raise ValueError("invalid token json")


def mk_rule(priority, lhs, rhs):
    if type(priority) is not int or priority < 0:
        raise ValueError("priority must be nonnegative int")
    def norm(items):
        out = []
        for tok, cnt in items:
            _token_to_json(tok)
            if type(cnt) is not int or cnt <= 0:
                raise ValueError("bad count")
            out.append((tok, cnt))
        return tuple(sorted(out, key=lambda p: _token_key(p[0])))
    l = norm(lhs)
    r = norm(rhs)
    if not l:
        raise ValueError("empty lhs rule not allowed")
    return (RULE_TAG, priority, l, r)


def _is_rule(tok):
    return type(tok) is tuple and len(tok) == 4 and tok[0] == RULE_TAG


def _canon_tokens(tokens):
    if type(tokens) not in (tuple, list):
        raise ValueError("token multiset must be tuple/list")
    vals = []
    for tok in tokens:
        _token_to_json(tok)
        vals.append(tok)
    return tuple(sorted(vals, key=_token_key))


def _canon(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode()


@dataclass(frozen=True)
class UR1World:
    tokens: tuple
    tick: int = 0
    credit: int = GRANT

    def __post_init__(self):
        if type(self.tokens) is not tuple:
            raise ValueError("tokens must be tuple")
        if self.tokens != _canon_tokens(self.tokens):
            raise ValueError("tokens must be canonical sorted multiset")
        if len(self.tokens) > MAX_TOKENS:
            raise ValueError("token capacity exceeded")
        if type(self.tick) is not int or self.tick < 0:
            raise ValueError("bad tick")
        if type(self.credit) is not int or not 0 <= self.credit <= GRANT:
            raise ValueError("bad credit")

    def image(self):
        return {"schema": CANDIDATE_CHECKPOINT_SCHEMA,
                "candidate_id": CANDIDATE_ID,
                "tokens": [_token_to_json(t) for t in self.tokens],
                "tick": self.tick,
                "credit": self.credit}

    def digest(self):
        return hashlib.sha256(_canon(self.image())).hexdigest()

    def checkpoint(self):
        return checkpoint_ur1(self)


@dataclass(frozen=True)
class UR1Event:
    before: str
    after: str
    tick: int
    status: str
    selected_rule: object
    rule_candidates: int
    tested_rules: int
    match_checks: int
    consumed: tuple
    produced: tuple
    cost_discovery: int
    cost_match: int
    cost_resolve: int
    cost_rewrite: int
    cost_maintain: int
    cost_total: int
    credit_after: int


def law_spec():
    return {
        "candidate_id": CANDIDATE_ID,
        "law_name": LAW_NAME,
        "entry": "u1r.unified_rewrite_v1.step_ur1",
        "checkpoint_schema": CANDIDATE_CHECKPOINT_SCHEMA,
        "token_space": "one token value space: string atoms + (rule, priority, lhs_multiset, rhs_multiset) rule tokens",
        "fixed_law": ("scan all state tokens for rule tokens; test distinct rules in "
                      "(priority, canonical-encoding) order; first rule whose lhs multiset "
                      "is contained in state fires; consume lhs and add rhs; one rewrite/step"),
        "role_unification": ("material/condition/contribution/product/history are not separate "
                             "host stores; all are tokens/patterns in the same multiset"),
        "history": "no separate history field; unconsumed tokens persist, consumed tokens removed",
        "resource": ("full charged split: discovery=len(tokens_before), match=lhs entry checks "
                     "including failed rules, resolve=tested rule count, rewrite=consumed+produced "
                     "counts if fired, maintain=len(tokens_after); NO_MATCH is charged"),
        "bounds": {"max_tokens": MAX_TOKENS, "grant_per_world_cumulative": GRANT},
        "old_u1r_changed": False,
        "natural_run_authorized": False,
    }


def checkpoint_ur1(w):
    if type(w) is not UR1World:
        raise ValueError("complete UR1World required")
    payload = _canon(w.image())
    return (b'{"image":' + payload + b',"sha256":"' +
            hashlib.sha256(payload).hexdigest().encode() + b'"}')


def restore_ur1(data):
    try:
        if type(data) not in (bytes, str, bytearray):
            raise ValueError("checkpoint type")
        doc = json.loads(data)
        if type(doc) is not dict or set(doc) != {"image", "sha256"}:
            raise ValueError("checkpoint envelope")
        image = doc["image"]
        if type(image) is not dict or set(image) != {
                "schema", "candidate_id", "tokens", "tick", "credit"}:
            raise ValueError("checkpoint image")
        if (image["schema"] != CANDIDATE_CHECKPOINT_SCHEMA or
                image["candidate_id"] != CANDIDATE_ID):
            raise ValueError("checkpoint identity")
        if doc["sha256"] != hashlib.sha256(_canon(image)).hexdigest():
            raise ValueError("checkpoint hash")
        if type(image["tokens"]) is not list:
            raise ValueError("checkpoint tokens")
        toks = _canon_tokens([_freeze_token(x) for x in image["tokens"]])
        return UR1World(toks, image["tick"], image["credit"])
    except (TypeError, KeyError, ValueError, json.JSONDecodeError) as exc:
        raise ValueError("invalid UR1 checkpoint") from exc


def _rules_in_state(tokens):
    rules = []
    for tok in tokens:
        if _is_rule(tok):
            rules.append(tok)
    return sorted(set(rules), key=lambda r: (r[1], _token_key(r)))


def _match(rule, counts, events):
    """Return (ok, checks); counts is Counter of state tokens."""
    checks = 0
    for tok, need in rule[2]:
        checks += 1
        events.append(("check", tok, need))
        if counts.get(tok, 0) < need:
            return False, checks
    return True, checks


def step_ur1(w):
    """One deterministic unified rewrite step with full resource accounting."""
    if type(w) is not UR1World:
        raise ValueError("complete UR1World required")
    before = w.digest()
    tokens = w.tokens
    counts = Counter(tokens)
    rules = _rules_in_state(tokens)
    inspected = []
    selected = None
    match_checks = 0
    tested = 0
    discovery = len(tokens)
    for rule in rules:
        tested += 1
        ok, checks = _match(rule, counts, inspected)
        match_checks += checks
        if ok:
            selected = rule
            break
    resolve = tested
    if selected is None:
        consumed = ()
        produced = ()
        cost_rewrite = 0
        new_tokens = tokens
        status = "NO_MATCH"
    else:
        consumed = tuple((tok, cnt) for tok, cnt in selected[2])
        produced = tuple((tok, cnt) for tok, cnt in selected[3])
        new_counts = counts.copy()
        for tok, cnt in consumed:
            new_counts[tok] -= cnt
            if new_counts[tok] == 0:
                del new_counts[tok]
        for tok, cnt in produced:
            new_counts[tok] += cnt
        new_tokens = _canon_tokens([tok for tok, c in new_counts.items() for _ in range(c)])
        if len(new_tokens) > MAX_TOKENS:
            raise ValueError("token capacity exceeded")
        cost_rewrite = sum(c for _, c in consumed) + sum(c for _, c in produced)
        status = "REWRITE"
    maintain = len(new_tokens)
    cost_total = discovery + match_checks + resolve + cost_rewrite + maintain
    if cost_total > w.credit:
        # deterministic bounded rejection: state unchanged, no rewrite consumed
        status = "CREDIT_REJECT"
        new_tokens = tokens
        consumed = ()
        produced = ()
        cost_rewrite = 0
        maintain = len(new_tokens)
        cost_total = discovery + match_checks + resolve + cost_rewrite + maintain
    credit_after = w.credit - cost_total
    after = UR1World(new_tokens, w.tick + 1, credit_after)
    event = UR1Event(before, after.digest(), w.tick, status,
                     selected if status != "CREDIT_REJECT" else None,
                     len(rules), tested, match_checks, consumed, produced,
                     discovery, match_checks, resolve, cost_rewrite, maintain,
                     cost_total, credit_after)
    return after, event


def advance_ur1(w):
    return step_ur1(w)[0]
