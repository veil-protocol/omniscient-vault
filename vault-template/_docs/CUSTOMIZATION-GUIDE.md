<!--
SPDX-License-Identifier: MIT
Copyright (c) 2099 Omniscient Vault contributors
Licensed under the MIT License. See LICENSE in the repo root.
-->

# Customization Guide

Themes, CSS snippets, hotkey config, sync options, backup strategy, and the performance knobs that matter once the vault grows past a couple thousand notes.

Cross-references: [OBSIDIAN-PLUGIN-GUIDE](./OBSIDIAN-PLUGIN-GUIDE.md) · [DAILY-DRIVER-WORKFLOW](./DAILY-DRIVER-WORKFLOW.md) · [VAULT-STRUCTURE-RATIONALE](./VAULT-STRUCTURE-RATIONALE.md)

---

## Themes

Obsidian ships with default Light and Dark. Three community themes work especially well for a CTI-tempo vault:

### Minimal (kepano/obsidian-minimal)

- High contrast, clean typography, generous whitespace.
- Pairs well with Style Settings for fine-grained control.
- Recommended for analysts who spend hours reading prose.

Install: `Settings → Appearance → Themes → Manage → Browse → "Minimal" → Install → Use`.

### Things (colineckert/obsidian-things)

- Inspired by Cultured Code's task app.
- Strong checkbox + task styling — pairs well with the Tasks plugin.
- Recommend if you live in `OPEN-ACTIONS.md`.

### Catppuccin (catppuccin/obsidian)

- Four palettes (Latte, Frappé, Macchiato, Mocha).
- Excellent code-block syntax highlighting.
- Recommended if you author a lot of inline shell snippets or YAML.

