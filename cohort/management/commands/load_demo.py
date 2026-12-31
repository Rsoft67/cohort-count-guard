from django.core.management.base import BaseCommand

from cohort.data import rows
from cohort.models import Answer, Patient


class Command(BaseCommand):
    help = "Replaces the content of the demo database by invented patients."

    def handle(self, **options):
        Answer.objects.all().delete()
        Patient.objects.all().delete()
        Patient.objects.bulk_create(Patient(**r) for r in rows())
        self.stdout.write(f"{Patient.objects.count()} invented patients")
