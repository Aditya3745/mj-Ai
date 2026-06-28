import sqlite3
import datetime
import logging
import re
from core.config import DB_KNOWLEDGE

logger = logging.getLogger("mj.memory")

class MemoryManager:
    def __init__(self):
        self.db_path = DB_KNOWLEDGE
        self._init_db()
        
    def _get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        try:
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS user_facts (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fact TEXT NOT NULL,
                        keywords TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    )
                ''')
                conn.commit()
        except Exception as e:
            logger.error(f"Failed to initialize memory DB: {e}")

    def _extract_keywords(self, text):
        """Extract simple alphanumeric keywords from text for basic indexing."""
        words = re.findall(r'\b\w+\b', text.lower())
        # Filter out common stop words
        stop_words = {'is', 'am', 'are', 'the', 'a', 'an', 'my', 'i', 'you', 'he', 'she', 'it', 'they', 'we', 'ki', 'hai', 'mera', 'meri', 'mujhe', 'ko', 'se', 'aur'}
        keywords = [w for w in words if w not in stop_words and len(w) > 2]
        return " ".join(set(keywords))

    def save_fact(self, fact, explicit_keywords=None):
        """Save a new fact to long-term memory."""
        try:
            keywords = explicit_keywords if explicit_keywords else self._extract_keywords(fact)
            timestamp = datetime.datetime.now().isoformat()
            with self._get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute(
                    "INSERT INTO user_facts (fact, keywords, timestamp) VALUES (?, ?, ?)",
                    (fact, keywords, timestamp)
                )
                conn.commit()
            return True
        except Exception as e:
            logger.error(f"Failed to save fact: {e}")
            return False

    def retrieve_relevant_facts(self, query, limit=3):
        """Retrieve facts that match keywords in the query."""
        query_keywords = self._extract_keywords(query).split()
        if not query_keywords:
            return []
            
        try:
            # Simple keyword matching using LIKE
            conditions = " OR ".join(["keywords LIKE ?" for _ in query_keywords])
            params = [f"%{kw}%" for kw in query_keywords]
            
            with self._get_connection() as conn:
                cursor = conn.cursor()
                # Order by most recent matches
                cursor.execute(
                    f"SELECT fact FROM user_facts WHERE {conditions} ORDER BY timestamp DESC LIMIT ?",
                    (*params, limit)
                )
                rows = cursor.fetchall()
                return [row['fact'] for row in rows]
        except Exception as e:
            logger.error(f"Failed to retrieve facts: {e}")
            return []

# Singleton instance
memory = MemoryManager()
