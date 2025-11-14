"""Database operations for snippet manager."""

import sqlite3
import os
from pathlib import Path
from typing import List, Optional
from datetime import datetime
from snippets.models import Snippet


class Database:
    """Manages SQLite database operations."""

    def __init__(self, db_path: Optional[str] = None):
        """Initialize database connection."""
        if db_path is None:
            db_dir = Path.home() / ".snippet-manager"
            db_dir.mkdir(exist_ok=True)
            db_path = db_dir / "snippets.db"

        self.db_path = db_path
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_db()

    def _init_db(self):
        """Initialize database schema."""
        cursor = self.conn.cursor()

        # Create snippets table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS snippets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT,
                code TEXT NOT NULL,
                language TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)

        # Create tags table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tags (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL
            )
        """)

        # Create snippet_tags junction table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS snippet_tags (
                snippet_id INTEGER NOT NULL,
                tag_id INTEGER NOT NULL,
                PRIMARY KEY (snippet_id, tag_id),
                FOREIGN KEY (snippet_id) REFERENCES snippets(id) ON DELETE CASCADE,
                FOREIGN KEY (tag_id) REFERENCES tags(id) ON DELETE CASCADE
            )
        """)

        # Create FTS5 virtual table for full-text search
        cursor.execute("""
            CREATE VIRTUAL TABLE IF NOT EXISTS snippets_fts USING fts5(
                title, description, code, content=snippets, content_rowid=id
            )
        """)

        # Create triggers to keep FTS table in sync
        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS snippets_ai AFTER INSERT ON snippets BEGIN
                INSERT INTO snippets_fts(rowid, title, description, code)
                VALUES (new.id, new.title, new.description, new.code);
            END
        """)

        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS snippets_ad AFTER DELETE ON snippets BEGIN
                DELETE FROM snippets_fts WHERE rowid = old.id;
            END
        """)

        cursor.execute("""
            CREATE TRIGGER IF NOT EXISTS snippets_au AFTER UPDATE ON snippets BEGIN
                DELETE FROM snippets_fts WHERE rowid = old.id;
                INSERT INTO snippets_fts(rowid, title, description, code)
                VALUES (new.id, new.title, new.description, new.code);
            END
        """)

        self.conn.commit()

    def add_snippet(self, title: str, description: str, code: str,
                   language: str, tags: List[str]) -> int:
        """Add a new snippet to the database."""
        cursor = self.conn.cursor()
        now = datetime.now().isoformat()

        cursor.execute("""
            INSERT INTO snippets (title, description, code, language, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (title, description, code, language, now, now))

        snippet_id = cursor.lastrowid

        # Add tags
        for tag in tags:
            cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
            cursor.execute("SELECT id FROM tags WHERE name = ?", (tag,))
            tag_id = cursor.fetchone()[0]
            cursor.execute("""
                INSERT INTO snippet_tags (snippet_id, tag_id) VALUES (?, ?)
            """, (snippet_id, tag_id))

        self.conn.commit()
        return snippet_id

    def get_snippet(self, snippet_id: int) -> Optional[Snippet]:
        """Get a snippet by ID."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM snippets WHERE id = ?", (snippet_id,))
        row = cursor.fetchone()

        if not row:
            return None

        tags = self._get_snippet_tags(snippet_id)
        return Snippet.from_db_row(tuple(row), tags)

    def _get_snippet_tags(self, snippet_id: int) -> List[str]:
        """Get tags for a snippet."""
        cursor = self.conn.cursor()
        cursor.execute("""
            SELECT t.name FROM tags t
            JOIN snippet_tags st ON t.id = st.tag_id
            WHERE st.snippet_id = ?
        """, (snippet_id,))
        return [row[0] for row in cursor.fetchall()]

    def list_snippets(self, language: Optional[str] = None,
                     tags: Optional[List[str]] = None) -> List[Snippet]:
        """List snippets with optional filtering."""
        cursor = self.conn.cursor()

        query = "SELECT * FROM snippets"
        params = []

        conditions = []
        if language:
            conditions.append("language = ?")
            params.append(language)

        if tags:
            # Find snippets that have ALL specified tags
            tag_placeholders = ",".join("?" * len(tags))
            conditions.append(f"""
                id IN (
                    SELECT snippet_id FROM snippet_tags st
                    JOIN tags t ON st.tag_id = t.id
                    WHERE t.name IN ({tag_placeholders})
                    GROUP BY snippet_id
                    HAVING COUNT(DISTINCT t.name) = ?
                )
            """)
            params.extend(tags)
            params.append(len(tags))

        if conditions:
            query += " WHERE " + " AND ".join(conditions)

        query += " ORDER BY updated_at DESC"

        cursor.execute(query, params)
        snippets = []

        for row in cursor.fetchall():
            snippet_tags = self._get_snippet_tags(row[0])
            snippets.append(Snippet.from_db_row(tuple(row), snippet_tags))

        return snippets

    def search_snippets(self, query: str) -> List[Snippet]:
        """Search snippets using full-text search."""
        cursor = self.conn.cursor()

        cursor.execute("""
            SELECT s.* FROM snippets s
            JOIN snippets_fts fts ON s.id = fts.rowid
            WHERE snippets_fts MATCH ?
            ORDER BY rank
        """, (query,))

        snippets = []
        for row in cursor.fetchall():
            snippet_tags = self._get_snippet_tags(row[0])
            snippets.append(Snippet.from_db_row(tuple(row), snippet_tags))

        return snippets

    def update_snippet(self, snippet_id: int, title: Optional[str] = None,
                      description: Optional[str] = None, code: Optional[str] = None,
                      language: Optional[str] = None, tags: Optional[List[str]] = None):
        """Update a snippet."""
        cursor = self.conn.cursor()

        updates = []
        params = []

        if title is not None:
            updates.append("title = ?")
            params.append(title)
        if description is not None:
            updates.append("description = ?")
            params.append(description)
        if code is not None:
            updates.append("code = ?")
            params.append(code)
        if language is not None:
            updates.append("language = ?")
            params.append(language)

        if updates:
            updates.append("updated_at = ?")
            params.append(datetime.now().isoformat())
            params.append(snippet_id)

            query = f"UPDATE snippets SET {', '.join(updates)} WHERE id = ?"
            cursor.execute(query, params)

        if tags is not None:
            # Remove old tags
            cursor.execute("DELETE FROM snippet_tags WHERE snippet_id = ?", (snippet_id,))

            # Add new tags
            for tag in tags:
                cursor.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (tag,))
                cursor.execute("SELECT id FROM tags WHERE name = ?", (tag,))
                tag_id = cursor.fetchone()[0]
                cursor.execute("""
                    INSERT INTO snippet_tags (snippet_id, tag_id) VALUES (?, ?)
                """, (snippet_id, tag_id))

        self.conn.commit()

    def delete_snippet(self, snippet_id: int):
        """Delete a snippet."""
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM snippets WHERE id = ?", (snippet_id,))
        self.conn.commit()

    def get_all_tags(self) -> List[str]:
        """Get all unique tags."""
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM tags ORDER BY name")
        return [row[0] for row in cursor.fetchall()]

    def close(self):
        """Close database connection."""
        self.conn.close()
