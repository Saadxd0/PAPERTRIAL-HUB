-- DocuFlow PostgreSQL initialization
-- Extensions
CREATE EXTENSION IF NOT EXISTS "pg_trgm";   -- For fast text search
CREATE EXTENSION IF NOT EXISTS "uuid-ossp"; -- For UUID generation

-- Performance: ensure proper encoding
ALTER DATABASE docuflow SET default_text_search_config = 'english';
