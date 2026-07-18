FROM python:3.12-slim

WORKDIR /app
COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests
COPY examples ./examples
RUN pip install --no-cache-dir -e .

EXPOSE 8000
CMD ["python", "-m", "guarded_harness.web", "--host", "0.0.0.0", "--port", "8000"]
