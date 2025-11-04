import requests
import time
from typing import List, Dict, Optional

def load_team_codes(filename: str = 'nhl_team_codes.json') -> List[Dict]:
    """Load team codes from JSON file"""
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        print(f"Error: {filename} not found. Please run fetch_nhl_teams.py first.")
        return []

def fetch_team_roster(team_code: str) -> Optional[Dict]:
    """Fetch roster data for a specific team"""
    url = f"https://api-web.nhle.com/v1/roster/{team_code}/current"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching roster for {team_code}: {e}")
        return None

def extract_player_data(roster_data: Dict, team_code: str, team_name: str) -> List[Dict]:
    """Extract player information from roster data"""
    players = []
    
    if not roster_data:
        return players
    
    # Process forwards
    if 'forwards' in roster_data:
        for player in roster_data['forwards']:
            players.append(extract_player_info(player, team_code, team_name, 'Forward'))
    
    # Process defensemen
    if 'defensemen' in roster_data:
        for player in roster_data['defensemen']:
            players.append(extract_player_info(player, team_code, team_name, 'Defenseman'))
    
    # Process goalies
    if 'goalies' in roster_data:
        for player in roster_data['goalies']:
            players.append(extract_player_info(player, team_code, team_name, 'Goalie'))
    
    return players

def extract_player_info(player: Dict, team_code: str, team_name: str, position_type: str) -> Dict:
    """Extract individual player information"""
    first_name = player.get('firstName', {}).get('default', '')
    last_name = player.get('lastName', {}).get('default', '')
    
    return {
        'nhl_id': player.get('id'),  # This is the normalized NHL.com ID
        'first_name': first_name,
        'last_name': last_name,
        'full_name': f"{first_name} {last_name}",
        'sweater_number': player.get('sweaterNumber'),
        'position_code': player.get('positionCode'),
        'position_type': position_type,
        'shoots_catches': player.get('shootsCatches'),
        'height_in_inches': player.get('heightInInches'),
        'height_in_centimeters': player.get('heightInCentimeters'),
        'weight_in_pounds': player.get('weightInPounds'),
        'weight_in_kilograms': player.get('weightInKilograms'),
        'birth_date': player.get('birthDate'),
        'birth_city': player.get('birthCity', {}).get('default', ''),
        'birth_country': player.get('birthCountry'),
        'birth_state_province': player.get('birthStateProvince', {}).get('default', ''),
        'team_abbrev': team_code,
        'team_name': team_name,
        'headshot': player.get('headshot'),
    }

def fetch_all_players() -> List[Dict]:
    """Fetch all players from all NHL teams"""
    teams = load_team_codes()
    
    if not teams:
        return []
    
    all_players = []
    total_teams = len(teams)
    
    print(f"\nFetching rosters for {total_teams} NHL teams...\n")
    
    for idx, team in enumerate(teams, 1):
        team_code = team['teamAbbrev']
        team_name = team['teamName']
        
        print(f"[{idx}/{total_teams}] Fetching {team_name} ({team_code})...")
        
        roster_data = fetch_team_roster(team_code)
        
        if roster_data:
            players = extract_player_data(roster_data, team_code, team_name)
            all_players.extend(players)
            print(f"  ✓ Found {len(players)} players")
        else:
            print(f"  ✗ Failed to fetch roster")
        
        # Be respectful to the API - add a small delay
        time.sleep(0.5)
    
    return all_players

