FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN useradd app && chown app /app
USER app
EXPOSE 8000
# Demo server: a real platform needs a production server, HTTPS and a login.
CMD ["sh", "-c", "python manage.py migrate && python manage.py load_demo && python manage.py runserver 0.0.0.0:8000"]
