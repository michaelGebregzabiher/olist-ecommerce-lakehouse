-- Catalogs
CREATE CATALOG IF NOT EXISTS dev_olistcatalog;
CREATE CATALOG IF NOT EXISTS olistcatalog;

-- Quell-Schemas (Rohdaten)
CREATE SCHEMA IF NOT EXISTS dev_olistcatalog.source;
CREATE SCHEMA IF NOT EXISTS olistcatalog.source;
-- dev_olistschema = source
-- olistschema = source

-- Medallion-Schemas (dev)
CREATE SCHEMA IF NOT EXISTS dev_olistcatalog.bronze;
CREATE SCHEMA IF NOT EXISTS dev_olistcatalog.silver;
CREATE SCHEMA IF NOT EXISTS dev_olistcatalog.gold;

-- Medallion-Schemas (prod)
CREATE SCHEMA IF NOT EXISTS olistcatalog.bronze;
CREATE SCHEMA IF NOT EXISTS olistcatalog.silver;
CREATE SCHEMA IF NOT EXISTS olistcatalog.gold;