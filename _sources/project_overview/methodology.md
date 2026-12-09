# Methodology

## Daily dividend growth

Each announcement is matched to the same firm's announcement closest to 365
days earlier, within 45 days. Aggregate growth on a day is the dollars
announced by matched firms divided by the same firms' dollars a year earlier.

## Persistent component

An AR(1) state observed with noise, estimated by maximum likelihood with the
Kalman filter. The robust version drops days with fewer than five matched
announcers and uses Student-t measurement errors.

## Predictive regressions

The filtered state at the end of a period predicts next period's growth.
Newey-West standard errors with three lags.

## Omissions

A recurring dividend from an established payer creates an expectation of an
announcement one year later. The expectation is met if a regular dividend is
declared, or goes ex, from 45 days before to 100 days after the expected
date. If neither happens and the firm is still a listed common stock, an
omission is recorded on the day that window closes.

The ex-date route and the rule that dividends of unspecified frequency create
no expectation were added after validation: CRSP leaves some declaration
dates empty and records others wrongly, and counting declarations alone
turned many of those gaps into suspensions that were followed by a dividend a
few weeks later.

## Caveats

- The robust filter is a simplified stand-in for the paper's model with jumps
  and stochastic volatility.
- Omissions are inferred, not observed, and are detected with a lag.
- The update ends in 2024, the last month of CRSP's legacy tables; later data
  need CRSP's new (CIZ) format and a check that it matches the old one.