def save_players_to_json(players: List[Dict], filename: str):
    """Save player data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(players, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Saved {len(players)} players to {filename}")

def save_players_to_csv(players: List[Dict], filename: str):
    """Save player data to CSV file"""
    if not players:
        print("No players to save")
        return
    
    fieldnames = list(players[0].keys())
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(players)
    print(f"✓ Saved {len(players)} players to {filename}")

def save_simple_id_name_mapping(players: List[Dict]):
    """Save simple ID to Name mapping files"""
    # Create simple mapping with ID and Name side by side
    simple_mapping = [
        {
            'nhl_id': player['nhl_id'],
            'full_name': player['full_name'],
            'team': player['team_abbrev']
        }
        for player in players
    ]
    
    # Sort by name
    simple_mapping.sort(key=lambda x: x['full_name'])
    
    # Save to JSON
    with open('nhl_player_id_name_mapping.json', 'w', encoding='utf-8') as f:
        json.dump(simple_mapping, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved ID-Name mapping to nhl_player_id_name_mapping.json")
    
    # Save to CSV
    with open('nhl_player_id_name_mapping.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['nhl_id', 'full_name', 'team'])
        writer.writeheader()
        writer.writerows(simple_mapping)
    print(f"✓ Saved ID-Name mapping to nhl_player_id_name_mapping.csv")

def main():
    print("=" * 60)
    print("NHL PLAYER DATA FETCHER")
    print("Using NHL.com API as the source of truth")
    print("=" * 60)
    
    # Fetch all players
    players = fetch_all_players()
    
    if not players:
        print("\nNo player data collected. Exiting.")
        return
    
    # Sort players by team and name
    players.sort(key=lambda x: (x['team_abbrev'], x['last_name'], x['first_name']))
    
    print(f"\n{'=' * 60}")
    print(f"TOTAL PLAYERS COLLECTED: {len(players)}")
    print(f"{'=' * 60}\n")
    
    # Save complete player data
    print("Saving complete player data...")
    save_players_to_json(players, 'nhl_all_players.json')
    save_players_to_csv(players, 'nhl_all_players.csv')
    
    # Save simple ID-Name mapping
    print("\nSaving ID-Name mappings...")
    save_simple_id_name_mapping(players)
    
    print(f"\n{'=' * 60}")
    print("✓ ALL FILES CREATED SUCCESSFULLY!")
    print(f"{'=' * 60}\n")
    
    # Display summary statistics
    print("Summary by Team:")
    print("-" * 60)
    team_counts = {}
    for player in players:
        team = player['team_abbrev']
        team_counts[team] = team_counts.get(team, 0) + 1
    
    for team in sorted(team_counts.keys()):
        print(f"  {team}: {team_counts[team]} players")
    
    print(f"\n{'=' * 60}")
    print("Files created:")
    print("  1. nhl_all_players.json - Complete player data (JSON)")
    print("  2. nhl_all_players.csv - Complete player data (CSV)")
    print("  3. nhl_player_id_name_mapping.json - ID-Name mapping (JSON)")
    print("  4. nhl_player_id_name_mapping.csv - ID-Name mapping (CSV)")
    print(f"{'=' * 60}\n")

if __name__ == "__main__":
    main()


import json
import csv
from typing import Dict, Optional, List
from difflib import SequenceMatcher

class NHLPlayerNormalizer:
    """
    NHL Player Name and ID Normalizer
    Uses NHL.com IDs and Names as the source of truth
    """
    
    def __init__(self, player_data_file: str = 'nhl_all_players.json'):
        """Initialize the normalizer with player data"""
        self.players = self._load_player_data(player_data_file)
        self.player_id_map = self._build_id_map()
        self.player_name_map = self._build_name_map()
        print(f"✓ Normalizer initialized with {len(self.players)} players")
    
    def _load_player_data(self, filename: str) -> List[Dict]:
        """Load player data from JSON file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Error: {filename} not found. Please run fetch_nhl_players.py first.")
            return []
    
    def _build_id_map(self) -> Dict[int, Dict]:
        """Build a map of NHL IDs to player data"""
        return {player['nhl_id']: player for player in self.players if player.get('nhl_id')}
    
    def _build_name_map(self) -> Dict[str, Dict]:
        """Build a map of normalized names to player data"""
        name_map = {}
        for player in self.players:
            # Create multiple name variations for fuzzy matching
            full_name = player['full_name'].lower().strip()
            last_first = f"{player['last_name']} {player['first_name']}".lower().strip()
            
            name_map[full_name] = player
            name_map[last_first] = player
            
            # Also add without special characters
            full_name_clean = self._clean_name(full_name)
            name_map[full_name_clean] = player
        
        return name_map
    
    def _clean_name(self, name: str) -> str:
        """Remove special characters and normalize spacing"""
        import unicodedata
        # Remove accents
        name = ''.join(
            c for c in unicodedata.normalize('NFD', name)
            if unicodedata.category(c) != 'Mn'
        )
        # Remove special characters except spaces and hyphens
        name = ''.join(c if c.isalnum() or c in ' -' else ' ' for c in name)
        # Normalize spacing
        return ' '.join(name.split()).lower()
    
    def normalize_by_id(self, external_id: int) -> Optional[Dict]:
        """
        Normalize an external player ID to NHL.com ID and data
        
        Args:
            external_id: The external player ID to normalize
            
        Returns:
            Dict with normalized player data or None if not found
        """
        if external_id in self.player_id_map:
            return {
                'normalized_nhl_id': external_id,
                'normalized_name': self.player_id_map[external_id]['full_name'],
                'player_data': self.player_id_map[external_id]
            }
        return None
    
    def normalize_by_name(self, name: str, threshold: float = 0.85) -> Optional[Dict]:
        """
        Normalize a player name to NHL.com ID and standardized name
        
        Args:
            name: The player name to normalize
            threshold: Similarity threshold for fuzzy matching (0.0 to 1.0)
            
        Returns:
            Dict with normalized player data or None if not found
        """
        # Try exact match first
        name_lower = name.lower().strip()
        if name_lower in self.player_name_map:
            player = self.player_name_map[name_lower]
            return {
                'normalized_nhl_id': player['nhl_id'],
                'normalized_name': player['full_name'],
                'match_type': 'exact',
                'confidence': 1.0,
                'player_data': player
            }
        
        # Try cleaned name
        name_clean = self._clean_name(name)
        if name_clean in self.player_name_map:
            player = self.player_name_map[name_clean]
            return {
                'normalized_nhl_id': player['nhl_id'],
                'normalized_name': player['full_name'],
                'match_type': 'exact_cleaned',
                'confidence': 0.95,
                'player_data': player
            }
        
        # Fuzzy match
        best_match = None
        best_ratio = 0.0
        
        for stored_name, player in self.player_name_map.items():
            ratio = SequenceMatcher(None, name_clean, stored_name).ratio()
            if ratio > best_ratio and ratio >= threshold:
                best_ratio = ratio
                best_match = player
        
        if best_match:
            return {
                'normalized_nhl_id': best_match['nhl_id'],
                'normalized_name': best_match['full_name'],
                'match_type': 'fuzzy',
                'confidence': best_ratio,
                'player_data': best_match
            }
        
        return None
    
    def get_player_by_id(self, nhl_id: int) -> Optional[Dict]:
        """Get complete player data by NHL.com ID"""
        return self.player_id_map.get(nhl_id)
    
    def search_players(self, query: str, limit: int = 10) -> List[Dict]:
        """
        Search for players by name
        
        Args:
            query: Search query
            limit: Maximum number of results
            
        Returns:
            List of matching players with confidence scores
        """
        query_clean = self._clean_name(query)
        results = []
        
        for player in self.players:
            player_name = self._clean_name(player['full_name'])
            ratio = SequenceMatcher(None, query_clean, player_name).ratio()
            
            if ratio > 0.5:  # Minimum threshold for search
                results.append({
                    'nhl_id': player['nhl_id'],
                    'name': player['full_name'],
                    'team': player['team_abbrev'],
                    'position': player['position_code'],
                    'confidence': ratio
                })
        
        # Sort by confidence and limit results
        results.sort(key=lambda x: x['confidence'], reverse=True)
        return results[:limit]
    
    def batch_normalize_names(self, names: List[str]) -> List[Dict]:
        """
        Normalize a batch of player names
        
        Args:
            names: List of player names to normalize
            
        Returns:
            List of normalization results
        """
        results = []
        for name in names:
            result = self.normalize_by_name(name)
            if result:
                results.append({
                    'input_name': name,
                    'normalized_name': result['normalized_name'],
                    'nhl_id': result['normalized_nhl_id'],
                    'match_type': result['match_type'],
                    'confidence': result['confidence']
                })
            else:
                results.append({
                    'input_name': name,
                    'normalized_name': None,
                    'nhl_id': None,
                    'match_type': 'not_found',
                    'confidence': 0.0
                })
        return results
    
    def export_normalization_table(self, output_file: str = 'player_normalization_table.csv'):
        """Export a reference table for all players"""
        with open(output_file, 'w', newline='', encoding='utf-8') as f:
            fieldnames = ['nhl_id', 'full_name', 'first_name', 'last_name', 'team', 'position']
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            
            for player in self.players:
                writer.writerow({
                    'nhl_id': player['nhl_id'],
                    'full_name': player['full_name'],
                    'first_name': player['first_name'],
                    'last_name': player['last_name'],
                    'team': player['team_abbrev'],
                    'position': player['position_code']
                })
        
        print(f"✓ Exported normalization table to {output_file}")


