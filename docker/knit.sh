#!/usr/bin/env bash
# Usage: knit.sh <NotebookName without .Rmd>
# Expects the original package mounted read-only at /pkg and a writable /out.
set -euo pipefail
nb="${1:?notebook name, e.g. DiffInDiffBorusyak}"
work=/work
mkdir -p "$work/notebooks" "$work/plots" /out
cp /pkg/notebooks/*.Rmd "$work/notebooks/"
ln -sfn /pkg/data "$work/data"
cd "$work/notebooks"
# DEVIATION (logged in /out/PATCHES.txt): continue past a failing chunk (error=TRUE) so that
# one broken figure does not hide the other results. Only the throwaway copy is patched.
if [ "${KNIT_CONTINUE_ON_ERROR:-1}" = "1" ]; then
  sed -i 's/knitr::opts_chunk\$set(echo = TRUE, warning = FALSE, message = FALSE)/knitr::opts_chunk$set(echo = TRUE, warning = FALSE, message = FALSE, error = TRUE)/' "${nb}.Rmd"
  grep -q "error = TRUE" "${nb}.Rmd" || { echo "PATCH FAILED: error=TRUE not applied" >&2; exit 2; }
  echo "${nb}.Rmd: added error = TRUE to the setup chunk (continue past failing chunks)" > /out/PATCHES.txt
fi
# DEVIATION 2 (logged): export the raw estimates, which the notebook only plots/prints rounded.
if [ "$nb" = "DiffInDiffBorusyak" ]; then
  printf '
```{r export_estimates}
write.csv(dplyr::bind_rows(lapply(names(dynamic_results), function(n) cbind(outcome=n, as.data.frame(dynamic_results[[n]])))), "/out/dynamic_estimates.csv", row.names=FALSE)
write.csv(dplyr::bind_rows(lapply(names(static_results), function(n) cbind(outcome=n, as.data.frame(static_results[[n]])))), "/out/static_estimates.csv", row.names=FALSE)
```
' >> "${nb}.Rmd"
  echo "${nb}.Rmd: appended chunk export_estimates (writes dynamic/static estimates to CSV)" >> /out/PATCHES.txt
fi
Rscript -e 'ip <- installed.packages()[, c("Package","Version")]; write.table(ip[order(ip[,1]),], "/out/packages.tsv", sep="\t", quote=FALSE, row.names=FALSE)'
Rscript -e 'writeLines(capture.output(sessionInfo()), "/out/sessioninfo.txt")'
Rscript -e "rmarkdown::render('${nb}.Rmd', output_dir='/out')"
mkdir -p /out/plots && cp -r "$work/plots/." /out/plots/
