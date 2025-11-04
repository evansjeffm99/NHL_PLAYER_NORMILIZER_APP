import json
import csv
import time
from typing import Dict, Optional, List
from difflib import SequenceMatcher

# Import functions from PLAYER_INFO module
from PLAYER_INFO import (
    fetch_all_players,
    save_players_to_json,
    save_players_to_csv,
    save_simple_id_name_mapping
)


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
    
    # DEMO of normalizer
    demo_normalizer()

if __name__ == "__main__":
    main()