CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT
    ,user_id BIGINT NOT NULL UNIQUE
    ,payload TEXT NOT NULL
    ,messages_sent INTEGER CHECK (messages_sent >= 0)
    ,messages_received INTEGER CHECK (messages_received >= 0)
);


PRAGMA user_version = 1;