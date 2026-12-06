FROM python:3.11-slim
WORKDIR /app
COPY practice /app/practice
RUN mkdir -p /data && chown -R 10001:10001 /app /data
ENV PET_DB=/data/world.sqlite3
ENV PORT=8010
USER 10001
EXPOSE 8010
CMD ["python", "-m", "practice.petworld", "serve", "--host", "0.0.0.0"]
