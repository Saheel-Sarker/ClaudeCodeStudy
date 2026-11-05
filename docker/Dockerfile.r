# R 4.3.3 environment matching He et al. (MSR '26) README, versions pinned.
FROM rocker/r-ver:4.3.3

RUN apt-get update && apt-get install -y --no-install-recommends \
    pandoc libcairo2-dev libxt-dev libfontconfig1-dev libssl-dev libcurl4-openssl-dev \
    libxml2-dev libharfbuzz-dev libfribidi-dev libfreetype6-dev libpng-dev libtiff5-dev \
    libjpeg-dev libudunits2-dev libgit2-dev libmagick++-dev \
    && rm -rf /var/lib/apt/lists/*

# Package snapshot: the base image's default (2024-04-23) predates several pinned versions
# (e.g. knitr 1.48, Jul 2024), so use a later date. The user agent makes the snapshot serve
# precompiled Linux binaries instead of source tarballs; install in parallel.
ARG SNAPSHOT=2024-09-01
RUN printf '%s\n' \
    "options(repos = c(CRAN = \"https://p3m.dev/cran/__linux__/jammy/${SNAPSHOT}\"))" \
    'options(HTTPUserAgent = sprintf("R/%s R (%s)", getRversion(), paste(getRversion(), R.version$platform, R.version$arch, R.version$os)), Ncpus = 4)' \
    >> /usr/local/lib/R/etc/Rprofile.site

# Exact versions from the replication package README ("R Packages" table).
COPY docker/r-packages.txt /tmp/r-packages.txt
COPY docker/install_packages.R /tmp/install_packages.R
RUN Rscript /tmp/install_packages.R
RUN Rscript -e 'install.packages("rmarkdown")'

COPY docker/knit.sh /usr/local/bin/knit.sh
RUN chmod +x /usr/local/bin/knit.sh
ENTRYPOINT ["/usr/local/bin/knit.sh"]
