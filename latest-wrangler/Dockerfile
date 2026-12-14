FROM python:3-slim@sha256:b70a7fb3e60ceaf202ec9643be7d05cfddd334840ec58c54cda64242d743e41d AS builder
ADD . /app
WORKDIR /app

# We are installing a dependency here directly into our app source dir
RUN pip install --target=/app -r /app/requirements.txt

ENV PYTHONPATH /app
CMD ["python", "/app/main.py"]
