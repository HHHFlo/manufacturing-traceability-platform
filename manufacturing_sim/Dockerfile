FROM python:3.12-slim

WORKDIR /app

COPY manufacturing_sim/requirements.txt .
RUN pip install -r requirements.txt

COPY . .

CMD ["python", "-m", "manufacturing_sim.app"]