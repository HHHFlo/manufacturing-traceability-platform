FROM python:3.12-slim

WORKDIR /app

COPY cmm_sim/requirements.txt .
RUN pip install -r requirements.txt

COPY . .

HEALTHCHECK --interval=10s --timeout=5s --start-period=5s --retries=3 \
  CMD python cmm_sim/healthcheck.py || exit 1

CMD ["uvicorn", "cmm_sim.app_new:app", "--host", "0.0.0.0", "--port", "8000"]
