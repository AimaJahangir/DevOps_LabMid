FROM python:3.12-slim
WORKDIR /app
COPY app/ app/
COPY public/ public/
COPY tests/ tests/
COPY scripts/ scripts/
ENV DATA_DIR=/data PORT=8000 PYTHONUNBUFFERED=1
# Non-root user; a new named volume copies the ownership of /data
RUN useradd --create-home portal && mkdir /data && chown portal /data
USER portal
EXPOSE 8000
CMD ["python", "-m", "app.server"]
