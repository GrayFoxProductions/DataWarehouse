import configparser

#CONFIG
config = configparser.ConfigParser()
config.read('dwh.cfg')

# DROP TABLES 
staging_events_table_drop = "drop table if exists staging_events;"
staging_songs_table_drop = "drop table if exists staging_songs;"
songplay_table_drop = "drop table if exists songplay;"
users_table_drop = "drop table if exists users;"
song_table_drop = "drop table if exists song;"
artist_table_drop = "drop table if exists artist;"
time_table_drop = "drop table if exists time;"


# CREATE TABLES
staging_events_table_create =("""
CREATE TABLE staging_events(
    artist VARCHAR,
    auth VARCHAR,
    firstName VARCHAR,
    gender VARCHAR,
    itemInSession INT,
    lastName VARCHAR,
    length NUMERIC,
    level VARCHAR,
    location TEXT,
    method VARCHAR,
    page VARCHAR,
    registration VARCHAR,
    sessionId INT,
    song VARCHAR,
    status INT,
    ts BIGINT,
    userAgent VARCHAR,
    userId INT)
""");

staging_songs_table_create = ("""
CREATE TABLE IF NOT EXISTS staging_songs(
    num_songs INT,
    artist_id VARCHAR,
    artist_latitude NUMERIC,
    artist_longitude NUMERIC,
    artist_location TEXT,
    artist_name VARCHAR,
    song_id VARCHAR,
    title VARCHAR,
    duration NUMERIC,
    year INT)   
""");

songplay_table_create = ("""
CREATE TABLE songplay(
    songplay_id INT IDENTITY(0,1) PRIMARY KEY,
    start_time TIMESTAMP NOT NULL,
    user_id INT NOT NULL,
    level VARCHAR(250),
    song_id VARCHAR(250) NOT NULL,
    artist_id VARCHAR(250) NOT NULL,
    session_id INT,
    location VARCHAR(250),
    user_agent VARCHAR(250))
    DISTSTYLE AUTO
    SORTKEY AUTO
""");

users_table_create = ("""
CREATE TABLE users(
    user_id INT PRIMARY KEY,
    first_name VARCHAR(250),
    last_name VARCHAR(250),
    gender VARCHAR(250),
    level VARCHAR(250))
    DISTSTYLE AUTO
    SORTKEY AUTO
""");

song_table_create = ("""
CREATE TABLE song(
    song_id VARCHAR(250) PRIMARY KEY,
    title VARCHAR(250),
    artist_id VARCHAR(250) NOT NULL,
    year INT,
    duration NUMERIC)
    DISTSTYLE AUTO
    SORTKEY AUTO
""");

artist_table_create = ("""
CREATE TABLE artist(
    artist_id VARCHAR(250) PRIMARY KEY,
    name VARCHAR(250),
    location TEXT,
    latitude NUMERIC,
    longitude NUMERIC)
    DISTSTYLE AUTO
    SORTKEY AUTO
""");

time_table_create = ("""
CREATE TABLE time(
    start_time TIMESTAMP PRIMARY KEY,
    hour INT,
    day INT,
    week INT,
    month INT,
    year INT,
    weekday TEXT) 
    DISTSTYLE AUTO
    SORTKEY AUTO
""");


# STAGING TABLES
staging_events_copy = ("""COPY staging_events FROM {}
                          credentials 'aws_iam_role={}'
                          region 'us-west-2'
                          format as json {};
                          """).format(config.get("S3","LOG_DATA"), config.get("IAM_ROLE", "ARN"), config.get("S3", "LOG_JSONPATH"))

staging_songs_copy = ("""COPY staging_songs FROM {}
                        credentials 'aws_iam_role={}'
                        region 'us-west-2'
                        json 'auto';
                        """).format(config.get("S3","SONG_DATA"), config.get("IAM_ROLE","ARN"))


# FINAL TABLES
songplay_table_insert = ("""
    INSERT INTO songplay(
        start_time,
        user_id,
        level,
        song_id,
        artist_id,
        session_id,
        location,
        user_agent)        
    SELECT 
        timestamp 'epoch' + t1.ts/1000 * interval '1 second' AS start_time,
        t1.userId as user_id,
        t1.level,
        t2.song_id,
        t2.artist_id,
        t1.sessionId as session_id,
        t1.location,
        t1.userAgent as user_agent       
    FROM staging_events t1
    JOIN staging_songs t2 ON (t1.artist=t2.artist_name AND t1.length=t2.duration AND t1.song=t2.title)
    WHERE t1.page = 'NextSong'
""")

users_table_insert = ("""
    INSERT INTO users(
        user_id,
        first_name,
        last_name,
        gender,
        level)
    SELECT DISTINCT 
        userId as user_id,
        firstName as first_name,
        lastName as last_name,
        gender,
        level
    FROM staging_events WHERE user_id IS NOT NULL; 
""")

song_table_insert = ("""
INSERT INTO song(song_id, title, artist_id, year, duration)
SELECT DISTINCT
    song_id, 
    title, 
    artist_id, 
    year, 
    duration
FROM staging_songs
WHERE song_id IS NOT NULL;
""")

artist_table_insert = ("""
    INSERT INTO artist(
        artist_id,
        name,
        location,
        latitude,
        longitude
    )
    SELECT DISTINCT 
        artist_id,
        artist_name as name,
        artist_location as location,
        artist_latitude as latitude,
        artist_longitude as longitude
    FROM staging_songs WHERE artist_id IS NOT NULL;
""")

time_table_insert = ("""
INSERT INTO time(start_time, hour, day, week, month, year, weekday)
SELECT DISTINCT
       TIMESTAMP 'epoch' + (ts/1000) * INTERVAL '1 second' as start_time,
       EXTRACT(HOUR FROM start_time) AS hour,
       EXTRACT(DAY FROM start_time) AS day,
       EXTRACT(WEEKS FROM start_time) AS week,
       EXTRACT(MONTH FROM start_time) AS month,
       EXTRACT(YEAR FROM start_time) AS year,
       TO_CHAR(start_time, 'Day') AS weekday
FROM staging_events;
""")


# QUERY LISTS
create_table_queries = [staging_events_table_create, staging_songs_table_create, songplay_table_create, users_table_create, song_table_create, artist_table_create, time_table_create]
drop_table_queries = [staging_events_table_drop, staging_songs_table_drop, songplay_table_drop, users_table_drop, song_table_drop, artist_table_drop, time_table_drop]
copy_table_queries = [staging_events_copy, staging_songs_copy]
insert_table_queries = [songplay_table_insert, users_table_insert, song_table_insert, artist_table_insert, time_table_insert]
