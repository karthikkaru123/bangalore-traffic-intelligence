FROM apache/spark:3.5.1

USER root
WORKDIR /app

# Pre-download connector JARs at build time (avoids Ivy cache permission errors at runtime)
RUN /opt/spark/bin/spark-submit \
    --packages org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.postgresql:postgresql:42.7.3 \
    --master "local[1]" \
    /opt/spark/examples/src/main/python/pi.py 1 >/dev/null 2>&1 || true

RUN mkdir -p /checkpoints/traffic && chmod -R 777 /checkpoints

COPY services/spark_streaming /app/services/spark_streaming
COPY shared /app/shared

ENV PYTHONPATH=/app
ENV PYSPARK_PYTHON=python3
ENV SPARK_HOME=/opt/spark

# Run as root in local MVP so Ivy + checkpoint volumes stay writable
CMD ["/opt/spark/bin/spark-submit", \
     "--master", "local[*]", \
     "--packages", "org.apache.spark:spark-sql-kafka-0-10_2.12:3.5.1,org.postgresql:postgresql:42.7.3", \
     "/app/services/spark_streaming/jobs/traffic_streaming.py"]
