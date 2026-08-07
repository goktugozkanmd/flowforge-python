FROM public.ecr.aws/x8v8d7g8/mars-base:latest

WORKDIR /app

COPY pyproject.toml README.md ./
COPY src ./src
COPY tests ./tests

RUN python -m pip install --no-cache-dir -e ".[test]"

CMD ["python", "-m", "pytest", "-q"]
