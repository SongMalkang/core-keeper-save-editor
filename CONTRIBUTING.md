# Contributing to Core Keeper Save Editor

A big welcome and thank you for considering contributing to **Core Keeper Save Editor**!

Reading and following these guidelines will help us make the contribution process easy and effective for everyone involved. It also communicates that you agree to respect the time of the developers managing and developing this open source project. In return, we will reciprocate that respect by addressing your issue, assessing changes, and helping you finalize your pull requests.

## Getting Started

Contributions are made to this repo via **Issues** and **Pull Requests (PRs)**. Before creating an Issue or PR make sure to search for existing Issues and PRs before.

### Issues

Issues should be used to report problems with the application or request a new feature. When you create a new Issue, a template will be loaded that will guide you through collecting and providing the information we need to investigate.

If you find an Issue that addresses the problem you're having, please add your own reproduction information to the existing issue rather than creating a new one.

### Pull Requests

PRs to our application are always welcome and can be a quick way to get your fix or improvement slated for the next release. In general, PRs should:

- Only fix/add the functionality in question.
- Include documentation of your changes in form of comments for the purpose of comprehensibility.
- Be accompanied by a complete Pull Request template (loaded automatically when a PR is created).

For changes that address core functionality or would require breaking changes (e.g. a major release), it's best to open an Issue to discuss your proposal first. This is not required but can save time creating and reviewing changes.

In general, we follow the "fork-and-pull" Git workflow:

1. Fork the repository to your own Github account
2. Clone the project to your machine
3. Create a branch locally with a succinct but descriptive name
4. Commit changes to the branch
6. Push changes to your fork
7. Open a PR in our repository and follow the PR template so that we can efficiently review the changes.

### Branch naming convention

Prefix your branch name with either `fix` or `feature` for bugfixes or features respectively, followed by the issue number and a concise descriptive name in snake case.

Examples:

* feature/#123_removing_items_from_inventory
* fix/#1234_items_overflowing
* fix/#123_skill_calculation

## Development Setup

### Prerequisites

- Node.js 18+ (Angular 15 supports Node 14.20+, 16.14+, 18.10+)
- npm 8+

### Install and run

````sh
npm install
npm start          # serves on http://localhost:4200
````

### Run tests

````sh
npm test           # karma + jasmine, opens browser
npx ng test --watch=false --browsers=ChromeHeadless   # CI-style headless
````

### Build for production

````sh
npm run build
````

## Working with Save Formats

Core Keeper occasionally bumps its save format version (currently 1.2.x is
v14, prior versions were v12). When contributing changes that touch save
format handling:

1. Open an issue first describing the format change.
2. Attach a sample save (with personal data such as `playerGuid` redacted
   if uncomfortable, though save files generally contain no privacy-sensitive
   information).
3. Prefer **backward-compatible** changes: declare new fields as optional
   (`field?: T`) so older saves keep loading.
4. Verify round-trip: import → export → byte-level diff against the original.

### Int64 fields and JS number precision

Some v14 fields store Int64 values (e.g. `characterCustomizationNew.skinColor.m_low`).
JavaScript's `JSON.parse` would silently truncate these to `Number.MAX_SAFE_INTEGER`
(2^53 − 1) precision, corrupting the value. To work around this, the editor
wraps `m_low` and `m_high` in string sentinels during import and unwraps
them during export — see the regex in
`src/app/components/tab-group/tab-group.component.ts`. The pattern is
analogous to the existing `Infinity` sentinel.

If you add a new field that stores Int64 values, follow the same pattern:
declare the type as `Int64Pair` (`{ m_low: string; m_high: string }`) and
extend the regex if the JSON path differs.

## Scope boundaries for current PRs

The repository currently has work staged on branch `1.2.0.7` to bring 1.2.x
support online. Work is split into discrete commit groups so each can be
reviewed independently:

- **Save format v14 model + round-trip** — type definitions and sentinel
  regex. No UI changes.
- **Item data extraction (1.2)** — Python pipeline updates for the new
  `*DataBlock` asset layout. Requires an AssetRipper dump.
- **Customization editing UI** — depends on the model PR and on IL2CPP
  decoding of `m_low`/`m_high` semantics.

If you're picking up an unfinished thread, comment on the relevant issue
first.
