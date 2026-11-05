# Install the exact package versions from r-packages.txt, then verify them.
# For each package:
#   1) skip if already installed at that version (e.g. pulled in as a dependency)
#   2) if the dated snapshot (options(repos), set in Rprofile.site) has exactly that version, use it
#   3) otherwise download ONLY that package's tarball from the CRAN archive and install it,
#      with its dependencies still resolved from the snapshot. (Falling back to install_version
#      with live-CRAN repos would pull the newest dependencies, e.g. an xfun too new for knitr 1.48.)
pk <- read.table("/tmp/r-packages.txt", col.names = c("pkg", "ver"), stringsAsFactors = FALSE)
install.packages("remotes")
snapshot <- getOption("repos")[["CRAN"]]
avail <- available.packages(repos = snapshot)
message("Snapshot: ", snapshot)
norm <- function(v) gsub("-", ".", v)
have <- function(p, v) requireNamespace(p, quietly = TRUE) && as.character(packageVersion(p)) == norm(v)
for (i in seq_len(nrow(pk))) {
  p <- pk$pkg[i]; v <- pk$ver[i]
  if (have(p, v)) { message("OK (already): ", p, " ", v); next }
  if (p %in% rownames(avail) && avail[p, "Version"] == v) {
    message("SNAPSHOT: ", p, " ", v)
    install.packages(p)
  } else {
    message("ARCHIVE tarball: ", p, " ", v, " (snapshot has ",
            if (p %in% rownames(avail)) avail[p, "Version"] else "none", ")")
    base <- "https://cloud.r-project.org/src/contrib"
    urls <- c(sprintf("%s/Archive/%s/%s_%s.tar.gz", base, p, p, v), sprintf("%s/%s_%s.tar.gz", base, p, v))
    ok <- FALSE
    for (u in urls) {
      ok <- tryCatch({ remotes::install_url(u, upgrade = "never"); TRUE }, error = function(e) FALSE)
      if (ok) break
    }
    if (!ok) stop("could not install ", p, " ", v, " from the CRAN archive")
  }
}
bad <- pk[!mapply(have, pk$pkg, pk$ver), ]
if (nrow(bad) > 0) {
  for (i in seq_len(nrow(bad))) {
    p <- bad$pkg[i]
    inst <- tryCatch(as.character(packageVersion(p)), error = function(e) "NOT INSTALLED")
    err <- tryCatch({ loadNamespace(p); "loads fine" }, error = function(e) conditionMessage(e))
    message("MISMATCH ", p, ": wanted ", bad$ver[i], ", installed ", inst, ", load: ", err)
  }
  stop("version mismatch for pinned packages")
}
message("All ", nrow(pk), " pinned packages verified.")
