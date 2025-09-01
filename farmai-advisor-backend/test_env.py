from dotenv import load_dotenv
import os
load_dotenv('config/development.env')        
print('Environment loaded successfully!')    
print(f'Environment: {os.getenv(\"ENVIRONMENT\")}')
print(f'Use mock data: {os.getenv(\"USE_MOCK_DATA\")}')