After installing any theme, install **Style Settings** (see [OBSIDIAN-PLUGIN-GUIDE § Style Settings](./OBSIDIAN-PLUGIN-GUIDE.md#style-settings-mgmeyersobsidian-style-settings)) to expose the theme's configuration knobs. Bump the base font to 16-17px for long reading sessions.

---

## CSS snippets

Custom CSS lives in `vault-template/.obsidian/snippets/<name>.css`. Enable via `Settings → Appearance → CSS snippets → toggle`.

### Tier color-coding

Color-code campaign tier badges in the file explorer + tab titles.

```css
/* .obsidian/snippets/tier-colors.css */
.nav-file-title:has([data-tier="1"]) {
  border-left: 3px solid var(--color-red);
}
.nav-file-title:has([data-tier="2"]) {
  border-left: 3px solid var(--color-orange);
}
.nav-file-title:has([data-tier="3"]) {
  border-left: 3px solid var(--color-yellow);
}
```

Requires the File Explorer Markdown plugin to expose data-attributes from frontmatter, or a fallback selector based on filename prefix.

### Frontmatter callout box

Make frontmatter visually distinct from body content.

```css
/* .obsidian/snippets/frontmatter-callout.css */
.metadata-container {
  background: var(--background-secondary);
  border: 1px solid var(--background-modifier-border);
  border-radius: 6px;
  padding: 8px 12px;
  margin-bottom: 16px;
}
.metadata-container .metadata-property-key {
  font-weight: 600;
  color: var(--text-accent);
}
```

### Cockpit heading enhancements

Make the cockpit's H1 headings pop so the operator instantly knows which cockpit pane is active.

```css
/* .obsidian/snippets/cockpit-headings.css */
.workspace-leaf[data-path^="00-Cockpit"] h1 {
  border-bottom: 3px double var(--color-accent);
  padding-bottom: 4px;
  letter-spacing: 0.02em;
}
```

### KQL / shell syntax highlighting

Improve readability of code blocks tagged with `kql` (or `bash`, `powershell`).

```css
/* .obsidian/snippets/code-block-tweaks.css */
pre code.language-kql {
  background: #1a1d24;
  border-left: 4px solid #5cb85c;
  font-size: 0.92em;
}
pre code.language-powershell {
  border-left: 4px solid #569cd6;
}
pre code.language-bash {
  border-left: 4px solid #d19a66;
}
```

---

## Hotkeys

See [DAILY-DRIVER-WORKFLOW § Hotkeys](./DAILY-DRIVER-WORKFLOW.md#hotkeys) for the recommended remappings table. Two extra notes:

- **Export hotkeys**: `Cmd+P → Hotkeys: Export hotkeys` writes a JSON dump. Commit to the vault under `.obsidian/hotkeys.json` if multiple operators want a shared baseline.
- **Per-machine overrides**: keep machine-specific overrides in a non-tracked file. The vault `.gitignore` should exclude `.obsidian/workspaces.json` and `.obsidian/workspace.json` already.

---

## Vault sync options

Four common options. Pick one — mixing them produces conflicts.

### Obsidian Sync (paid, official)

- End-to-end encrypted on Obsidian's servers.
- Works across desktop, iOS, Android out of the box.
- Conflict resolution is handled cleanly.
- ~$10/month per user.
- Recommended if you want zero-effort sync and have no compliance issues with vendor servers.

Enable: `Settings → Core plugins → Sync → toggle ON → log in`.

### Syncthing (free, self-hosted)

- Peer-to-peer; no central server.
- Open-source, well-audited.
- Free.
- Works across macOS, Linux, Windows, Android (mobile setup is a little fiddly).
- Recommended for operators who want full infrastructure control or have data-residency requirements.

Setup:
1. Install Syncthing on each device.
2. Add `~/path/to/vault-template/` as a shared folder.
3. Pair devices via QR or device ID.
4. Set ignore patterns in `.stignore`:
   ```
   .obsidian/workspace.json
   .obsidian/workspaces.json
   .trash/
   .DS_Store
   ```

### iCloud (macOS / iOS only)

- Built-in on Apple devices.
- Conflict-prone — iCloud occasionally creates `(2)` variants of edited files.
- **Not recommended** for the Omniscient Vault. Frontmatter conflicts are silent and break Dataview.

### Git-backed (recommended for version-controlled vaults)

- Local commits with the Obsidian Git plugin or via terminal.
- Push to a private GitHub / GitLab / Gitea repo.
- Full version history, branching for major refactors.
- Manual conflict resolution (rare if you commit frequently).
- Pairs with CI for automated link-rot / frontmatter validation.

Setup:
1. `git init` inside the vault folder.
2. Add a `.gitignore`:
   ```
   .obsidian/workspace.json
   .obsidian/workspaces.json
   .obsidian/cache
   .trash/
   .DS_Store
   ```
3. Install the Obsidian Git plugin (see [OBSIDIAN-PLUGIN-GUIDE § Git](./OBSIDIAN-PLUGIN-GUIDE.md#git-denolehovobsidian-git)).
4. Configure auto-backup interval (60 min recommended).
5. Add a remote and push.

Combine git + Syncthing for the strongest setup: git for version history + collaboration, Syncthing for live edit sync across your own devices.

---

## Backup strategy

A defensible backup strategy has three layers.

### Layer 1: Live sync (Obsidian Sync or Syncthing)

Protects against single-device loss. Always-on. Latency: seconds.

### Layer 2: Hourly automated git commits

Protects against accidental delete / corruption / "I edited the wrong thing." Obsidian Git plugin set to 60-minute backup interval. Remote push to private repo. Latency: < 1 hour.

### Layer 3: Off-site snapshots

Protects against repo compromise / provider outage. Recommended:
- Daily `git bundle create vault-backup-$(date +%Y%m%d).bundle --all` to a separate cloud storage (S3, Backblaze B2, R2).
- Weekly full `tar.zst` of `vault-template/` to cold storage.

For a single-operator vault, Layer 1 + Layer 2 is usually sufficient. Add Layer 3 if the vault becomes business-critical.

### Restoration

- **From git**: `git checkout <sha> -- path/to/file.md` for a single file; full rollback via branch reset.
- **From Obsidian Sync version history**: `Settings → Sync → Version history` shows per-file history (90 days retained on standard plan).
- **From Syncthing versioning**: configure `.stversions/` to keep N versions per file.

---

## Conflict resolution

Sync conflicts happen when two devices edit the same file simultaneously.

- **Obsidian Sync**: creates a `filename (conflict).md` sibling. Open both, merge manually, delete the conflict file.
- **Syncthing**: creates `filename.sync-conflict-YYYYMMDD-HHMMSS-DEVICEID.md`. Same merge flow.
- **Git**: standard 3-way merge. If you author across multiple devices simultaneously, branch per device and merge weekly.

**Prevention**: commit / sync before switching devices. Set a sync interval shorter than your authoring sessions.

For frontmatter conflicts specifically: install the Linter and run "Lint all files" after a merge — it will normalize YAML key order across the merge boundary and surface remaining inconsistencies.

---

## Multi-vault setup

Recommend keeping a separate personal vault. Mixing operator artifacts with personal notes:
- Pollutes the graph view
- Breaks Dataview queries that assume the work-stream folder structure
- Risks accidental leak of operator content into a personal sync

Open multiple vaults: `File → Open another vault → Open folder as vault`. Obsidian remembers each vault's pane state independently.

If you want a single sidebar that bridges vaults, the "Vault Switcher" or "Obsidian Bridge" plugins exist but are unstable. Most operators just keep two Obsidian windows open.

---

## AI-CLI integration

The Omniscient Vault is designed for AI-CLI authorship (see `docs/AI-CLI-AGNOSTIC-RUNBOOK.md` at repo root). Integration patterns:

- **Direct file system access**: any AI CLI that can read/write files in the vault folder works. No vault-specific API needed.
- **Symlinks for shared library**: symlink `04-Library/` between vaults if multiple projects share the same threat-actor profiles.
- **CLI workspace separation**: AI tools that want a "scratch space" should write to `02-Briefings/cycle-deltas/_drafts/` (gitignored) and let the operator promote drafts manually.
- **Frontmatter as contract**: AI agents read + write frontmatter to coordinate. Example: an agent populates `last_validated_date` after a re-validation pass; the cockpit's freshness query immediately reflects it.

Avoid letting AI agents modify cockpit files (`00-Cockpit/*.md`) directly — those are pure Dataview and should not be hand-edited. Avoid letting AI agents write to `99-Templates/` — templates are infrastructure.

---

## Performance tuning

Once the vault crosses 2,000+ notes, a few knobs matter.

### Dataview

- Bump refresh interval to 5000 ms (`Settings → Dataview`).
- Avoid unbounded queries; add `LIMIT 50` defensively.
- See [DATAVIEW-COOKBOOK § Performance](./DATAVIEW-COOKBOOK.md#performance).

### Graph view

- Disable "Show attachment files" in the graph view filter — image / PDF nodes inflate the graph without adding signal.
- For vaults > 3k notes, the global graph becomes too dense to be useful. Use local graph (2 hops) instead.

### File indexing

- `Settings → Files & Links → Excluded files`: add `.trash/`, `_drafts/`, `99-Templates/_partials/`. These folders should not pollute search results or graph view.
- If you have very large binary attachments (Excalidraw exports, PDFs), keep them in a separate folder excluded from search.

### Startup time

- Disable unused community plugins. Each loaded plugin adds 50-200ms to startup.
- The Iconize plugin is the heaviest of the recommended set; only enable if you genuinely use icon-aided navigation.

### Mobile

- Obsidian mobile is slower than desktop. Disable heavy plugins (Dataview JS queries, Mind Map) on mobile via plugin settings if your mobile workflow is read-only.

---

## What NOT to customize

A handful of things look tempting to change but cause silent damage:

- **Don't rename work-stream folders** (`01-Advisory-Ingestion/`, etc.). Every cockpit query hardcodes the path.
- **Don't change frontmatter field names** in templates without updating every cockpit query. The Dataview validator (pattern 16) is the only thing that will catch the breakage, and only if you run it.
- **Don't disable Templater's "trigger on creation"**. Folder templates stop firing; new artifacts arrive with empty frontmatter.
- **Don't import a community theme that overrides callout colors** without checking the cockpit still reads correctly.
- **Don't enable "Use Markdown links" in Settings → Files & Links** mid-cycle. Obsidian will silently rewrite every wikilink in the vault on next edit. This is a one-way migration; pick wikilink-style at vault creation and stay there.

---

## A reasonable starter customization

For a new operator on day one, the minimum customization that materially improves the experience:

1. Install Minimal theme + Style Settings; bump base font to 16px.
2. Apply the `frontmatter-callout.css` snippet.
3. Configure the 9 hotkeys from [DAILY-DRIVER-WORKFLOW § Hotkeys](./DAILY-DRIVER-WORKFLOW.md#hotkeys).
4. Save the three workspaces (Cycle Authoring / Library Curation / Cockpit Review).
5. Set up git-backed sync with hourly auto-commit.
6. Pin the three cockpit pages in the Cockpit Review workspace.

Total setup time: ~30 minutes. Everything else can wait until the first 90 days of operation has revealed the actual pain points.
