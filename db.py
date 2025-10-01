# import mysql.connector
# from config import db_config

# # ========= RUN QUERY =========
# def run_query(query, values=None):
#     try:
#         conn = mysql.connector.connect(**db_config)
#         with conn:
#             with conn.cursor(dictionary=True) as cursor:
#                 if values:
#                     cursor.execute(query, values)
#                 else:
#                     cursor.execute(query)

#                 query_type = query.strip().split()[0].upper()
#                 if query_type == "INSERT":
#                     conn.commit()
#                     return cursor.lastrowid
#                 elif query_type == "SELECT":
#                     return cursor.fetchall()
#                 else:
#                     conn.commit()
#                     return True
#     except Exception as e:
#         print("MySQL Error:", e)
#         return None

# # ========= CREATE TABLE =========
# def create_table():
#     query = """
#     CREATE TABLE IF NOT EXISTS guidelines_all (
#         id INT AUTO_INCREMENT PRIMARY KEY,
#         country VARCHAR(100),
#         docket_id VARCHAR(255),
#         doc_id VARCHAR(255),
#         doc_hash VARCHAR(255),
#         document_type VARCHAR(100),
#         agency_id VARCHAR(100),
#         reference TEXT,
#         title TEXT,
#         url TEXT,
#         abstract TEXT,
#         program_id VARCHAR(100),
#         publish_date VARCHAR(100),
#         modifyDate VARCHAR(100),
#         effective_date VARCHAR(100),
#         doc_format VARCHAR(50),
#         s3_country_folder VARCHAR(100),
#         aws_bucket VARCHAR(255),
#         aws_key TEXT,
#         s3_link_url TEXT,
#         in_elastic BOOLEAN,
#         create_date DATETIME,
#         modified_date DATETIME
#     )
#     """
#     run_query(query)
import mysql.connector
from config import db_config

# ========= RUN QUERY =========
def run_query(query, values=None):
    try:
        conn = mysql.connector.connect(**db_config)
        with conn:
            with conn.cursor(dictionary=True) as cursor:
                if values:
                    cursor.execute(query, values)
                else:
                    cursor.execute(query)

                query_type = query.strip().split()[0].upper()
                if query_type == "INSERT":
                    conn.commit()
                    return cursor.lastrowid
                elif query_type == "SELECT":
                    return cursor.fetchall()
                else:
                    conn.commit()
                    return True
    except Exception as e:
        print("❌ MySQL Error:", e)
        print("Query was:", query)
        print("Values were:", values)
        return None


# ========= CREATE TABLE =========
def create_table():
    query = """
    CREATE TABLE IF NOT EXISTS guidelines_all (
        id INT AUTO_INCREMENT PRIMARY KEY,
        country VARCHAR(100),
        docket_id VARCHAR(255),
        doc_id VARCHAR(255),
        doc_hash VARCHAR(255),
        document_type VARCHAR(100),
        agency_id VARCHAR(100),
        reference TEXT,
        title TEXT,
        url TEXT,
        abstract TEXT,
        program_id VARCHAR(100),
        publish_date VARCHAR(100),
        modifyDate VARCHAR(100),
        effective_date VARCHAR(100),
        doc_format VARCHAR(50),
        s3_country_folder VARCHAR(100),
        aws_bucket VARCHAR(255),
        aws_key TEXT,
        s3_link_url TEXT,
        in_elastic BOOLEAN,
        create_date DATETIME,
        modified_date DATETIME
    )
    """
    run_query(query)
