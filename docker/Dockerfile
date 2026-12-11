# gazette with one country's index inside. The build context holds the binary
# and data/ (see .github/workflows/image.yml).
FROM debian:bookworm-slim
COPY gazette /usr/local/bin/gazette
COPY data /data
# keep the server's own memory small (see README)
ENV MALLOC_ARENA_MAX=1 MALLOC_TRIM_THRESHOLD_=65536 MALLOC_MMAP_THRESHOLD_=131072
USER 65534:65534
EXPOSE 2322
ENTRYPOINT ["gazette"]
CMD ["serve", "--data", "/data", "--host", "0.0.0.0", "--port", "2322"]
