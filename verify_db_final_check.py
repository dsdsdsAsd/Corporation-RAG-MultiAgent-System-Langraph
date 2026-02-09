
from backend.database.connection import get_db
from sqlalchemy import text
import sys

try:
    db = next(get_db())
    count = db.execute(text('SELECT count(*) FROM knowledge_base')).scalar()
    print(f'Total chunks in knowledge_base: {count}')
    
    # Check if passport exists
    passport = db.execute(text("SELECT count(*) FROM knowledge_base WHERE extra_metadata->>'type' = 'passport'")).scalar()
    print(f'Passport records: {passport}')
    
    # Check distinct sources
    sources = db.execute(text("SELECT DISTINCT extra_metadata->>'source' FROM knowledge_base")).all()
    print(f'Sources: {[s[0] for s in sources]}')
    
except Exception as e:
    print(f"Error: {e}")
