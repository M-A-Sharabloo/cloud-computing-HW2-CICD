
FROM python:3.12-slim
WORKDIR /service
COPY app ./app
ENV PORT=8000 DATA_DIR=/data
EXPOSE 8000
CMD ["python", "-m", "app.server"]
