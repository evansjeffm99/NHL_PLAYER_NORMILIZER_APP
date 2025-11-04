# NHL Player Name Normalizer

A small Python toolkit to fetch NHL team and player data from the official NHL.com API and to normalize player names/IDs for consistent use across systems.

This repo contains:
- Data fetchers that build local CSV/JSON datasets for teams and current rosters
- A name/ID normalizer with exact and fuzzy matching, lookups, search, and export utilities

## Stack
- Language: Python (no framework)
- Package manager: pip (`requirements.txt`)
- Dependencies: `requests`
- Platform: Works offline after data download; uses public NHL.com web APIs

## Project Structure
```
NORMALIZER/
├─ PLAYER_INFO.py                # Fetches all team rosters; writes player datasets and ID↔name maps
├─ PLAYER_NORMALIZER.py          # Normalizer class + demo and a main that can rebuild datasets
├─ TEAM_GET_NORMALIZER.py        # Fetches current team list/standings; writes team datasets
├─ requirements.txt              # Python dependencies (requests)
├─ nhl_team_codes.json           # Generated: simplified team abbrev→name list
├─ nhl_team_codes_simple.csv     # Generated: simplified team list (CSV)
├─ nhl_teams.json                # Generated: full team info
├─ nhl_teams.csv                 # Generated: full team info (CSV)
├─ nhl_all_players.json          # Generated: full player roster data
├─ nhl_all_players.csv           # Generated: full player roster data (CSV)
├─ nhl_player_id_name_mapping.json # Generated: simple {nhl_id, full_name, team}
├─ nhl_player_id_name_mapping.csv  # Generated: simple mapping (CSV)
├─ player_normalization_table.csv  # Generated: export of normalizer reference table
└─ README.md
```

## Features
- Fetch current NHL teams and standings from `https://api-web.nhle.com/v1/standings/now`
- Extract team abbreviations and names (32 NHL teams) and save as JSON/CSV
- Fetch current rosters for all teams from `https://api-web.nhle.com/v1/roster/{TEAM}/current`
- Build local datasets of players (JSON/CSV) plus ID↔name mappings (JSON/CSV)
- Normalize player names to canonical NHL.com names and IDs
  - Exact and cleaned-name matches
  - Fuzzy matching via `difflib.SequenceMatcher` with configurable threshold
- Search players by text query with confidence scoring
- Export a compact `player_normalization_table.csv` for downstream use

## Requirements
- Python 3.x
- pip
- Internet access (for initial data fetches)

Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage
The typical workflow is:
1) Fetch team lists (creates team code files)
2) Fetch all players (uses team codes, creates player datasets)
3) Use the normalizer utilities and/or export reference tables

### 1) Fetch NHL teams
Creates `nhl_teams.json`, `nhl_teams.csv`, and simplified team code files.

```bash
python TEAM_GET_NORMALIZER.py
```

Outputs:
- `nhl_teams.json`, `nhl_teams.csv`
- `nhl_team_codes.json`, `nhl_team_codes_simple.csv`

### 2) Fetch all players (current rosters)
Reads `nhl_team_codes.json` and fetches rosters for every team; writes player datasets and simple ID↔name maps.

```bash
python PLAYER_INFO.py
```

Outputs:
- `nhl_all_players.json`, `nhl_all_players.csv`
- `nhl_player_id_name_mapping.json`, `nhl_player_id_name_mapping.csv`

### 3) Normalize names and explore utilities
You can run the demo which initializes the normalizer and showcases exact/fuzzy matching, search, and export.

```bash
python PLAYER_NORMALIZER.py
```

Notes:
- `PLAYER_NORMALIZER.py` includes both a `NHLPlayerNormalizer` class and a `main()` that rebuilds datasets (similar to `PLAYER_INFO.py`) before running a demo. If you already have up-to-date data files, you can import and use the class directly in your own scripts (see Examples below).

#### Examples (importing the normalizer)
```python
from PLAYER_NORMALIZER import NHLPlayerNormalizer

normalizer = NHLPlayerNormalizer(player_data_file='nhl_all_players.json')

# Exact or fuzzy normalization by name
result = normalizer.normalize_by_name('Auston Mathews', threshold=0.75)
if result:
    print(result['normalized_nhl_id'], result['normalized_name'], result['confidence'])

# Lookup by ID
player = normalizer.get_player_by_id(8479318)

# Search
matches = normalizer.search_players('Matthews', limit=5)

# Export a reference table (CSV)
normalizer.export_normalization_table('player_normalization_table.csv')
```

## Scripts
- `TEAM_GET_NORMALIZER.py`
  - `main()` fetches teams/standings and saves JSON/CSV files, plus simplified team code lists
- `PLAYER_INFO.py`
  - `main()` loads team codes, fetches all rosters, writes player datasets and ID↔name mapping files
  - Helper functions: `fetch_team_roster`, `extract_player_data`, `save_players_to_json/csv`, etc.
- `PLAYER_NORMALIZER.py`
  - `NHLPlayerNormalizer` class providing normalization utilities (exact/cleaned/fuzzy), search, batch normalize, export
  - `demo_normalizer()` prints examples
  - `main()` currently fetches players then runs the demo (can be used standalone)

## Environment Variables
- None required for basic usage.
- Optional/TODO:
  - Proxy configuration (if your environment requires outgoing HTTP proxy) — TODO: document example env vars and requests session settings if needed.
  - Rate limiting/backoff — the code sleeps briefly between requests; if you hit API limits, consider increasing delays — TODO: make this configurable via env var or CLI flag.

## Tests
- No automated tests included at this time.
- TODO: Add unit tests for name cleaning, fuzzy match thresholds, and data extraction functions.

## Data Notes
- All datasets are generated from public NHL.com endpoints at run time and saved locally in this directory.
- Roster files represent “current” rosters as of the fetch date/time. Re-run fetchers to refresh.
- IDs used are NHL.com player IDs and can serve as canonical identifiers across systems.

## Troubleshooting
- `FileNotFoundError: nhl_team_codes.json not found` — run `python TEAM_GET_NORMALIZER.py` first, then `python PLAYER_INFO.py`.
- Networking errors — check internet connectivity or corporate proxy requirements.
- Empty outputs — the upstream API may be temporarily unavailable; try again later.

## License
- TODO: Add a LICENSE file and specify license terms for this repository.