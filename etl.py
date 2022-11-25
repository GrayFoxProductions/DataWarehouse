import configparser
import psycopg2
from sql_queries import copy_table_queries, insert_table_queries


    '''
        load_staging_tables: This function loops through a list of queries to insert data into the staging tables
        staging_events and staging_songs.
    
        Parameters:
        cur = A cursor object that interacts with the data warehouse.
        conn = A connection object for the data warehouse cluster.
    
        Returns:
        NULL, but inserts data into the staging tables.
    '''
def load_staging_tables(cur, conn):
    for query in copy_table_queries:
        cur.execute(query)
        conn.commit()


    '''   
        insert_tables function: This function loops through a list of queries to insert data into the fact & dimension tables.
    
        Parameters:
        cur = A cursor object that interacts with the data warehouse.
        conn = A connection object for the dw cluster.
    
        Returns:
        NULL, but inserts data into the dw tables    
    '''   
def insert_tables(cur, conn):
    for query in insert_table_queries:
        cur.execute(query)
        conn.commit()


    '''
        main() function: This main function extracts the configuration information from the dwh.cfg file, then connects to the redshift cluster and the 
        data warehouse (creating the connection and cursor objects).  Lastly, it calls the functions above to load data into the staging and data warehouse tables.
        The connection to the cluster and dwh is then closed.
    
        Parameters:
        None
    
        Returns:
        All data is returned and a print(query) loop outputs current status and progress of the copy_table_queries.
    '''        
def main():
    config = configparser.ConfigParser()
    config.read('dwh.cfg')

    conn = psycopg2.connect("host={} dbname={} user={} password={} port={}".format(*config['CLUSTER'].values()))
    cur = conn.cursor()
    
    load_staging_tables(cur, conn)
    insert_tables(cur, conn)

    for query in copy_table_queries:
        print(query)
        cur.execute(query)
        conn.commit()
       
    conn.close()


if __name__ == "__main__":
    main()
