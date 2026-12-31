# cohort-count-guard

A researcher asks: "How many patients match my study?" The platform should answer without giving away very small groups.

Django REST Framework, PostgreSQL and Vue.js. All patients are invented.

## The question

Many platforms hide every count under 10. Is that enough? No. "Everybody" minus "the women" gives the number of men, even when that number was hidden.

I compared three rules on 20 invented databases of 3,000 patients. They contain 562 hidden groups of 1 to 9 people. For each one, I tried to find the exact size with two, then three, allowed questions.

| Rule | Found with 2 questions | Found with 3 questions |
|---|---|---|
| Hide counts under 10 | 316 (56 %) | 175 (31 %) |
| Hide, and refuse a question too close to an earlier one | 0 | 175 (31 %) |
| Hide, and round the other counts to the nearest 10 | 0 | 0 |

- Remembering the earlier questions looks clever, but three questions are enough to get around it. It also refused 37 of 815 honest questions (4.5 %).
- Rounding is simpler and held against these two attacks. The price: a count can be off by up to 5 patients. So the API rounds.

## Run it

```
docker compose up --build        # PostgreSQL, then http://localhost:8000
```

or, with SQLite:

```
pip install -r requirements.txt
python manage.py migrate && python manage.py load_demo && python manage.py runserver
python manage.py trial           # the table above
python manage.py test
```

`cohort/guard.py` holds the three rules, `cohort/views.py` the API, `cohort/templates/page.html` the Vue page.

## Limits

- Rounding does not tell the exact size, but two rounded counts still show that a group is small. A real platform would also need a login, a log of the questions and a limit on their number.
- Only two attacks were tried. This is not a proof.
- The patients are drawn at random, field by field. Real data has links between fields, so the shares above would change.
- The page loads Vue from a public address. A closed environment must serve its own copy.

Built with Claude Code as a coding assistant.
