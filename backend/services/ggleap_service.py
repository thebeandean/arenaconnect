"""
Service layer for ggLeap API integration.

This module handles all communication with the ggLeap API,
including fetching machine statuses and user time information.
"""

import requests
from typing import List, Dict, Optional
from config import Config
from utils.logger import setup_logger

# Initialize logger for this service
logger = setup_logger('ggleap_service', 'logs/ggleap.log')


class GGLeapService:
    """
    Service class for interacting with ggLeap API.
    
    Handles authentication, request formatting, and response parsing
    for all ggLeap API endpoints.
    """
    
    def __init__(self):
        """
        Initialize ggLeap service with API credentials.
        
        ggLeap uses JWT authentication:
        1. Exchange API key for JWT token
        2. Use JWT token for all API calls
        """
        self.api_url = Config.GGLEAP_API_URL
        self.api_key = Config.GGLEAP_API_KEY
        self.jwt_token = None
        self.jwt_expiry = None
        
        # Get JWT token on initialization
        self._refresh_jwt_token()
        
        logger.info('ggLeap service initialized with JWT authentication')
        logger.debug(f'API URL: {self.api_url}')
    
    def _refresh_jwt_token(self):
        """
        Get a new JWT token from ggLeap API using the API key.
        
        The JWT token is used for all subsequent API calls.
        Tokens expire after some time and need to be refreshed.
        """
        logger.info('Refreshing JWT token from ggLeap')
        
        try:
            # Call the auth endpoint to get JWT
            auth_url = f'{self.api_url}/authorization/public-api/auth'
            auth_headers = {
                'Content-Type': 'application/json-patch+json'
            }
            auth_body = {
                'AuthToken': self.api_key
            }
            
            response = requests.post(
                auth_url,
                headers=auth_headers,
                json=auth_body,
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                self.jwt_token = data.get('Jwt')
                
                if self.jwt_token:
                    logger.info('Successfully obtained JWT token')
                    # Set up headers for API calls with JWT
                    self.headers = {
                        'Authorization': f'Bearer {self.jwt_token}',
                        'Content-Type': 'application/json',
                        'Accept': 'application/json'
                    }
                else:
                    logger.error('No JWT token in auth response')
                    self.headers = {}
            else:
                logger.error(f'Failed to get JWT token: {response.status_code} - {response.text}')
                self.headers = {}
                
        except Exception as e:
            logger.error(f'Exception while getting JWT token: {str(e)}')
            self.headers = {}
    
    def _make_request(self, endpoint: str, method: str = 'GET', data: Dict = None, retry_on_401: bool = True) -> Optional[Dict]:
        """
        Make HTTP request to ggLeap API with error handling.
        Automatically refreshes JWT token if it expires (401 error).
        
        Args:
            endpoint (str): API endpoint path
            method (str): HTTP method (GET, POST, etc.)
            data (Dict): Request payload for POST/PUT requests
            retry_on_401 (bool): Whether to retry once after refreshing token on 401
            
        Returns:
            Dict: Parsed JSON response or None on error
        """
        url = f"{self.api_url}/{endpoint}"
        
        try:
            logger.debug(f'Making {method} request to: {url}')
            
            response = requests.request(
                method=method,
                url=url,
                headers=self.headers,
                json=data,
                timeout=10
            )
            
            # If we get 401 Unauthorized and haven't retried yet, refresh token and retry
            if response.status_code == 401 and retry_on_401:
                logger.warning(f'Got 401 Unauthorized, refreshing JWT token and retrying...')
                self._refresh_jwt_token()
                # Retry the request once with new token (but don't retry again to avoid infinite loop)
                return self._make_request(endpoint, method, data, retry_on_401=False)
            
            response.raise_for_status()
            
            logger.debug(f'Request successful: {response.status_code}')
            return response.json()
            
        except requests.exceptions.Timeout:
            logger.error(f'Request timeout for endpoint: {endpoint}')
            return None
            
        except requests.exceptions.RequestException as e:
            logger.error(f'Request failed for endpoint {endpoint}: {str(e)}')
            return None
    
    def get_lounge_machines(self) -> List[Dict]:
        """
        Fetch all machines in the Lounge area from ggLeap API.
        
        Calls the real ggLeap API endpoint: GET /machines/get-all
        Filters for Lounge machines (IDs 1-10) and returns with fixed positions.
        
        Returns:
            List[Dict]: Array of machine objects with status information
        """
        logger.info('Fetching lounge machines from ggLeap API')
        
        # Define fixed positions for Lounge machines (from layout image)
        lounge_layout = {
            '1': {'x': 20, 'y': 20},   # Top row
            '2': {'x': 35, 'y': 20},
            '3': {'x': 50, 'y': 20},
            '4': {'x': 65, 'y': 20},
            '5': {'x': 85, 'y': 30},   # Right side
            '6': {'x': 85, 'y': 45},
            '7': {'x': 35, 'y': 70},   # Bottom row
            '8': {'x': 45, 'y': 70},
            '9': {'x': 55, 'y': 70},
            '10': {'x': 65, 'y': 70},
        }
        
        # Fetch all machines from ggLeap API
        try:
            response = self._make_request('machines/get-all')
            
            if not response or 'Machines' not in response:
                logger.error('Invalid response from machines/get-all endpoint')
                # Return default layout with no guests
                return [
                    {'id': machine_id, 'type': 'pc', 'x': pos['x'], 'y': pos['y'], 'hasGuest': False}
                    for machine_id, pos in lounge_layout.items()
                ]
            
            api_machines = response['Machines']
            logger.info(f'Fetched {len(api_machines)} total machines from ggLeap API')
            
            # Create a map of machine names to their HasGuest status
            machine_status = {}
            for machine in api_machines:
                name = machine.get('Name', '')
                has_guest = machine.get('HasGuest', False)
                
                # Also check State field as backup
                state = machine.get('State', '')
                if state in ['UserLoggedIn', 'UserLoggingIn']:
                    has_guest = True
                
                machine_status[name] = has_guest
            
            # Build result with fixed positions + real status
            machines = []
            for machine_id, pos in lounge_layout.items():
                # Try to find status by matching machine name
                # Based on actual ggLeap naming: LOUNGE-1, LOUNGE-2, etc.
                has_guest = False
                possible_names = [
                    f'LOUNGE-{machine_id}',    # Primary pattern: LOUNGE-1, LOUNGE-2
                    f'Lounge-{machine_id}',    # Alternative: Lounge-1
                    f'Lounge {machine_id}',    # Alternative: Lounge 1
                    f'PC{machine_id}',         # Fallback: PC1
                    machine_id,                # Fallback: 1
                ]
                
                matched_name = None
                for name in possible_names:
                    if name in machine_status:
                        has_guest = machine_status[name]
                        matched_name = name
                        logger.debug(f'Matched Lounge ID {machine_id} to ggLeap machine "{name}": hasGuest={has_guest}')
                        break
                
                if not matched_name:
                    logger.warning(f'No ggLeap match found for Lounge ID {machine_id}')

                
                machines.append({
                    'id': machine_id,
                    'type': 'pc',
                    'x': pos['x'],
                    'y': pos['y'],
                    'hasGuest': has_guest
                })
            
            # Add TV (static, no guest status)
            machines.append({'id': 'tv1', 'type': 'tv', 'x': 10, 'y': 50, 'hasGuest': False})
            
            logger.info(f'Retrieved {len(machines)} lounge machines with real status')
            return machines
            
        except Exception as e:
            logger.error(f'Error fetching lounge machines: {str(e)}')
            # Return default layout with no guests on error
            machines = [
                {'id': machine_id, 'type': 'pc', 'x': pos['x'], 'y': pos['y'], 'hasGuest': False}
                for machine_id, pos in lounge_layout.items()
            ]
            machines.append({'id': 'tv1', 'type': 'tv', 'x': 10, 'y': 50, 'hasGuest': False})
            return machines
    
    def get_arena_machines(self) -> List[Dict]:
        """
        Fetch all machines in the Arena area from ggLeap API.
        
        Calls the real ggLeap API endpoint: GET /machines/get-all
        Filters for Arena machines (IDs 11-48) and returns with fixed positions.
        
        Returns:
            List[Dict]: Array of machine objects with status information
        """
        logger.info('Fetching arena machines from ggLeap API')
        
        # Define fixed positions for Arena machines (from layout image)
        arena_layout = {}
        
        # Top row - 9 PCs (IDs 11-19)
        for i in range(9):
            arena_layout[str(11 + i)] = {'x': 10 + (i * 10), 'y': 10}
        
        # Left group - 4 PCs (IDs 20-23, 2x2 grid)
        left_positions = [(5, 25), (15, 25), (5, 35), (15, 35)]
        for idx, (x, y) in enumerate(left_positions):
            arena_layout[str(20 + idx)] = {'x': x, 'y': y}
        
        # Left-middle group - 2 PCs (IDs 24-25)
        arena_layout['24'] = {'x': 5, 'y': 50}
        arena_layout['25'] = {'x': 5, 'y': 58}
        
        # Center-left vertical group - 6 PCs (IDs 26-31)
        for i in range(6):
            arena_layout[str(26 + i)] = {'x': 20, 'y': 45 + (i * 8)}
        
        # Center top group - 12 PCs (IDs 32-43, 2 rows of 6)
        for row in range(2):
            for col in range(6):
                arena_layout[str(32 + row * 6 + col)] = {'x': 35 + (col * 8), 'y': 30 + (row * 8)}
        
        # Right group - 5 PCs (IDs 44-48)
        right_positions = [(72, 50), (82, 50), (82, 58), (90, 58), (95, 58)]
        for idx, (x, y) in enumerate(right_positions):
            arena_layout[str(44 + idx)] = {'x': x, 'y': y}
        
        # Fetch all machines from ggLeap API
        try:
            response = self._make_request('machines/get-all')
            
            if not response or 'Machines' not in response:
                logger.error('Invalid response from machines/get-all endpoint')
                # Return default layout with no guests
                machines = [
                    {'id': machine_id, 'type': 'pc', 'x': pos['x'], 'y': pos['y'], 'hasGuest': False}
                    for machine_id, pos in arena_layout.items()
                ]
                # Add TVs
                machines.extend([
                    {'id': 'tv2', 'type': 'tv', 'x': 30, 'y': 75, 'hasGuest': False},
                    {'id': 'tv3', 'type': 'tv', 'x': 40, 'y': 88, 'hasGuest': False},
                    {'id': 'tv4', 'type': 'tv', 'x': 50, 'y': 88, 'hasGuest': False},
                ])
                return machines
            
            api_machines = response['Machines']
            logger.info(f'Fetched {len(api_machines)} total machines from ggLeap API')
            
            # Create a map of machine names to their HasGuest status
            machine_status = {}
            for machine in api_machines:
                name = machine.get('Name', '')
                has_guest = machine.get('HasGuest', False)
                
                # Also check State field as backup
                state = machine.get('State', '')
                if state in ['UserLoggedIn', 'UserLoggingIn']:
                    has_guest = True
                
                machine_status[name] = has_guest
            
            # Filter for arena machines (exclude lounge, home support, VMs, etc.)
            arena_machine_names = sorted([
                name for name in machine_status.keys()
                if any(pattern in name.upper() for pattern in ['AURA', 'VARSITY', 'ARENA'])
                and 'LOUNGE' not in name.upper()
                and 'SUPPORT' not in name.upper()
                and 'VM' not in name.upper()
            ])
            
            logger.info(f'Found {len(arena_machine_names)} arena machines in ggLeap')
            logger.debug(f'Arena machines: {arena_machine_names[:10]}...')
            
            # Create mapping from frontend ID to ggLeap machine name
            # This maps frontend IDs (11-48) to ggLeap names (Aura-A-1, etc.) in alphabetical order
            id_to_name_map = {}
            for idx, name in enumerate(arena_machine_names):
                frontend_id = str(11 + idx)
                if frontend_id in arena_layout:
                    id_to_name_map[frontend_id] = name
            
            # Build result with fixed positions + real status
            machines = []
            for machine_id, pos in arena_layout.items():
                # Look up the ggLeap machine name for this frontend ID
                has_guest = False
                matched_name = id_to_name_map.get(machine_id)
                
                if matched_name and matched_name in machine_status:
                    has_guest = machine_status[matched_name]
                    logger.debug(f'Mapped Arena ID {machine_id} to ggLeap machine "{matched_name}": hasGuest={has_guest}')
                else:
                    logger.warning(f'No ggLeap match found for Arena ID {machine_id}')
                
                machines.append({
                    'id': machine_id,
                    'type': 'pc',
                    'x': pos['x'],
                    'y': pos['y'],
                    'hasGuest': has_guest
                })
            
            # Add TVs (static, no guest status)
            machines.extend([
                {'id': 'tv2', 'type': 'tv', 'x': 30, 'y': 75, 'hasGuest': False},
                {'id': 'tv3', 'type': 'tv', 'x': 40, 'y': 88, 'hasGuest': False},
                {'id': 'tv4', 'type': 'tv', 'x': 50, 'y': 88, 'hasGuest': False},
            ])
            
            logger.info(f'Retrieved {len(machines)} arena machines with real status')
            return machines
            
        except Exception as e:
            logger.error(f'Error fetching arena machines: {str(e)}')
            # Return default layout with no guests on error
            machines = [
                {'id': machine_id, 'type': 'pc', 'x': pos['x'], 'y': pos['y'], 'hasGuest': False}
                for machine_id, pos in arena_layout.items()
            ]
            machines.extend([
                {'id': 'tv2', 'type': 'tv', 'x': 30, 'y': 75, 'hasGuest': False},
                {'id': 'tv3', 'type': 'tv', 'x': 40, 'y': 88, 'hasGuest': False},
                {'id': 'tv4', 'type': 'tv', 'x': 50, 'y': 88, 'hasGuest': False},
            ])
            return machines
    
    def get_user_time(self, user_id: str) -> Optional[Dict]:
        """
        Look up remaining time for a user by their ID.
        
        Queries the ggLeap API /users/user-details endpoint with JWT authentication
        and returns the TimeRemaining field converted to hours and minutes.
        
        Args:
            user_id (str): User's unique identifier (username)
            
        Returns:
            Dict: Object containing hours and minutes remaining, or None if user not found
        """
        logger.info(f'Looking up time for user: {user_id}')
        
        # Use ggLeap API with JWT authentication
        try:
            # Call /users/user-details with username parameter
            response = self._make_request(f'users/user-details?username={user_id}')
            
            # Log the FULL response to debug
            logger.info(f'Raw API response for user {user_id}: {response}')
            
            if response is None:
                logger.warning(f'User not found: {user_id}')
                return None
            
            # Extract the User object from response
            user_data = response.get('User')
            if not user_data:
                logger.error(f'No User data in response for {user_id}')
                logger.error(f'Response keys: {list(response.keys())}')
                return None
            
            # Log the user data structure
            logger.info(f'User data keys: {list(user_data.keys())}')
            
            # TimeRemaining is in minutes (integer)
            total_minutes = user_data.get('TimeRemaining', 0)
            
            # Also log Balance field in case TimeRemaining vs Balance confusion
            balance = user_data.get('Balance', 0)
            logger.info(f'User {user_id} - TimeRemaining: {total_minutes}, Balance: {balance}')
            
            hours = total_minutes // 60
            minutes = total_minutes % 60
            
            result = {
                'userId': user_id,
                'hours': hours,
                'minutes': minutes,
                'totalMinutes': total_minutes
            }
            
            logger.info(f'User {user_id} has {hours}h {minutes}m remaining ({total_minutes} total minutes)')
            return result
        except Exception as e:
            logger.error(f'Error fetching time for user {user_id}: {str(e)}')
            return None

