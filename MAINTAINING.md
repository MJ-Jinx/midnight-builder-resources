# Maintaining Midnight Builder Resources

How the site is kept up to date, and the checklist for the weekly refresh. Human maintainers and the weekly Claude Code agent both follow it.

## Weekly schedule

| Day | China Standard Time | UTC | Job | What it does |
|---|---|---|---|---|
| Sunday | 08:00 | 00:00 | **Refresh catalog** (`refresh-catalog.yml`) | Updates stars, last-push dates and archived status in `data/catalog.json`, marks deleted or private repos `unavailable`, then commits to `main`. No review needed. |
| Sunday | right after | | **Link check** (`link-check.yml`) | Checks every link in `index.html`, `README.md` and the catalog. Opens a `broken-links` issue if any fail. |
| Sunday | 08:00 | 00:00 | **Version check** (`version-check.yml`) | Runs `scripts/check_versions.py`. Opens or updates a `versions` issue when the guide's versions fall behind upstream. |
| Monday | 08:30 | 00:30 | **Weekly refresh agent** (Claude Code cloud task) | Works through the checklist below on a new branch and opens one pull request. The owner reviews and merges it. |

GitHub often starts scheduled jobs hours late (6 to 12 hours on this repo so far). That is why the GitHub jobs run on Sunday: their catalog commit and any issues are in place before the agent starts on Monday. Every job can also be run by hand from the **Actions** tab.

## Weekly refresh checklist

1. **Versions.** Run `python3 scripts/check_versions.py`.
   - The support matrix ([JSON](https://github.com/midnightntwrk/midnight-docs/blob/main/docs/relnotes/support-matrix.json), [page](https://docs.midnight.network/relnotes/support-matrix)) decides which versions the guide pins. A newer npm package or GitHub release that the matrix doesn't list yet is not a reason to change a pin.
   - For each changed version, update every place `index.html` states it: the setup steps (Compact toolchain, proof server, first builds) and the watch-outs. Then update `data/versions.json` and the "As of <date>" stamps. Read the release notes linked from the matrix and add a watch-out if the upgrade breaks existing code.
   - Re-check the dated sentences even when nothing else changed: `mnkit` (it names the release on npm's `latest` tag and its date, and what the tool needs), the midnight-expert templates watch-out (remove it once the templates pin the matrix versions), and the MIDSKILLS `midskills-mcp` watch-out.
2. **Catalog** (`data/catalog.json`).
   - New MIPs in [midnight-improvement-proposals/mips](https://github.com/midnightntwrk/midnight-improvement-proposals/tree/main/mips), and status changes of listed MIPs. MIP entries link to `https://midnightntwrk.github.io/midnight-improvement-proposals/mips/<file name without .md>`.
   - Renamed repos: when the GitHub API's `full_name` differs from an entry's `repo`, update `repo`, `owner`, `url` and `name`.
   - Entries marked `unavailable` for four weeks or more: remove them.
   - An open `broken-links` issue: fix or remove each link, then close the issue in the pull request.
   - Network labels: an entry with a `network` value is shown as **Not on Mainnet yet**. When a project's README or site says it now runs on Mainnet, remove the value. Give new DApps, demos and starters a value when their README says they run only on Preview, Preprod, Stagenet or a local devnet, or are still in development.
   - Midnight City tab (`city`): check that each site still loads and still asks for no seed phrase or private key. Add new City projects only after the same check, and describe what they do without naming the people behind them.
3. **Wording rules.**
   - Neutral and factual. No "we use", no endorsements, no comparisons that rank projects against each other.
   - Never call a project dead or abandoned. The archived flag from GitHub says it.
   - Every entry keeps its Official or Community label. Official means published by midnightntwrk, LFDT-Minokawa, Cardano Foundation, Intersect, IOG or cardano-scaling.
   - Don't recommend running a package that isn't published yet, or a name that anyone could still claim on npm.
4. **Checks before the pull request.**
   - `python3 -c "import json; json.load(open('data/catalog.json')); json.load(open('data/versions.json'))"` passes.
   - `python3 scripts/check_versions.py` ends with "Everything matches".
   - Every link you added opens.
5. **Pull request.** Use one branch per week, `weekly-refresh/<YYYY-MM-DD>`, and a pull request titled `Weekly refresh <YYYY-MM-DD>`. List each change with the source that shows it. Close the `versions` and `broken-links` issues it resolves with `Closes #<n>`. If nothing needs to change, open no pull request.

## Images

`assets/readme-banner.png` (the README banner) and `og-image.png` (the link preview) are the same 1280×640 picture. Neither image contains a version number, so version updates don't touch them. If the picture changes, replace both files and bump the `?v=` value on the `og:image` and `twitter:image` URLs in `index.html`.
