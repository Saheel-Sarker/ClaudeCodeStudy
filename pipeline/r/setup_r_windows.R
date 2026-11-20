# Native Windows R setup (no Docker, no WSL), matching the pinned environment of docker/Dockerfile.r:
# R 4.3.3, package archive dated 2024-09-01 (Posit Package Manager, Windows binaries), and the exact package
# versions in docker/r-packages.txt (from He et al.'s README). Same install logic as docker/install_packages.R.
# Run: C:/scan-data/tools/R-4.3.3/bin/Rscript.exe pipeline/r/setup_r_windows.R
options(repos = c(CRAN = "https://p3m.dev/cran/2024-09-01"), Ncpus = 4, install.packages.compile.from.source = "never")
args <- commandArgs(trailingOnly = FALSE)
here <- dirname(normalizePath(sub("^--file=", "", args[grep("^--file=", args)])))
pk <- read.table(file.path(here, "..", "..", "docker", "r-packages.txt"), col.names = c("pkg", "ver"), stringsAsFactors = FALSE)
extra <- c("rmarkdown")
avail <- available.packages()
norm <- function(v) gsub("-", ".", v)
have <- function(p, v) requireNamespace(p, quietly = TRUE) && as.character(packageVersion(p)) == norm(v)
need <- pk[!mapply(have, pk$pkg, pk$ver), ]
in_snap <- need$pkg %in% rownames(avail) & avail[match(need$pkg, rownames(avail)), "Version"] == need$ver
if (any(in_snap)) install.packages(need$pkg[in_snap], type = "binary")
# data.table 1.15.4 is not in the 2024-09-01 archive (it has 1.16.0) and building it from source needs Rtools, which we
# do not install; the 2024-06-01 archive has the Windows binary of exactly 1.15.4.
if ("data.table" %in% need$pkg[!in_snap]) {
  install.packages("data.table", repos = "https://p3m.dev/cran/2024-06-01", type = "binary")
  in_snap[need$pkg == "data.table"] <- TRUE
}
for (i in which(!in_snap)) {
  p <- need$pkg[i]; v <- need$ver[i]
  message("ARCHIVE source: ", p, " ", v, " (snapshot has ", if (p %in% rownames(avail)) avail[p, "Version"] else "none", ")")
  url <- sprintf("https://cloud.r-project.org/src/contrib/Archive/%s/%s_%s.tar.gz", p, p, v)
  install.packages(url, repos = NULL, type = "source")
}
for (e in extra) if (!requireNamespace(e, quietly = TRUE)) install.packages(e, type = "binary")
bad <- pk[!mapply(have, pk$pkg, pk$ver), ]
if (nrow(bad) > 0) {
  for (i in seq_len(nrow(bad))) message("MISMATCH ", bad$pkg[i], ": wanted ", bad$ver[i], ", installed ",
    tryCatch(as.character(packageVersion(bad$pkg[i])), error = function(e) "NOT INSTALLED"))
  stop("version mismatch for pinned packages")
}
message("All ", nrow(pk), " pinned packages verified.")
