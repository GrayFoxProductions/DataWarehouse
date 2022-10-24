import configparser
import psycopg2
from sql_queries import create_table_queries, drop_table_queries


"""
drop_tables function: This function loops through a list of queries to drop tables from the data warehouse.
Parameters:
cur = A cursor object that interacts with the data warehouse.
conn = A connection object for data warehouse cluster.
Returns:
NULL, but outcome is dropped tables.
"""
def drop_tables(cur, conn):
    for query in drop_table_queries:
        cur.execute(query)
        conn.commit()

        
"""
create_tables function: This function loops through a list of queries to create tables for the data warehouse.
    
Parameters:
cur = A cursor object that interacts with the data warehouse.
conn = A connection object for the data warehouse cluster.
    
Returns:
NULL, but outcome results in newly created tables.
"""           
def create_tables(cur, conn): 
    for query in create_table_queries:
        cur.execute(query)
        conn.commit()


"""
main() function: The main function extracts configuration information from the dwh.cfg file and connects to the redshift cluster.  It then connects 
with the data warehouse by creating the connection and cursor objects.  Lastly, the main function calls the functions above to drop and create tables as neccessary.
Then the connection to the cluster and data warehouse is closed upon completion.
Parameters:
None
    
Returns:
NULL, but all data is returned.
"""        
def main():
    config = configparser.ConfigParser()
    config.read('dwh.cfg')

    conn = psycopg2.connect("host={} dbname={} user={} password={} port={}".format(*config['CLUSTER'].values()))
    cur = conn.cursor()

    drop_tables(cur, conn)
    create_tables(cur, conn)

    conn.close()


if __name__ == "__main__":
    main()
    
