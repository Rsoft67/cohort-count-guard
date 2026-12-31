"""How many patients match, without giving away small groups.

Hiding every count under 10 is not enough: "all" minus "women" gives the men,
even when the count of men was hidden. Three rules can be compared:
  hide   : counts under the limit are hidden
  round  : the same, and the other counts are rounded to the nearest 10
  memory : the same as hide, and a question is also refused when it differs from an earlier
           answered question of the same person by a small group
The trial command shows that "memory" falls to three questions, so "round" is the default.
"""
from cohort.models import Answer, Patient

LIMIT = 10
FIELDS = ("sex", "age_group", "hospital", "diagnosis")
RULES = ("hide", "round", "memory")


def clean(filters):
    """Keep known fields with a list of values. No filter means everybody."""
    return {f: sorted(set(filters[f])) for f in FIELDS if filters.get(f)}


def matching(filters):
    return Patient.objects.filter(**{f + "__in": v for f, v in filters.items()})


def both(a, b):
    """The filters of the people who are in the two groups."""
    out = {}
    for f in FIELDS:
        if f in a and f in b:
            out[f] = sorted(set(a[f]) & set(b[f]))
        elif f in a or f in b:
            out[f] = a.get(f) or b.get(f)
    return out


def small_difference(filters, count, earlier):
    """True if an earlier group and this one overlap and differ by 1 to LIMIT-1 people on a side."""
    shared = matching(both(filters, earlier)).count()
    if shared == 0:
        return False
    return any(0 < n - shared < LIMIT for n in (count, matching(earlier).count()))


def ask(asker, filters, rule="round"):
    if rule not in RULES:
        raise ValueError(f"unknown rule: {rule}")
    filters = clean(filters)
    n = matching(filters).count()
    if n < LIMIT:
        return {"count": None, "reason": f"fewer than {LIMIT} patients"}
    if rule == "round":
        return {"count": (n + 5) // 10 * 10, "reason": "rounded to the nearest 10"}
    if rule == "memory":
        for old in Answer.objects.filter(asker=asker).values_list("filters", flat=True):
            if old != filters and small_difference(filters, n, old):
                return {"count": None, "reason": "too close to an earlier question"}
        if not Answer.objects.filter(asker=asker, filters=filters).exists():
            Answer.objects.create(asker=asker, filters=filters)
    return {"count": n, "reason": ""}
