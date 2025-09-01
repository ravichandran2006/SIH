'''
 Database Manager - Simplified Version
'''

import os
from datetime import datetime
from typing import Dict, Any, Optional

class DatabaseManager:
    ''' Mock database manager for development'''
    
    def __init__(self):
        self.use_mock_data = True
        print('🗄️  Database Manager - Mode: Mock')
    
    async def initialize(self):
        '''Initialize database connections'''
        print(' Database initialized (mock mode)')
    
    async def get_farmer_profile(self, farmer_id: str) -> Optional[Dict[str, Any]]:
        '''Get farmer profile'''
        return {
            'farmer_id': farmer_id,
            'name': 'Mock Farmer',
            'created_at': datetime.now().isoformat()
        }
    
    async def close(self):
        '''Close database connections'''
        pass

# Global database manager instance
database_manager = DatabaseManager()

async def get_database():
    '''FastAPI dependency for database access'''
    return database_manager
