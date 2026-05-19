# 04 — Library

## Purpose

The **durable reference layer**. Notes here are not cycle-bounded; they
accumulate institutional knowledge across many cycles, campaigns, and
engagements.

Three sub-libraries:

- `threat-actors/` — one note per tracked actor or cluster.
- `malware/` — one note per malware family or framework.
- `techniques/` — one note per TTP analytic, typically anchored to a MITRE
  ATT&CK technique ID.

These are the notes you `[[wiki-link]]` to from every advisory, dossier, and
campaign card.

---

## Frontmatter requirements

### Threat actor (`99-Templates/threat-actor-profile-template.md`)

```yaml
actor_id: <CANONICAL-NAME>      # e.g. ACTOR-EXAMPLE-1
aliases: []                     # all vendor names
tier: tier-1|tier-2|tier-3|tier-4
motivation: financial|espionage|hacktivist|destructive|mixed
origin: <country-or-region or unknown>
first_observed: YYYY-MM-DD
last_observed: YYYY-MM-DD
confidence: 0-1
linked_techniques: []
linked_malware: []
linked_campaigns: []
sources: []
```

### Malware family (`99-Templates/malware-family-template.md`)

```yaml
malware_id: MAL-<NAME>
aliases: []
family_type: stealer|ransomware|rat|loader|backdoor|wiper|other
first_observed: YYYY-MM-DD
last_observed: YYYY-MM-DD
known_operators: []             # actor IDs
linked_techniques: []
sources: []
```

### Technique note

Use `99-Templates/dossier-template.md` is overkill here; use a simple
frontmatter:

```yaml
technique_id: T<NNNN>           # MITRE ATT&CK ID
aliases: []
tactic: initial-access|execution|persistence|...
known_users: []
detection_difficulty: low|medium|high
sources: []
```

---

## Dataview examples

### Threat actors by tier

````dataview
TABLE actor_id, tier, motivation, last_observed
FROM "04-Library/threat-actors"
SORT tier ASC, last_observed DESC
````

### Malware families with no linked operator

````dataview
TABLE malware_id, family_type
FROM "04-Library/malware"
WHERE length(known_operators) = 0
SORT malware_id
````

### Techniques with no detection guidance

````dataview
TABLE technique_id, tactic, detection_difficulty
FROM "04-Library/techniques"
WHERE detection_difficulty = "high"
SORT technique_id
````
