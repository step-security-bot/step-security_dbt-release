FROM python:3-slim AS builder
ADD . /app
WORKDIR /app

# We are installing dependencies here directly into our app source dir
RUN pip install --target=/app -r /app/requirements.txt

ENV PYTHONPATH /app
CMD ["python", "/app/get_next_release_version.py"]
