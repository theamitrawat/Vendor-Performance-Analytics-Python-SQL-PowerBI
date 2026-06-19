# Import the required libraries
import logging
import os
import time
import pandas as pd
from sqlalchemy import create_engine


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, "Data")
DB_PATH = os.path.join(BASE_DIR, "inventory.db")
LOG_DIR = os.path.join(BASE_DIR, "logs")

# Create the logs folder if it does not exist
os.makedirs(LOG_DIR, exist_ok=True)

# Save the program progress and errors in a log file
logging.basicConfig(
    filename=os.path.join(LOG_DIR, "ingestion_db.log"),
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    filemode="a",
)
logger = logging.getLogger(__name__)

# Create a connection to the SQLite database
engine = create_engine(f"sqlite:///{DB_PATH}")


def create_chunks(file_path, chunk_size=100_000):
    """Read a CSV file in small chunks."""
    return pd.read_csv(file_path, chunksize=chunk_size)


def load_chunks(chunks, table_name, engine):
    """Load all chunks into a database table."""
    total_rows = 0

    for chunk_number, chunk in enumerate(chunks):
        # The first chunk creates the table, and the others add more data
        mode = "replace" if chunk_number == 0 else "append"

        # Load the current chunk into the database table
        chunk.to_sql(
            table_name,
            con=engine,
            if_exists=mode,
            index=False,
        )

        # Add the current chunk rows to the total count
        total_rows += len(chunk)

    # Return the total number of rows loaded
    return total_rows


def ingest_db(df, table_name, conn):
    """Load a DataFrame into a database table."""
    df.to_sql(
        table_name,
        con=conn,
        if_exists="replace",
        index=False,
    )
    logger.info("%s table loaded with %s rows", table_name, len(df))


ingestion_db = ingest_db


def load_row_data():
    """Load all CSV files from the Data folder into the database."""
    # Record the starting time of the complete process
    pipeline_start = time.time()
    logger.info("Database ingestion started")

    # Process each CSV file from the Data folder one by one
    for file in os.listdir(DATA_DIR):
        if file.endswith(".csv"):
            # Create the file path and database table name
            file_path = os.path.join(DATA_DIR, file)
            table_name = os.path.splitext(file)[0]
            file_start = time.time()

            logger.info("Loading %s", file)

            try:
                # Read the CSV in chunks and load it into the database
                chunks = create_chunks(file_path)
                total_rows = load_chunks(chunks, table_name, engine)
                file_time = time.time() - file_start

                # Show the result on the screen and save it in the log file
                message = (
                    f"{table_name}: {total_rows:,} rows loaded "
                    f"in {file_time:.2f} seconds"
                )
                print(message)
                logger.info(message)

            except Exception:
                # Save complete error details in the log file
                logger.exception("Failed to load: %s", file)
                print(f"Failed to load {file}. Check logs/ingestion_db.log")

    # Calculate the total time taken to load all files
    total_time = time.time() - pipeline_start
    logger.info("Database ingestion finished in %.2f seconds", total_time)
    print(f"Total ingestion time: {total_time:.2f} seconds")


# Run the function when this file is executed directly
if __name__ == "__main__":
    load_row_data()
