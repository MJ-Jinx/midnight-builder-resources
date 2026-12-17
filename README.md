[![Midnight Builder Resources](assets/readme-banner.png)](https://mj-jinx.github.io/midnight-builder-resources/)

# Midnight Builder Resources

A setup guide for Claude Code in VS Code, plus a searchable catalog of 410+ repos, tools and Midnight Improvement Proposals for building on Cardano and Midnight.

**Read it here: https://mj-jinx.github.io/midnight-builder-resources/**

> [!WARNING]
> **Disclaimer.** This is a resource list for learning, not an endorsement or an audit. Check every repo, tool and command yourself before you use it. This space changes fast: projects get updated, abandoned or compromised without notice, and entries here can go out of date. You use anything listed here at your own risk, and the author accepts no responsibility for any loss, damage or other outcome. Nothing here is financial, legal or security advice.

## What's inside

- **Setup guide:** Windows (WSL), macOS and Linux. It covers VS Code extensions, Node, the Compact toolchain, the proof server, Aiken, Claude Code plugins and skills, MCP servers, wallets, faucets and first builds, plus watch-outs.
- **All tools tab (the page opens here):** every catalog entry in one list, grouped by section (Midnight, Midnight City, Cardano, AI tools) with a section filter.
- **Midnight tab:** official repos, community tools and DApps, every MIP, the projects listed in Midnight Awesome DApps, and the GitHub repos of projects in the official [ecosystem catalog](https://midnight.network/ecosystem-catalog).
- **Midnight City tab:** the official links for Midnight City, Midnight's simulation city run by AI agents, plus guides, agent kits, shops and stats made by City players.
- **Cardano tab:** languages, SDKs, chain APIs, infrastructure, DEXs, lending, oracles and research.
- **AI tools tab:** Claude Code plugins, agent skills and MCP servers for both chains.
- **Labels:** every entry is marked **Official** (published by the chain's own organizations: Midnight, Cardano Foundation, Intersect, IOG) or **Community** (everyone else, listed but not audited), plus a category and a complexity level (Beginner, Intermediate or Advanced). Entries that run only on a test network (Preview, Preprod, Stagenet) or a local devnet, or are still in development, carry an amber **Not on Mainnet yet** label that says where they run.
- **Search and filters:** search across everything, then filter by source, level, network and category. A search can be shared as a link, for example `?q=oracle`, and `?net=not` opens the list with only the entries that are not on Mainnet yet.
- **Sorting:** **Recommended** (the default) or **Latest updated**, which lists entries by their last GitHub push, newest first. Entries without a GitHub repo come last. Share it as a link with `?sort=updated`, for example `?sort=updated#all`.

## Updating

The page is `index.html`. The catalog is `data/catalog.json`, and each entry looks like this:

```json
{
  "name": "midnight-js",
  "owner": "midnightntwrk",
  "url": "https://github.com/midnightntwrk/midnight-js",
  "repo": "midnightntwrk/midnight-js",
  "tab": "midnight",
  "chain": "midnight",
  "category": "SDKs & libraries",
  "level": "Intermediate",
  "desc": "TypeScript SDK for deploying and calling contracts.",
  "official": true,
  "start": 4,
  "note": null,
  "tags": [],
  "links": [{ "label": "Docs", "url": "https://docs.midnight.network" }]
}
```

- **`tab`** is `midnight`, `city` (Midnight City), `cardano` or `ai`, and `category` must be one of that tab's categories listed at the top of the file.
- **`also` and `alsoCategory`** show an entry on a second tab.
- **`start`** is a rank: a number from 1 puts the entry in the tab's "Start here" cards in that order, and `0` leaves it out.
- **`network`** marks an entry that is **not on Mainnet yet** and says where it runs instead, for example `"Preprod"`, `"Preview, Preprod"`, `"Local devnet"`, `"Stagenet"` or `"In development"`. Leave it out for entries on Mainnet and for libraries, docs and tools where it doesn't apply. Base it on the project's own README or site, and remove it once the project says it runs on Mainnet.
- **`note`** shows a warning line under the entry. **`tags`** add extra chips, and **`links`** add extra links next to the entry.
- **`stars`, `updated`, `pushed`, `archived` and `unavailable`** are filled in by the weekly refresh, so you don't need to set them by hand.

Edit the file on GitHub with the pencil icon or locally, then commit to `main`. GitHub Pages republishes in a minute or two.

## Automatic upkeep

The three GitHub workflows run on Sundays at 08:00 China Standard Time (00:00 UTC), though GitHub often starts them hours late. The refresh agent runs on Mondays.

- **Refresh catalog** (`.github/workflows/refresh-catalog.yml`): updates stars, last-push dates (used by the Latest updated sort) and archived status from GitHub, and commits the changes. A repo that is deleted or made private is marked `unavailable` and hidden from the site.
- **Link check** (`.github/workflows/link-check.yml`, right after the refresh and on every push): checks every link and opens an issue listing any that break.
- **Version check** (`.github/workflows/version-check.yml`): compares the versions the setup guide states (`data/versions.json`) with the Midnight support matrix, the official examples and npm, and opens an issue when something changed.
- **Weekly refresh agent** (Mondays 08:30 China Standard Time): a scheduled Claude Code agent applies version, wording and catalog updates on a branch and opens a pull request for review.

You can run any of the workflows by hand from the **Actions** tab. [MAINTAINING.md](MAINTAINING.md) has the full weekly checklist.

## Banner

The README banner (`assets/readme-banner.png`) and the preview image shown when the link is shared on Discord, X, Slack and other sites (`og-image.png`) are the same 1280×640 picture. Neither contains a version number. To change it:

1. Replace both files with the new image.
2. In `index.html`, bump the `?v=` value on the `og:image` and `twitter:image` URLs, for example `og-image.png?v=20261207`. Social sites cache previews by URL, and the new value makes them fetch the new image.
3. To refresh a preview that was already posted, share the link with any query added, for example `https://mj-jinx.github.io/midnight-builder-resources/?v=2`. Discord caches each page URL's embed, so a new URL gets a fresh one.

The header at the top of the site is HTML and CSS in `index.html`, so it adapts to phones and dark mode. Its logos are alpha masks in `assets/logos/`, coloured by CSS. `assets/banner-source.html` is an earlier generated preview design (1200×630), kept for reference.

## Suggest a fix

If a link is broken, a version is out of date or a project is missing, please open an issue or a pull request.
