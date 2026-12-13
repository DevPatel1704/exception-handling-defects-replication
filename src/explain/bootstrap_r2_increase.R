# Check R7 (docs/DECISION_RULES.md): bootstrap 95% interval for the R2 increase of BSFC and BSAP over BASE.
#
# Reads the model data and final simplified formulas saved by
#   Rscript src/reproduce/run_original.R fixed --dump-models --input data/new/<id>/input --out <dir>
# draws B bootstrap resamples of the modelled files (seed 2018), refits BASE, BSFC and BSAP with their final formulas
# on each resample, and reports the 95% percentile interval of R2(BSFC) - R2(BASE) and R2(BSAP) - R2(BASE)
# (Nagelkerke R2 of rms::lrm, apparent, i.e. on the resample the model is fitted to).
#
# Usage: Rscript src/explain/bootstrap_r2_increase.R <dump dir>/fixed <out dir> [B=1000]
suppressMessages(library(rms))
args <- commandArgs(trailingOnly = TRUE)
dump <- args[1]; out <- args[2]; B <- if (length(args) >= 3) as.integer(args[3]) else 1000L
dir.create(out, recursive = TRUE, showWarnings = FALSE)
set.seed(2018)

read_model <- function(name) {
  d <- read.csv(file.path(dump, paste0("model_data_CAT.", name, ".csv")), check.names = FALSE)
  f <- as.formula(paste(readLines(file.path(dump, paste0("final_form_CAT.", name, ".txt"))), collapse = " "))
  list(data = d, form = f)
}
M <- lapply(c(BASE = "BASE", BSFC = "BSFC", BSAP = "BSAP"), read_model)
key <- "File.Path"
if (all(sapply(M, function(m) key %in% names(m$data)))) {
  files <- M$BASE$data[[key]]
  for (n in names(M)) {        # align every model's rows on the same file order
    M[[n]]$data <- M[[n]]$data[match(files, M[[n]]$data[[key]]), ]
    stopifnot(identical(M[[n]]$data[[key]], files))
  }
} else {
  # The authors' model data carry no file identifier; the three data sets come from the same filtered rows in the
  # same order. Verify that before pairing rows by position: every shared column must be identical.
  stopifnot(length(unique(sapply(M, function(m) nrow(m$data)))) == 1)
  common <- Reduce(intersect, lapply(M, function(m) names(m$data)))
  for (cn in common) for (nm in c("BSFC", "BSAP")) stopifnot(isTRUE(all.equal(M$BASE$data[[cn]], M[[nm]]$data[[cn]])))
  files <- seq_len(nrow(M$BASE$data))
  message("Rows paired by position; ", length(common), " shared columns identical across models")
}
r2 <- function(m, idx) {
  fit <- try(lrm(m$form, data = m$data[idx, ]), silent = TRUE)
  if (inherits(fit, "try-error")) NA_real_ else unname(fit$stats["R2"])
}
n <- length(files); all_idx <- seq_len(n)
obs <- sapply(M, r2, idx = all_idx)
boot <- t(replicate(B, { idx <- sample.int(n, n, replace = TRUE); sapply(M, r2, idx = idx) }))
d_fc <- boot[, "BSFC"] - boot[, "BASE"]; d_ap <- boot[, "BSAP"] - boot[, "BASE"]
res <- data.frame(
  comparison = c("BSFC - BASE", "BSAP - BASE"),
  observed = c(obs["BSFC"] - obs["BASE"], obs["BSAP"] - obs["BASE"]),
  ci_low = c(quantile(d_fc, 0.025, na.rm = TRUE), quantile(d_ap, 0.025, na.rm = TRUE)),
  ci_high = c(quantile(d_fc, 0.975, na.rm = TRUE), quantile(d_ap, 0.975, na.rm = TRUE)),
  share_resamples_above_zero = c(mean(d_fc > 0, na.rm = TRUE), mean(d_ap > 0, na.rm = TRUE)),
  failed_fits = c(sum(is.na(d_fc)), sum(is.na(d_ap))), resamples = B, files = n)
res$includes_zero <- res$ci_low <= 0 & res$ci_high >= 0
write.csv(res, file.path(out, "bootstrap_r2_increase.csv"), row.names = FALSE)
writeLines(c(
  "# Check R7: bootstrap 95% interval of the R2 increase over BASE",
  "",
  sprintf("%d resamples of %d files (seed 2018); final simplified formulas refit on each resample; apparent Nagelkerke R2.", B, n),
  sprintf("Observed (apparent) R2: BASE %.3f, BSFC %.3f, BSAP %.3f.", obs["BASE"], obs["BSFC"], obs["BSAP"]),
  "",
  "| Comparison | Observed increase | 95% interval | Resamples with increase > 0 | Interval includes 0 |",
  "|---|---:|---|---:|:-:|",
  sprintf("| %s | %+.3f | [%+.3f, %+.3f] | %.1f%% | %s |", res$comparison, res$observed, res$ci_low, res$ci_high,
          100 * res$share_resamples_above_zero, ifelse(res$includes_zero, "yes", "no")),
  "",
  "Decision rule R7: if an interval includes 0, that Hibernate result is downgraded from Moderate to Weak."),
  file.path(out, "bootstrap_r2_increase.md"))
print(res)
