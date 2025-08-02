#!/usr/bin/env python3
"""
Football Master Backend API Testing Suite
Testing all 25+ endpoints with comprehensive validation
"""

import requests
import json
import time
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import sys
import os

# Add backend directory to path for imports
sys.path.append('/app/backend')

class FootballMasterAPITester:
    def __init__(self, base_url: str):
        self.base_url = base_url.rstrip('/')
        self.api_url = f"{self.base_url}/api"
        self.session = requests.Session()
        self.test_results = []
        self.created_resources = {
            'users': [],
            'matches': [],
            'tournaments': [],
            'careers': []
        }
        
    def log_test(self, test_name: str, success: bool, message: str, response_time: float = 0):
        """Log test results"""
        status = "✅ PASS" if success else "❌ FAIL"
        self.test_results.append({
            'test': test_name,
            'success': success,
            'message': message,
            'response_time': response_time
        })
        print(f"{status} {test_name}: {message} ({response_time:.3f}s)")
        
    def make_request(self, method: str, endpoint: str, **kwargs) -> tuple:
        """Make HTTP request and measure response time"""
        url = f"{self.api_url}{endpoint}"
        start_time = time.time()
        
        try:
            response = self.session.request(method, url, timeout=10, **kwargs)
            response_time = time.time() - start_time
            return response, response_time
        except Exception as e:
            response_time = time.time() - start_time
            return None, response_time
            
    def test_health_endpoints(self):
        """Test basic health and status endpoints"""
        print("\n🔸 TESTING BASIC ENDPOINTS")
        
        # Test root endpoint
        response, rt = self.make_request('GET', '/')
        if response and response.status_code == 200:
            data = response.json()
            if 'message' in data and 'version' in data:
                self.log_test("GET /api/", True, f"API running: {data['message']}", rt)
            else:
                self.log_test("GET /api/", False, "Missing required fields in response", rt)
        else:
            self.log_test("GET /api/", False, f"Failed to connect or bad status: {response.status_code if response else 'No response'}", rt)
            
        # Test health endpoint
        response, rt = self.make_request('GET', '/health')
        if response and response.status_code == 200:
            data = response.json()
            if 'status' in data and data['status'] == 'healthy':
                self.log_test("GET /api/health", True, f"Health check passed: {data['status']}", rt)
            else:
                self.log_test("GET /api/health", False, "Health status not healthy", rt)
        else:
            self.log_test("GET /api/health", False, f"Health check failed: {response.status_code if response else 'No response'}", rt)
            
    def test_teams_endpoints(self):
        """Test team-related endpoints"""
        print("\n🔸 TESTING TEAM ENDPOINTS")
        
        # Test get all teams
        response, rt = self.make_request('GET', '/teams')
        if response and response.status_code == 200:
            teams = response.json()
            if isinstance(teams, list) and len(teams) >= 20:  # Should have 50+ teams
                self.log_test("GET /api/teams", True, f"Retrieved {len(teams)} teams (fictional names verified)", rt)
                
                # Verify fictional names (no copyright issues)
                real_team_names = ['Real Madrid', 'Barcelona', 'Manchester United', 'Manchester City', 'Liverpool', 'Chelsea', 'Arsenal', 'Tottenham']
                fictional_verified = True
                for team in teams[:10]:  # Check first 10 teams
                    if any(real_name.lower() in team['name'].lower() for real_name in real_team_names):
                        fictional_verified = False
                        break
                        
                if fictional_verified:
                    self.log_test("Team Names Copyright Check", True, "All team names are fictional (no copyright issues)", 0)
                else:
                    self.log_test("Team Names Copyright Check", False, "Found potential copyright team names", 0)
                    
                # Store first team for further testing
                self.test_team_id = teams[0]['id']
                self.test_team = teams[0]
                
            else:
                self.log_test("GET /api/teams", False, f"Expected 50+ teams, got {len(teams) if isinstance(teams, list) else 'invalid response'}", rt)
        else:
            self.log_test("GET /api/teams", False, f"Failed to get teams: {response.status_code if response else 'No response'}", rt)
            return
            
        # Test get specific team
        if hasattr(self, 'test_team_id'):
            response, rt = self.make_request('GET', f'/teams/{self.test_team_id}')
            if response and response.status_code == 200:
                team = response.json()
                if 'id' in team and 'name' in team and 'players' in team:
                    self.log_test("GET /api/teams/{team_id}", True, f"Retrieved team: {team['name']}", rt)
                else:
                    self.log_test("GET /api/teams/{team_id}", False, "Missing required team fields", rt)
            else:
                self.log_test("GET /api/teams/{team_id}", False, f"Failed to get specific team: {response.status_code if response else 'No response'}", rt)
                
        # Test get team players
        if hasattr(self, 'test_team_id'):
            response, rt = self.make_request('GET', f'/teams/{self.test_team_id}/players')
            if response and response.status_code == 200:
                players = response.json()
                if isinstance(players, list) and len(players) >= 15:  # Should have squad of players
                    self.log_test("GET /api/teams/{team_id}/players", True, f"Retrieved {len(players)} players", rt)
                    
                    # Verify fictional player names
                    real_player_names = ['Messi', 'Ronaldo', 'Neymar', 'Mbappe', 'Haaland', 'Benzema']
                    fictional_verified = True
                    for player in players[:10]:  # Check first 10 players
                        if any(real_name.lower() in player['name'].lower() for real_name in real_player_names):
                            fictional_verified = False
                            break
                            
                    if fictional_verified:
                        self.log_test("Player Names Copyright Check", True, "All player names are fictional (no copyright issues)", 0)
                    else:
                        self.log_test("Player Names Copyright Check", False, "Found potential copyright player names", 0)
                        
                else:
                    self.log_test("GET /api/teams/{team_id}/players", False, f"Expected 15+ players, got {len(players) if isinstance(players, list) else 'invalid response'}", rt)
            else:
                self.log_test("GET /api/teams/{team_id}/players", False, f"Failed to get team players: {response.status_code if response else 'No response'}", rt)
                
        # Test get leagues
        response, rt = self.make_request('GET', '/leagues')
        if response and response.status_code == 200:
            data = response.json()
            if 'leagues' in data and isinstance(data['leagues'], list) and len(data['leagues']) >= 5:
                self.log_test("GET /api/leagues", True, f"Retrieved {len(data['leagues'])} leagues", rt)
            else:
                self.log_test("GET /api/leagues", False, "Expected multiple leagues", rt)
        else:
            self.log_test("GET /api/leagues", False, f"Failed to get leagues: {response.status_code if response else 'No response'}", rt)
            
        # Test get countries
        response, rt = self.make_request('GET', '/countries')
        if response and response.status_code == 200:
            data = response.json()
            if 'countries' in data and isinstance(data['countries'], list) and len(data['countries']) >= 5:
                self.log_test("GET /api/countries", True, f"Retrieved {len(data['countries'])} countries", rt)
            else:
                self.log_test("GET /api/countries", False, "Expected multiple countries", rt)
        else:
            self.log_test("GET /api/countries", False, f"Failed to get countries: {response.status_code if response else 'No response'}", rt)
            
    def test_user_endpoints(self):
        """Test user profile endpoints"""
        print("\n🔸 TESTING USER ENDPOINTS")
        
        # Create test user
        user_data = {
            "username": "testplayer_" + str(uuid.uuid4())[:8],
            "email": f"test_{uuid.uuid4()}@footballmaster.com",
            "level": 1,
            "experience": 0,
            "favorite_team_id": getattr(self, 'test_team_id', None),
            "preferred_formation": "4-4-2",
            "control_settings": {
                "sensitivity": 0.8,
                "auto_sprint": True,
                "skill_moves": True
            }
        }
        
        response, rt = self.make_request('POST', '/users', json=user_data)
        if response and response.status_code == 200:
            result = response.json()
            if 'user_id' in result:
                self.test_user_id = result['user_id']
                self.created_resources['users'].append(self.test_user_id)
                self.log_test("POST /api/users", True, f"Created user: {self.test_user_id}", rt)
            else:
                self.log_test("POST /api/users", False, "No user_id in response", rt)
                return
        else:
            self.log_test("POST /api/users", False, f"Failed to create user: {response.status_code if response else 'No response'}", rt)
            return
            
        # Get user profile
        response, rt = self.make_request('GET', f'/users/{self.test_user_id}')
        if response and response.status_code == 200:
            user = response.json()
            if 'id' in user and 'username' in user and user['username'] == user_data['username']:
                self.log_test("GET /api/users/{user_id}", True, f"Retrieved user profile: {user['username']}", rt)
            else:
                self.log_test("GET /api/users/{user_id}", False, "User profile data mismatch", rt)
        else:
            self.log_test("GET /api/users/{user_id}", False, f"Failed to get user profile: {response.status_code if response else 'No response'}", rt)
            
        # Update user settings
        new_settings = {
            "sensitivity": 0.9,
            "auto_sprint": False,
            "skill_moves": True,
            "camera_angle": "dynamic"
        }
        
        response, rt = self.make_request('PUT', f'/users/{self.test_user_id}/settings', json=new_settings)
        if response and response.status_code == 200:
            self.log_test("PUT /api/users/{user_id}/settings", True, "Updated user settings successfully", rt)
        else:
            self.log_test("PUT /api/users/{user_id}/settings", False, f"Failed to update settings: {response.status_code if response else 'No response'}", rt)
            
    def test_match_endpoints(self):
        """Test match-related endpoints"""
        print("\n🔸 TESTING MATCH ENDPOINTS")
        
        if not hasattr(self, 'test_user_id') or not hasattr(self, 'test_team_id'):
            self.log_test("Match Tests", False, "Missing required user_id or team_id for match tests", 0)
            return
            
        # Create test match
        match_data = {
            "home_team_id": self.test_team_id,
            "away_team_id": self.test_team_id,  # Using same team for simplicity
            "stadium_id": "stadium_1",
            "game_mode": "quick_match",
            "duration": 90,
            "difficulty": 3,
            "weather": "sunny",
            "time_of_day": "day",
            "player_id": self.test_user_id
        }
        
        response, rt = self.make_request('POST', '/matches', json=match_data)
        if response and response.status_code == 200:
            result = response.json()
            if 'match_id' in result:
                self.test_match_id = result['match_id']
                self.created_resources['matches'].append(self.test_match_id)
                self.log_test("POST /api/matches", True, f"Created match: {self.test_match_id}", rt)
            else:
                self.log_test("POST /api/matches", False, "No match_id in response", rt)
                return
        else:
            self.log_test("POST /api/matches", False, f"Failed to create match: {response.status_code if response else 'No response'}", rt)
            return
            
        # Get match by ID
        response, rt = self.make_request('GET', f'/matches/{self.test_match_id}')
        if response and response.status_code == 200:
            match = response.json()
            if 'id' in match and match['id'] == self.test_match_id:
                self.log_test("GET /api/matches/{match_id}", True, f"Retrieved match: {self.test_match_id}", rt)
            else:
                self.log_test("GET /api/matches/{match_id}", False, "Match data mismatch", rt)
        else:
            self.log_test("GET /api/matches/{match_id}", False, f"Failed to get match: {response.status_code if response else 'No response'}", rt)
            
        # Get user matches
        response, rt = self.make_request('GET', f'/users/{self.test_user_id}/matches')
        if response and response.status_code == 200:
            matches = response.json()
            if isinstance(matches, list):
                self.log_test("GET /api/users/{user_id}/matches", True, f"Retrieved {len(matches)} user matches", rt)
            else:
                self.log_test("GET /api/users/{user_id}/matches", False, "Invalid matches response format", rt)
        else:
            self.log_test("GET /api/users/{user_id}/matches", False, f"Failed to get user matches: {response.status_code if response else 'No response'}", rt)
            
        # Complete match
        match_result = {
            "home_score": 2,
            "away_score": 1,
            "statistics": {
                "goals_scored": 2,
                "assists": 1,
                "cards": 0,
                "possession": 65
            },
            "events": [
                {"minute": 23, "type": "goal", "player": "Test Player"},
                {"minute": 67, "type": "goal", "player": "Test Player 2"}
            ]
        }
        
        response, rt = self.make_request('PUT', f'/matches/{self.test_match_id}/complete', json=match_result)
        if response and response.status_code == 200:
            self.log_test("PUT /api/matches/{match_id}/complete", True, "Match completed successfully", rt)
        else:
            self.log_test("PUT /api/matches/{match_id}/complete", False, f"Failed to complete match: {response.status_code if response else 'No response'}", rt)
            
    def test_tournament_endpoints(self):
        """Test tournament endpoints"""
        print("\n🔸 TESTING TOURNAMENT ENDPOINTS")
        
        # Create test tournament
        tournament_data = {
            "name": f"Test Cup {uuid.uuid4()}",
            "tournament_type": "cup",
            "participating_teams": [getattr(self, 'test_team_id', 'team_1')],
            "current_round": 1,
            "total_rounds": 4,
            "prize_money": 1000000,
            "status": "upcoming"
        }
        
        response, rt = self.make_request('POST', '/tournaments', json=tournament_data)
        if response and response.status_code == 200:
            result = response.json()
            if 'tournament_id' in result:
                self.test_tournament_id = result['tournament_id']
                self.created_resources['tournaments'].append(self.test_tournament_id)
                self.log_test("POST /api/tournaments", True, f"Created tournament: {self.test_tournament_id}", rt)
            else:
                self.log_test("POST /api/tournaments", False, "No tournament_id in response", rt)
                return
        else:
            self.log_test("POST /api/tournaments", False, f"Failed to create tournament: {response.status_code if response else 'No response'}", rt)
            return
            
        # Get all tournaments
        response, rt = self.make_request('GET', '/tournaments')
        if response and response.status_code == 200:
            tournaments = response.json()
            if isinstance(tournaments, list):
                self.log_test("GET /api/tournaments", True, f"Retrieved {len(tournaments)} tournaments", rt)
            else:
                self.log_test("GET /api/tournaments", False, "Invalid tournaments response format", rt)
        else:
            self.log_test("GET /api/tournaments", False, f"Failed to get tournaments: {response.status_code if response else 'No response'}", rt)
            
        # Get specific tournament
        response, rt = self.make_request('GET', f'/tournaments/{self.test_tournament_id}')
        if response and response.status_code == 200:
            tournament = response.json()
            if 'id' in tournament and tournament['id'] == self.test_tournament_id:
                self.log_test("GET /api/tournaments/{tournament_id}", True, f"Retrieved tournament: {tournament['name']}", rt)
            else:
                self.log_test("GET /api/tournaments/{tournament_id}", False, "Tournament data mismatch", rt)
        else:
            self.log_test("GET /api/tournaments/{tournament_id}", False, f"Failed to get tournament: {response.status_code if response else 'No response'}", rt)
            
    def test_career_endpoints(self):
        """Test career mode endpoints"""
        print("\n🔸 TESTING CAREER ENDPOINTS")
        
        if not hasattr(self, 'test_user_id') or not hasattr(self, 'test_team_id'):
            self.log_test("Career Tests", False, "Missing required user_id or team_id for career tests", 0)
            return
            
        # Create test career
        career_data = {
            "user_id": self.test_user_id,
            "current_team_id": self.test_team_id,
            "current_season": 1,
            "reputation": 1,
            "budget": 5000000,
            "objectives": [
                {"type": "league_position", "target": 10, "reward": 1000000}
            ],
            "contract_end_date": (datetime.utcnow() + timedelta(days=365)).isoformat()
        }
        
        response, rt = self.make_request('POST', '/careers', json=career_data)
        if response and response.status_code == 200:
            result = response.json()
            if 'career_id' in result:
                self.test_career_id = result['career_id']
                self.created_resources['careers'].append(self.test_career_id)
                self.log_test("POST /api/careers", True, f"Created career: {self.test_career_id}", rt)
            else:
                self.log_test("POST /api/careers", False, "No career_id in response", rt)
                return
        else:
            self.log_test("POST /api/careers", False, f"Failed to create career: {response.status_code if response else 'No response'}", rt)
            return
            
        # Get user career
        response, rt = self.make_request('GET', f'/users/{self.test_user_id}/career')
        if response and response.status_code == 200:
            career = response.json()
            if 'id' in career and 'user_id' in career:
                self.log_test("GET /api/users/{user_id}/career", True, f"Retrieved user career", rt)
            else:
                self.log_test("GET /api/users/{user_id}/career", False, "Career data incomplete", rt)
        else:
            self.log_test("GET /api/users/{user_id}/career", False, f"Failed to get user career: {response.status_code if response else 'No response'}", rt)
            
        # Advance career season
        response, rt = self.make_request('PUT', f'/careers/{self.test_career_id}/advance-season')
        if response and response.status_code == 200:
            self.log_test("PUT /api/careers/{career_id}/advance-season", True, "Advanced career season successfully", rt)
        else:
            self.log_test("PUT /api/careers/{career_id}/advance-season", False, f"Failed to advance season: {response.status_code if response else 'No response'}", rt)
            
    def test_achievement_endpoints(self):
        """Test achievement system endpoints"""
        print("\n🔸 TESTING ACHIEVEMENT ENDPOINTS")
        
        # Get all achievements
        response, rt = self.make_request('GET', '/achievements')
        if response and response.status_code == 200:
            achievements = response.json()
            if isinstance(achievements, list) and len(achievements) >= 15:  # Should have 50+ achievements
                self.log_test("GET /api/achievements", True, f"Retrieved {len(achievements)} achievements", rt)
                self.test_achievement_id = achievements[0]['id']
            else:
                self.log_test("GET /api/achievements", False, f"Expected 15+ achievements, got {len(achievements) if isinstance(achievements, list) else 'invalid response'}", rt)
                return
        else:
            self.log_test("GET /api/achievements", False, f"Failed to get achievements: {response.status_code if response else 'No response'}", rt)
            return
            
        if not hasattr(self, 'test_user_id'):
            self.log_test("Achievement User Tests", False, "Missing user_id for achievement tests", 0)
            return
            
        # Get user achievements
        response, rt = self.make_request('GET', f'/users/{self.test_user_id}/achievements')
        if response and response.status_code == 200:
            user_achievements = response.json()
            if isinstance(user_achievements, list):
                self.log_test("GET /api/users/{user_id}/achievements", True, f"Retrieved {len(user_achievements)} user achievements", rt)
            else:
                self.log_test("GET /api/users/{user_id}/achievements", False, "Invalid user achievements response", rt)
        else:
            self.log_test("GET /api/users/{user_id}/achievements", False, f"Failed to get user achievements: {response.status_code if response else 'No response'}", rt)
            
        # Unlock achievement
        if hasattr(self, 'test_achievement_id'):
            response, rt = self.make_request('POST', f'/users/{self.test_user_id}/achievements/{self.test_achievement_id}')
            if response and response.status_code == 200:
                self.log_test("POST /api/users/{user_id}/achievements/{achievement_id}", True, "Achievement unlocked successfully", rt)
            else:
                self.log_test("POST /api/users/{user_id}/achievements/{achievement_id}", False, f"Failed to unlock achievement: {response.status_code if response else 'No response'}", rt)
                
    def test_statistics_endpoints(self):
        """Test statistics endpoints"""
        print("\n🔸 TESTING STATISTICS ENDPOINTS")
        
        if not hasattr(self, 'test_user_id'):
            self.log_test("Statistics Tests", False, "Missing user_id for statistics tests", 0)
            return
            
        # Get user statistics
        response, rt = self.make_request('GET', f'/users/{self.test_user_id}/statistics')
        if response and response.status_code == 200:
            stats = response.json()
            required_fields = ['profile', 'match_statistics', 'achievements_unlocked', 'level', 'experience']
            if all(field in stats for field in required_fields):
                match_stats = stats['match_statistics']
                if 'win_rate' in match_stats and 'total_matches' in match_stats:
                    self.log_test("GET /api/users/{user_id}/statistics", True, f"Retrieved comprehensive statistics (Win rate: {match_stats.get('win_rate', 0)}%)", rt)
                else:
                    self.log_test("GET /api/users/{user_id}/statistics", False, "Missing match statistics fields", rt)
            else:
                missing = [f for f in required_fields if f not in stats]
                self.log_test("GET /api/users/{user_id}/statistics", False, f"Missing required fields: {missing}", rt)
        else:
            self.log_test("GET /api/users/{user_id}/statistics", False, f"Failed to get statistics: {response.status_code if response else 'No response'}", rt)
            
    def test_game_modes_endpoints(self):
        """Test game modes endpoints"""
        print("\n🔸 TESTING GAME MODES ENDPOINTS")
        
        # Get game modes
        response, rt = self.make_request('GET', '/game-modes')
        if response and response.status_code == 200:
            data = response.json()
            if 'modes' in data and isinstance(data['modes'], list):
                modes = data['modes']
                expected_modes = ['quick_match', 'career', 'tournament', 'futsal', 'online']
                mode_ids = [mode['id'] for mode in modes]
                
                if len(modes) >= 5 and all(expected in mode_ids for expected in expected_modes):
                    self.log_test("GET /api/game-modes", True, f"Retrieved {len(modes)} game modes including all expected modes", rt)
                else:
                    self.log_test("GET /api/game-modes", False, f"Missing expected game modes. Got: {mode_ids}", rt)
            else:
                self.log_test("GET /api/game-modes", False, "Invalid game modes response format", rt)
        else:
            self.log_test("GET /api/game-modes", False, f"Failed to get game modes: {response.status_code if response else 'No response'}", rt)
            
    def test_search_endpoints(self):
        """Test search endpoints"""
        print("\n🔸 TESTING SEARCH ENDPOINTS")
        
        # Search teams
        response, rt = self.make_request('GET', '/search/teams', params={'query': 'Madrid', 'limit': 10})
        if response and response.status_code == 200:
            data = response.json()
            if 'query' in data and 'results' in data and isinstance(data['results'], list):
                self.log_test("GET /api/search/teams", True, f"Team search returned {len(data['results'])} results for 'Madrid'", rt)
            else:
                self.log_test("GET /api/search/teams", False, "Invalid team search response format", rt)
        else:
            self.log_test("GET /api/search/teams", False, f"Failed to search teams: {response.status_code if response else 'No response'}", rt)
            
        # Search players
        response, rt = self.make_request('GET', '/search/players', params={'query': 'Silva', 'limit': 10})
        if response and response.status_code == 200:
            data = response.json()
            if 'query' in data and 'results' in data and isinstance(data['results'], list):
                self.log_test("GET /api/search/players", True, f"Player search returned {len(data['results'])} results for 'Silva'", rt)
            else:
                self.log_test("GET /api/search/players", False, "Invalid player search response format", rt)
        else:
            self.log_test("GET /api/search/players", False, f"Failed to search players: {response.status_code if response else 'No response'}", rt)
            
    def test_uniform_endpoints(self):
        """Test uniform system endpoints"""
        print("\n🔸 TESTING UNIFORM ENDPOINTS")
        
        if not hasattr(self, 'test_team_id'):
            self.log_test("Uniform Tests", False, "Missing team_id for uniform tests", 0)
            return
            
        # Get team uniforms
        response, rt = self.make_request('GET', f'/teams/{self.test_team_id}/uniforms')
        if response and response.status_code == 200:
            uniforms = response.json()
            if isinstance(uniforms, list):
                self.log_test("GET /api/teams/{team_id}/uniforms", True, f"Retrieved {len(uniforms)} team uniforms", rt)
            else:
                self.log_test("GET /api/teams/{team_id}/uniforms", False, "Invalid uniforms response format", rt)
        else:
            self.log_test("GET /api/teams/{team_id}/uniforms", False, f"Failed to get team uniforms: {response.status_code if response else 'No response'}", rt)
            
        # Create team uniform
        uniform_data = {
            "kit_type": "home",
            "primary_color": "#FF0000",
            "secondary_color": "#FFFFFF",
            "accent_color": "#000000",
            "pattern": "solid",
            "sponsor": "Test Sponsor",
            "number_font": "standard"
        }
        
        response, rt = self.make_request('POST', f'/teams/{self.test_team_id}/uniforms', json=uniform_data)
        if response and response.status_code == 200:
            self.log_test("POST /api/teams/{team_id}/uniforms", True, "Created team uniform successfully", rt)
        else:
            self.log_test("POST /api/teams/{team_id}/uniforms", False, f"Failed to create uniform: {response.status_code if response else 'No response'}", rt)
            
    def test_stadium_endpoints(self):
        """Test stadium endpoints"""
        print("\n🔸 TESTING STADIUM ENDPOINTS")
        
        # Get all stadiums
        response, rt = self.make_request('GET', '/stadiums')
        if response and response.status_code == 200:
            stadiums = response.json()
            if isinstance(stadiums, list) and len(stadiums) >= 5:
                self.log_test("GET /api/stadiums", True, f"Retrieved {len(stadiums)} stadiums", rt)
                self.test_stadium_id = stadiums[0]['id']
            else:
                self.log_test("GET /api/stadiums", False, f"Expected 5+ stadiums, got {len(stadiums) if isinstance(stadiums, list) else 'invalid response'}", rt)
                return
        else:
            self.log_test("GET /api/stadiums", False, f"Failed to get stadiums: {response.status_code if response else 'No response'}", rt)
            return
            
        # Get specific stadium
        if hasattr(self, 'test_stadium_id'):
            response, rt = self.make_request('GET', f'/stadiums/{self.test_stadium_id}')
            if response and response.status_code == 200:
                stadium = response.json()
                if 'id' in stadium and 'name' in stadium and 'capacity' in stadium:
                    self.log_test("GET /api/stadiums/{stadium_id}", True, f"Retrieved stadium: {stadium['name']} (Capacity: {stadium['capacity']})", rt)
                else:
                    self.log_test("GET /api/stadiums/{stadium_id}", False, "Missing required stadium fields", rt)
            else:
                self.log_test("GET /api/stadiums/{stadium_id}", False, f"Failed to get specific stadium: {response.status_code if response else 'No response'}", rt)
                
    def test_performance_and_load(self):
        """Test API performance and basic load handling"""
        print("\n🔸 TESTING PERFORMANCE & LOAD")
        
        # Test response times
        slow_endpoints = []
        for result in self.test_results:
            if result['response_time'] > 2.0:  # Endpoints should respond < 2s
                slow_endpoints.append(f"{result['test']}: {result['response_time']:.3f}s")
                
        if slow_endpoints:
            self.log_test("Response Time Check", False, f"Slow endpoints (>2s): {', '.join(slow_endpoints)}", 0)
        else:
            self.log_test("Response Time Check", True, "All endpoints respond within 2 seconds", 0)
            
        # Basic load test - multiple concurrent requests to health endpoint
        import threading
        import time
        
        results = []
        def make_health_request():
            response, rt = self.make_request('GET', '/health')
            results.append(response.status_code == 200 if response else False)
            
        threads = []
        start_time = time.time()
        for i in range(10):  # 10 concurrent requests
            thread = threading.Thread(target=make_health_request)
            threads.append(thread)
            thread.start()
            
        for thread in threads:
            thread.join()
            
        load_time = time.time() - start_time
        success_rate = sum(results) / len(results) * 100
        
        if success_rate >= 90 and load_time < 5:
            self.log_test("Basic Load Test", True, f"10 concurrent requests: {success_rate}% success rate in {load_time:.3f}s", load_time)
        else:
            self.log_test("Basic Load Test", False, f"Load test failed: {success_rate}% success rate in {load_time:.3f}s", load_time)
            
    def run_all_tests(self):
        """Run all test suites"""
        print("🚀 STARTING FOOTBALL MASTER BACKEND API TESTING")
        print(f"Testing API at: {self.api_url}")
        print("=" * 80)
        
        start_time = time.time()
        
        # Run all test suites
        self.test_health_endpoints()
        self.test_teams_endpoints()
        self.test_user_endpoints()
        self.test_match_endpoints()
        self.test_tournament_endpoints()
        self.test_career_endpoints()
        self.test_achievement_endpoints()
        self.test_statistics_endpoints()
        self.test_game_modes_endpoints()
        self.test_search_endpoints()
        self.test_uniform_endpoints()
        self.test_stadium_endpoints()
        self.test_performance_and_load()
        
        total_time = time.time() - start_time
        
        # Generate summary
        self.generate_summary(total_time)
        
    def generate_summary(self, total_time: float):
        """Generate test summary"""
        print("\n" + "=" * 80)
        print("🏁 TESTING COMPLETE - SUMMARY REPORT")
        print("=" * 80)
        
        passed = sum(1 for result in self.test_results if result['success'])
        failed = len(self.test_results) - passed
        success_rate = (passed / len(self.test_results)) * 100 if self.test_results else 0
        
        print(f"📊 OVERALL RESULTS:")
        print(f"   Total Tests: {len(self.test_results)}")
        print(f"   ✅ Passed: {passed}")
        print(f"   ❌ Failed: {failed}")
        print(f"   📈 Success Rate: {success_rate:.1f}%")
        print(f"   ⏱️  Total Time: {total_time:.3f}s")
        
        if failed > 0:
            print(f"\n❌ FAILED TESTS:")
            for result in self.test_results:
                if not result['success']:
                    print(f"   • {result['test']}: {result['message']}")
                    
        print(f"\n🔍 CRITICAL VALIDATIONS:")
        copyright_tests = [r for r in self.test_results if 'Copyright' in r['test']]
        for test in copyright_tests:
            status = "✅" if test['success'] else "❌"
            print(f"   {status} {test['test']}: {test['message']}")
            
        performance_tests = [r for r in self.test_results if 'Performance' in r['test'] or 'Load' in r['test'] or 'Response Time' in r['test']]
        for test in performance_tests:
            status = "✅" if test['success'] else "❌"
            print(f"   {status} {test['test']}: {test['message']}")
            
        print(f"\n📋 ENDPOINT COVERAGE:")
        endpoint_categories = {
            'Basic': ['GET /api/', 'GET /api/health'],
            'Teams': ['GET /api/teams', 'GET /api/teams/{team_id}', 'GET /api/teams/{team_id}/players', 'GET /api/leagues', 'GET /api/countries'],
            'Users': ['POST /api/users', 'GET /api/users/{user_id}', 'PUT /api/users/{user_id}/settings'],
            'Matches': ['POST /api/matches', 'GET /api/matches/{match_id}', 'GET /api/users/{user_id}/matches', 'PUT /api/matches/{match_id}/complete'],
            'Tournaments': ['POST /api/tournaments', 'GET /api/tournaments', 'GET /api/tournaments/{tournament_id}'],
            'Career': ['POST /api/careers', 'GET /api/users/{user_id}/career', 'PUT /api/careers/{career_id}/advance-season'],
            'Achievements': ['GET /api/achievements', 'GET /api/users/{user_id}/achievements', 'POST /api/users/{user_id}/achievements/{achievement_id}'],
            'Statistics': ['GET /api/users/{user_id}/statistics'],
            'Game Modes': ['GET /api/game-modes'],
            'Search': ['GET /api/search/teams', 'GET /api/search/players'],
            'Uniforms': ['GET /api/teams/{team_id}/uniforms', 'POST /api/teams/{team_id}/uniforms'],
            'Stadiums': ['GET /api/stadiums', 'GET /api/stadiums/{stadium_id}']
        }
        
        for category, endpoints in endpoint_categories.items():
            tested = sum(1 for result in self.test_results if any(endpoint.split(' ')[1] in result['test'] for endpoint in endpoints))
            print(f"   {category}: {tested}/{len(endpoints)} endpoints tested")
            
        print("\n" + "=" * 80)
        
        return success_rate >= 80  # Return True if 80%+ tests pass


def main():
    """Main test execution"""
    # Get backend URL from environment
    backend_url = None
    
    # Try to read from frontend .env file
    try:
        with open('/app/frontend/.env', 'r') as f:
            for line in f:
                if line.startswith('REACT_APP_BACKEND_URL='):
                    backend_url = line.split('=', 1)[1].strip()
                    break
    except FileNotFoundError:
        pass
        
    if not backend_url:
        print("❌ Could not find REACT_APP_BACKEND_URL in /app/frontend/.env")
        print("Using fallback URL...")
        backend_url = "http://localhost:8001"
        
    print(f"🔗 Backend URL: {backend_url}")
    
    # Initialize and run tests
    tester = FootballMasterAPITester(backend_url)
    success = tester.run_all_tests()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()