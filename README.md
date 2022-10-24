# <p align="center">Data Warehouse Project</p>

## 1. Project Purpose
&emsp;The goal of this project is to design a database for the client; Sparkify, to move their current processes and data onto the cloud.  Currently, Sparkify's data resides in S3 buckets, in a directory of JSON logs on user activity on the app, as well as a directory with JSON metadata on the songs in their app.  The new database will be hosted on a cloud-based Redshift Data Warehouse optimized for Sparkify's data analysis.  The transition of moving Sparkify's data onto the cloud will bring various advantages such as scalability, elimination of costly on-site physical servers, reduced up-front costs, and Amazon Web Service's data analytical tools.
## 2. Data Warehouse Design
&emsp;Sparkify's source data is moderate in size so two staging tables are created which are exact copies of the raw data from the json files in the S3 buckets.  Staging strategy's key benefit allows for the data to be easily examined for data quality and consistency with necessary transformations that need to take place before inserting into the data warehouse. Easier analysis of the raw data was achieved through loading of the staging tables with minimal constraints (not utilizing NO NULL) so that the raw data is not altered or adjusted.  Transformation of the staging table raw data was easily accomplished since the raw data is loaded into same data warehouse; specifically utilizing SQL before the data is inserted into the appropriate final tables in the schema.  Example of this include the 'staging_songs' table's TS column value of bigint milliseconds being converted to 'time' table's start_time column value of timestamp. 


&emsp;Final table schema selected for this data warehouse is a STAR schema.  The center fact table is 'songplay' with the corresponding tables as dimension tables(users,song,artist, & time).  Fact center table 'songplay' is large thus distribution style is selected as AUTO allowing Redshift to choose the most optimal distribution method.  Automatic distribution/sorting features of Amazon Redshift during the process of data loading and partitioning further adds to the benefits gained by Sparkify transitioning their data onto the cloud.  Distribution and Sorting method is both set to AUTO as Amazon Redshift automatically chooses the best distribution & sorting strategy based on the size and characteristics of the table data.  As a result, performance and retrieval of query requests are optimized. 

*<p align="center">Table 1. Staging Table Design</p>*

&emsp;&emsp;&emsp;&emsp;&emsp;![Staging Design](schema1.png)

*<p align="center">Table 2. Final Schema Design</p>*

&emsp;&emsp;&emsp;&emsp;&emsp;![Final Schema Layout](schema2.png)

## 3. ETL Pipeline Method
&emsp;For the extraction process, Sparkify's raw JSON files are extracted from the S3 buckets using COPY commands.  The extracted data is then inserted into the staging area designated specifically the staging_events & staging_song tables.  The raw data housed in the staging tables do not have any alterations or transformations attempted at this phase in order for the data to be analyzed and inspected to assess data quality.  Data quality inspection includes identifying any null fields, unexpected values, and data deviations that can degrade the quality of the data before transformation and loading into the cloud data warehouse.

&emsp;Once the data is successfully extracted into the staging area, necessary transformations on the data are conducted.  Transformations include changing the milliseconds bigint values of 'staging_songs' table's ts column into a timestamp value in 'time' table's start_time column.  SQL INSERT commands are utilized to perform the necessary transformations as well as loading the data into the appropriate tables.  Once loaded, specific primary keys & additional clauses are implemented on the dimension tables to prevent insertion of duplicate items.

&emsp;The center fact table; songplay, is described to have numerous characteristics pertaining to its size, complexity, and unique filters.  Although the songplay table has only approximately 320 rows, it contains 9 columns which is the most within the final schema.  It's also the most complex table to populate as it draws data from both staging tables and requires a compound key of song title, artist name, and duration as JOIN stipulations.  Lastly, a unique filter is required to only include data associated for rows where page='Next Song'.

&emsp;Dimension tables each have one primary key identified in order to prevent duplicate entries as their dataset were copied from the staging tables.  Users & artist dimension tables however contained some NULL values in their user_id & artist_id fields.  To maintain data integrity, those null rows were omitted by adding NOT NULL clauses during the loading phase via SQL insert commands "WHERE user_id/artist_id IS NOT NULL".  Finally, the time dimension table was based on a dataset which converted the songplay fact table's ts column into a timestamp value which then had various time elements extracted from it prior to insertion into the time dimension table.     


