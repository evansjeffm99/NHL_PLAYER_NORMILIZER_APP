import requests
import json
import csv
from typing import List, Dict

def fetch_nhl_standings():
    """Fetch NHL standings data from the API"""
    url = "https://api-web.nhle.com/v1/standings/now"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return None

def extract_team_data(standings_data) -> List[Dict]:
    """Extract team information from standings data"""
    teams = []
    seen_teams = set()
    
    if not standings_data:
        return teams
    
    # The standings data contains multiple arrays (by conference/division)
    if 'standings' in standings_data:
        for standing in standings_data['standings']:
            team_abbrev = standing.get('teamAbbrev', {}).get('default', '')
            team_name = standing.get('teamName', {}).get('default', '')
            team_common_name = standing.get('teamCommonName', {}).get('default', '')
            team_logo = standing.get('teamLogo', '')
            
            # Create unique identifier to avoid duplicates
            team_id = team_abbrev
            
            if team_id and team_id not in seen_teams:
                teams.append({
                    'teamAbbrev': team_abbrev,
                    'teamName': team_name,
                    'teamCommonName': team_common_name,
                    'teamLogo': team_logo,
                    'conferenceName': standing.get('conferenceName', ''),
                    'divisionName': standing.get('divisionName', ''),
                    'placeName': standing.get('placeName', {}).get('default', ''),
                    'wins': standing.get('wins', 0),
                    'losses': standing.get('losses', 0),
                    'otLosses': standing.get('otLosses', 0),
                    'points': standing.get('points', 0),
                    'goalFor': standing.get('goalFor', 0),
                    'goalAgainst': standing.get('goalAgainst', 0),
                    'goalDifferential': standing.get('goalDifferential', 0)
                })
                seen_teams.add(team_id)
    
    return sorted(teams, key=lambda x: x['teamAbbrev'])

def save_to_json(teams: List[Dict], filename: str):
    """Save team data to JSON file"""
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(teams, f, indent=2, ensure_ascii=False)
    print(f"✓ Saved {len(teams)} teams to {filename}")

def save_to_csv(teams: List[Dict], filename: str):
    """Save team data to CSV file"""
    if not teams:
        print("No teams to save")
        return
    
    # Get all unique keys from all team dictionaries
    fieldnames = list(teams[0].keys())
    
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(teams)
    print(f"✓ Saved {len(teams)} teams to {filename}")

def main():
    print("Fetching NHL team data...")
    standings_data = fetch_nhl_standings()
    
    if not standings_data:
        print("Failed to fetch standings data")
        return
    
    print("Extracting team information...")
    teams = extract_team_data(standings_data)
    
    if not teams:
        print("No team data found")
        return
    
    print(f"Found {len(teams)} NHL teams")
    
    # Save to JSON
    save_to_json(teams, 'nhl_teams.json')
    
    # Save to CSV
    save_to_csv(teams, 'nhl_teams.csv')
    
    # Also save a simple version with just abbrev and name
    simple_teams = [{'teamAbbrev': t['teamAbbrev'], 'teamName': t['teamName']} for t in teams]
    save_to_json(simple_teams, 'nhl_team_codes.json')
    save_to_csv(simple_teams, 'nhl_team_codes_simple.csv')
    
    print("\n✓ All files created successfully!")
    print("\nTeam codes:")
    for team in teams:
        print(f"  {team['teamAbbrev']}: {team['teamName']}")

if __name__ == "__main__":
    main()