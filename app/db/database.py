from pgvector.psycopg import register_vector_async
from app.settings import settings
from app.services.ai_chat import embed, EmbeddingTaskType

import psycopg
from fastapi import HTTPException, status
from pgvector import Vector


async def init_db():
  async with await psycopg.AsyncConnection.connect(settings.database_url) as conn:
    await conn.execute(
    """
      CREATE EXTENSION IF NOT EXISTS vector;

      CREATE TABLE IF NOT EXISTS lectures (
        id SERIAL PRIMARY KEY,
        filename TEXT,
        subject TEXT,
        file_hash char(64) NOT NULL UNIQUE,
        created_at TIMESTAMPTZ NOT NULL DEFAULT now()
      );

      CREATE TABLE IF NOT EXISTS chunks (
        id SERIAL PRIMARY KEY,
        lecture_id INT NOT NULL REFERENCES lectures(id) ON DELETE CASCADE,
        chunk_index INT,
        page_number INT,
        content TEXT,
        embedding vector(768)
      )
    """)
    await register_vector_async(conn)


async def index_document(
    texts: list[str],
    filename: str,
    subject: str | None,
    file_hash: str
):
  vectors = await embed(texts, task_type=EmbeddingTaskType.RETRIEVAL_DOCUMENT)
  async with await psycopg.AsyncConnection.connect(settings.database_url) as conn:

    cursor = await conn.execute(
    """
      INSERT INTO lectures(filename, subject, file_hash) VALUES(%s, %s, %s) RETURNING id;
    """, (filename, subject, file_hash))

    lectures_tuple = await cursor.fetchone()
    if lectures_tuple is None:
      raise HTTPException(
        status_code=status.HTTP_409_CONFLICT,
        detail="No content about lecture"
      )
    lecture_id = lectures_tuple[0]

    for chunk_index, (text, vector) in enumerate(zip(texts, vectors, strict=True)):
      await conn.execute(
      """
        INSERT INTO chunks(lecture_id, chunk_index, content, embedding) VALUES(%s, %s, %s, %s)
      """, (lecture_id, chunk_index, text, vector))


async def check_file_in_db(file_hash: str) -> bool:
  """
    If the lecture has already been uploaded, we return False.
  """
  async with await psycopg.AsyncConnection.connect(settings.database_url) as conn:
    cursor = await conn.execute(
    """
      SELECT EXISTS(
        SELECT 1
        FROM lectures
        WHERE file_hash = %s
      );
    """, (file_hash,))

    lectures_tuple = await cursor.fetchone()
    if lectures_tuple is not None:
      return bool(lectures_tuple[0])
    return False


async def search(quation: str, subject: str | None = None):
  """
    Search the database for vectors that are closest in terms of meaning.
  """
  quation_vector = (await embed(text=[quation], task_type=EmbeddingTaskType.RETRIEVAL_QUERY))[0]

  async with await psycopg.AsyncConnection.connect(conninfo=settings.database_url) as conn:
    await register_vector_async(conn)

    cursor = await conn.execute(
      """
        SELECT c.id, c.content, c.embedding <=> %s AS distance
        FROM chunks c
        JOIN lectures l
        ON c.lecture_id = l.id
        WHERE (%s::text IS NULL OR l.subject ILIKE %s)
        ORDER BY distance ASC LIMIT 5
      """, (Vector(quation_vector), subject, subject)
    )
    rows = await cursor.fetchall()
    if not rows:
      # Nothing was found in the database
      return rows

    contexts = []
    for row in rows:
      contexts.append(row[1])

  return contexts


