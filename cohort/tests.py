from django.test import TestCase

from cohort.guard import ask
from cohort.models import Patient


def add(n, **kw):
    base = dict(sex="F", age_group="40-59", hospital="City", diagnosis="gout")
    Patient.objects.bulk_create(Patient(**{**base, **kw}) for _ in range(n))


class GuardTest(TestCase):
    def setUp(self):
        add(31)
        add(4, sex="M")

    def test_small_group_is_hidden(self):
        self.assertIsNone(ask("a", {"sex": ["M"]}, "hide")["count"])

    def test_hiding_alone_leaks_by_subtraction(self):
        self.assertEqual(ask("a", {}, "hide")["count"] - ask("a", {"sex": ["F"]}, "hide")["count"], 4)

    def test_memory_refuses_the_second_question(self):
        self.assertEqual(ask("a", {}, "memory")["count"], 35)
        self.assertEqual(ask("a", {"sex": ["F"]}, "memory")["reason"], "too close to an earlier question")

    def test_the_order_of_the_questions_does_not_matter(self):
        self.assertEqual(ask("a", {"sex": ["F"]}, "memory")["count"], 31)
        self.assertIsNone(ask("a", {}, "memory")["count"])

    def test_same_question_twice_and_other_person(self):
        self.assertEqual(ask("a", {}, "memory")["count"], ask("a", {}, "memory")["count"])
        self.assertEqual(ask("b", {"sex": ["F"]}, "memory")["count"], 31)

    def test_three_questions_beat_memory_but_not_rounding(self):
        add(14, age_group="75+")
        young, old = {"sex": ["F"], "age_group": ["40-59"]}, {"sex": ["F"], "age_group": ["75+"]}
        a, b, c = (ask("a", q, "memory")["count"] for q in ({}, young, old))
        self.assertEqual(a - b - c, 4)
        a, b, c = (ask("a", q, "round")["count"] for q in ({}, young, old))
        self.assertNotEqual(a - b - c, 4)

    def test_groups_that_share_nobody_are_allowed(self):
        add(12, diagnosis="asthma")
        self.assertEqual(ask("a", {"diagnosis": ["gout"]}, "memory")["count"], 35)
        self.assertEqual(ask("a", {"diagnosis": ["asthma"]}, "memory")["count"], 12)


class ApiTest(TestCase):
    def post(self, data):
        return self.client.post("/api/count/", data, content_type="application/json")

    def test_page_and_count(self):
        add(20)
        self.assertContains(self.client.get("/"), "How many patients?")
        self.assertEqual(self.post({"sex": ["F"]}).json()["count"], 20)

    def test_the_api_rounds_and_hides(self):
        add(20)
        add(3, sex="M")
        self.assertEqual(self.post({}).json()["count"], 20)
        self.assertIsNone(self.post({"sex": ["M"]}).json()["count"])

    def test_unknown_value_is_an_error(self):
        self.assertEqual(self.post({"sex": ["?"]}).status_code, 400)