def demo_normalizer():
    """Demonstrate the normalizer functionality"""
    print("=" * 70)
    print("NHL PLAYER NAME NORMALIZER - DEMO")
    print("=" * 70)
    
    # Initialize normalizer
    normalizer = NHLPlayerNormalizer()
    
    # Demo 1: Normalize by exact name
    print("\n1. EXACT NAME MATCH:")
    print("-" * 70)
    test_names = ["Auston Matthews", "Connor McDavid", "Sidney Crosby"]
    for name in test_names:
        result = normalizer.normalize_by_name(name)
        if result:
            print(f"  Input: '{name}'")
            print(f"  → NHL ID: {result['normalized_nhl_id']}")
            print(f"  → Name: {result['normalized_name']}")
            print(f"  → Team: {result['player_data']['team_abbrev']}")
            print(f"  → Confidence: {result['confidence']:.2%}\n")
    
    # Demo 2: Fuzzy name matching
    print("2. FUZZY NAME MATCHING:")
    print("-" * 70)
    fuzzy_names = ["Auston Mathews", "Conor McDavid", "Sid Crosby"]
    for name in fuzzy_names:
        result = normalizer.normalize_by_name(name, threshold=0.75)
        if result:
            print(f"  Input: '{name}' (typo)")
            print(f"  → Matched: {result['normalized_name']}")
            print(f"  → NHL ID: {result['normalized_nhl_id']}")
            print(f"  → Confidence: {result['confidence']:.2%}\n")
    
    # Demo 3: Search functionality
    print("3. PLAYER SEARCH:")
    print("-" * 70)
    search_results = normalizer.search_players("Matthews", limit=5)
    print(f"  Search query: 'Matthews'")
    print(f"  Found {len(search_results)} results:\n")
    for i, player in enumerate(search_results, 1):
        print(f"    {i}. {player['name']} ({player['team']}) - ID: {player['nhl_id']}")
    
    # Demo 4: Export normalization table
    print(f"\n4. EXPORT NORMALIZATION TABLE:")
    print("-" * 70)
    normalizer.export_normalization_table()
    
    print("\n" + "=" * 70)
    print("DEMO COMPLETE")
    print("=" * 70)


if __name__ == "__main__":
    demo_normalizer()