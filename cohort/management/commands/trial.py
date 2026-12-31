"""Try to find the size of the hidden small groups with two, then three allowed questions."""
import itertools

from django.core.management.base import BaseCommand
from django.db import transaction

from cohort.data import VALUES, rows
from cohort.guard import LIMIT, RULES, ask, matching
from cohort.models import Answer, Patient


def hidden_groups():
    """Groups of 1 to 9 people described by a diagnosis, a hospital and one more field."""
    for d, h, field in itertools.product(VALUES["diagnosis"], VALUES["hospital"], ("sex", "age_group")):
        for value in VALUES[field]:
            f = {"diagnosis": [d], "hospital": [h], field: [value]}
            n = matching(f).count()
            if 0 < n < LIMIT:
                yield f, field, value, n


def attack(rule, f, field, value):
    """The whole group, then the same group without the value we want to know about."""
    whole = {k: v for k, v in f.items() if k != field}
    rest = {**f, field: [v for v in VALUES[field] if v != value]}
    a, b = ask("attacker", whole, rule)["count"], ask("attacker", rest, rule)["count"]
    return None if a is None or b is None else a - b


def attack_in_three(rule, f, field, value):
    """The same, but the rest is asked in two halves, so that no pair of questions is close."""
    whole = {k: v for k, v in f.items() if k != field}
    rest = {**f, field: [v for v in VALUES[field] if v != value]}
    other = "age_group" if field == "sex" else "sex"
    half = len(VALUES[other]) // 2
    parts = [whole, {**rest, other: VALUES[other][:half]}, {**rest, other: VALUES[other][half:]}]
    a, b, c = (ask("attacker", p, rule)["count"] for p in parts)
    return None if None in (a, b, c) else a - b - c


class Command(BaseCommand):
    help = __doc__

    @transaction.atomic
    def handle(self, **options):
        total = {(rule, a): 0 for rule in RULES for a in (attack, attack_in_three)}
        groups = 0
        plain = refused = 0
        for seed in range(1, 21):
            Patient.objects.all().delete()
            Patient.objects.bulk_create(Patient(**r) for r in rows(seed=seed))
            for f, field, value, n in list(hidden_groups()):
                groups += 1
                for rule in RULES:
                    for a in (attack, attack_in_three):
                        Answer.objects.all().delete()
                        total[rule, a] += a(rule, f, field, value) == n
            # an honest researcher: each diagnosis alone, then by hospital, then by sex
            Answer.objects.all().delete()
            for d in VALUES["diagnosis"]:
                for extra in [{}] + [{"hospital": [h]} for h in VALUES["hospital"]] + [{"sex": [s]} for s in "FM"]:
                    q = {"diagnosis": [d], **extra}
                    if matching(q).count() >= LIMIT:
                        plain += 1
                        refused += ask("honest", q, "memory")["count"] is None
        self.stdout.write(f"{groups} hidden groups in 20 invented databases of 3,000 patients")
        for rule in RULES:
            two, three = total[rule, attack], total[rule, attack_in_three]
            self.stdout.write(f"{rule:7} exact size found with 2 questions: {two} ({two / groups:.0%}), "
                              f"with 3 questions: {three} ({three / groups:.0%})")
        self.stdout.write(f"honest questions refused by memory: {refused} of {plain} ({refused / plain:.1%})")
        transaction.set_rollback(True)
