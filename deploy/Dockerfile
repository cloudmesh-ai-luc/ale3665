FROM python:3.12-slim

WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONPATH=/app/src \
    LECTURE_PLANNER=v07 \
    LECTURE_QUALITY=v08 \
    LECTURE_DESIGN=v08

COPY deploy/requirements.runtime.txt /tmp/requirements.runtime.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements.runtime.txt \
    && useradd -m -u 10001 lecture
COPY src/ /app/src/
USER lecture
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "from urllib.request import urlopen; urlopen('http://127.0.0.1:8000/health', timeout=4).close()"
CMD ["uvicorn", "lecture_slide_generator.main:app", "--host", "0.0.0.0", "--port", "8000"]
