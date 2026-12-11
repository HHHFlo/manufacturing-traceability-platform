FROM python:3.12-slim

WORKDIR /app

COPY bootstrap/requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "-m", "bootstrap.app"]