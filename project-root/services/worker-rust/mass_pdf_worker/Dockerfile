FROM rust:1.93

WORKDIR /app

COPY . .

RUN cargo install --path .

CMD ["mass_pdf_worker"]