## 4. Relevant Files
    
    A. sql_queries.py = Python script holding various SQL queries used by create_tables.py & etl.py.
    B. create_tables.py = Python script to create or drop in the data warehouse database, held on the Redshift cluster.
    C. etl.py = Python script to execute the ETL process.
    D. dwh.cfg = Configuration file used to connect to the Redshift cluster and S3 bucket.
    E. schema1.png = Source image illustrating the staging tables design and its relationship.
    F. schema2.png = Source image displaying the data warehouse schema.
    G. diststylesort.png = Source image table displaying AWS's auto distribution & sort key method.
    H. README.md = Markdown file outlining the Data Warehouse Project's overview & summary. 
    
## 5. Code Execution
&emsp;In an open terminal session, type "python create_tables.py".  This script will call on the drop_tables function to check for and drop any existing tables defined within sql_queries.py.  Then, create_tables function is used to create new tables necessary as outlined in the schema.  Total runtime for this script is expected to be under a minute.

&emsp;Next, create a Redshift cluster via the AWS Redshift console web page or through the Infrastructure as Code method.  Necessary S3 permissions, VPN's and IAM roles will need to be created and allowed access to the newly created cluster.

&emsp;Once the cluster's status is active and available, type "etl.py" in the terminal.  This python script will copy the data from the source into the staging tables which are then inserted into the fact & dimension tables.  Expected runtime for etl.py script is approximately 20 minutes due to the moderate size of Sparkify's source data.

## 6. Analytical Queries & Songplay Analysis
#### A. Redshift Distribution Style & Sort Key Identification 
    SELECT "table", diststyle, sortkey1 FROM svv_table_info ORDER BY 1
#### Results    
   ![Dist Sort Table](diststylesort.png)

#### B. Most Popular Song Title
    SELECT TOP 5 COUNT(SP.song_id), S.title
    FROM songplay AS SP
    JOIN song AS S
    ON (SP.song_id = S.song_id)
    GROUP BY S.title
    ORDER BY COUNT(SP.song_id) DESC
#### Results
    Count, Title
    37, You're The One
    9,  Catch You Baby (Steve Pitron & Max Sanna Radio Edit)	
    9,  I CAN'T GET STARTED
    8,  Nothin' On You [feat. Bruno Mars] (Album Version)	
    6,  Hey Daddy (Daddy's Home)	
#### C. Songs Played on November 15th 2018
    SELECT COUNT(S.song_id), A.name, S.title
    FROM songplay AS SP
    JOIN time AS T ON (SP.start_time = T.start_time)
    JOIN artist AS A ON (SP.artist_id = A.artist_id)
    JOIN song AS S ON (SP.song_id = S.song_id)
    WHERE EXTRACT (YEAR FROM T.start_time)= 2018
    AND EXTRACT (MONTH FROM T.start_time)= 11
    AND EXTRACT (DAY FROM T.start_time)= 15
    GROUP BY A.name, S.title
    ORDER BY COUNT(S.song_id) DESC
#### Results
    Count, Artist, Title
    5,  Dwight Yoakam, You're The One	
    2,  matchbox twenty, Unwell (Album Version)	
    1,  Usher featuring Jermaine Dupri,	Hey Daddy (Daddy's Home)	
    1,  Taylor Swift, The Way I Loved You	
    1,  New Radicals, You Get What You Give	
    1,  The Smiths, Girlfriend In A Coma	
    1,  Descendents, I'm Not A Loser	
    1,  Enya, Exile	
    1,  The Cardigans, Lovefool	
    1,  Lindisfarne, Fog On The Tyne (Live)	
    1,  Blink-182, A New Hope	
    1,  B.o.B, Nothin' On You [feat. Bruno Mars] (Album Version)	
    1,  La Fuga, Baja por diversion (directo 05)	
    1,  Jack's Mannequin featuring Mick Fleetwood, Spinning (Album Version)	
    1,  Paramore, Emergency (Album Version)	
    1,  Ulf Wakenius, Good Morning Susie Soho	
    1,  Jack's Mannequin, Spinning (Album Version)	
    1,  Ben Kweller, Magic	
    1,  Callenish Circle, Forgotten	
    1,  Usher, Hey Daddy (Daddy's Home)	
    1,  Pigeon John, Crazy	
    1,  Mia X, Thugs Like Me	

