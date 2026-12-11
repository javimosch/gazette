# gazette with one country's index inside. The build context holds the binary
# and data/ (see .github/workflows/image.yml).
FROM debian:bookworm-slim
COPY gazette /usr/local/bin/gazette
COPY data /data
USER 65534:65534
EXPOSE 2322
ENTRYPOINT ["gazette"]
CMD ["serve", "--data", "/data", "--host", "0.0.0.0", "--port", "2322"]
