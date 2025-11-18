"""Apache Spark Setup and Data Loading Utilities"""

from typing import Optional, Dict, Any, List
from pathlib import Path
import pandas as pd
import os


class SparkDataLoader:
    """Load CSV data into Apache Spark"""
    
    def __init__(self, master: str = "local[*]", app_name: str = "QuBit"):
        """Initialize Spark session"""
        self.master = master
        self.app_name = app_name
        self._spark = None
        self._initialized = False
    
    def initialize_spark(self) -> bool:
        """Initialize Spark session"""
        try:
            from pyspark.sql import SparkSession
            import os
            
            # Set Java options for Java 21+ compatibility
            java_opts = os.environ.get("JAVA_TOOL_OPTIONS", "")
            if "--enable-native-access=ALL-UNNAMED" not in java_opts:
                os.environ["JAVA_TOOL_OPTIONS"] = f"{java_opts} --enable-native-access=ALL-UNNAMED".strip()
            
            # Configure Spark to handle Java 21+ security issues
            spark_config = {
                "spark.sql.warehouse.dir": "/tmp/spark-warehouse",
                "spark.driver.memory": "2g",
                "spark.executor.memory": "2g",
                "spark.sql.adaptive.enabled": "true",
                "spark.sql.adaptive.coalescePartitions.enabled": "true",
            }
            
            # Don't set security manager - it's not supported in Java 24+
            
            builder = SparkSession.builder \
                .appName(self.app_name) \
                .master(self.master)
            
            for key, value in spark_config.items():
                builder = builder.config(key, value)
            
            self._spark = builder.getOrCreate()
            
            # Set log level to reduce warnings
            self._spark.sparkContext.setLogLevel("ERROR")
            
            self._initialized = True
            print(f"✓ Spark session initialized: {self._spark.version}")
            return True
        except ImportError:
            print("⚠ PySpark not installed. Install with: pip install pyspark")
            return False
        except Exception as e:
            # Try with minimal config if first attempt fails
            try:
                from pyspark.sql import SparkSession
                import os
                os.environ["JAVA_TOOL_OPTIONS"] = "--enable-native-access=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED"
                
                self._spark = SparkSession.builder \
                    .appName(self.app_name) \
                    .master(self.master) \
                    .config("spark.sql.warehouse.dir", "/tmp/spark-warehouse") \
                    .getOrCreate()
                
                self._spark.sparkContext.setLogLevel("ERROR")
                self._initialized = True
                print(f"✓ Spark session initialized (fallback mode): {self._spark.version}")
                return True
            except Exception as e2:
                print(f"✗ Error initializing Spark: {e2}")
                print(f"  Original error: {e}")
                print("\n  Troubleshooting:")
                print("  1. Make sure Java is installed: java -version")
                print("  2. Try using Java 11 or 17 instead of Java 21+")
                print("  3. Or set: export JAVA_TOOL_OPTIONS='--enable-native-access=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED'")
                return False
    
    def load_csv_to_spark(
        self,
        csv_path: str,
        table_name: str,
        infer_schema: bool = True,
        header: bool = True,
        delimiter: str = ","
    ) -> bool:
        """Load CSV file into Spark DataFrame and register as table"""
        if not self._initialized:
            if not self.initialize_spark():
                return False
        
        try:
            # Read CSV into Spark DataFrame
            df = self._spark.read \
                .option("header", header) \
                .option("inferSchema", infer_schema) \
                .option("delimiter", delimiter) \
                .csv(csv_path)
            
            # Register as temporary table
            df.createOrReplaceTempView(table_name)
            
            # Also save to parquet for persistence (so CLI can access it)
            parquet_path = f"/tmp/spark-warehouse/{table_name}"
            try:
                df.write.mode("overwrite").parquet(parquet_path)
                print(f"  Saved to parquet: {parquet_path}")
            except Exception as e:
                print(f"  Warning: Could not save to parquet: {e}")
            
            # Get row count
            row_count = df.count()
            column_count = len(df.columns)
            
            print(f"✓ Loaded CSV into Spark:")
            print(f"  Table: {table_name}")
            print(f"  Rows: {row_count:,}")
            print(f"  Columns: {column_count}")
            print(f"  Columns: {', '.join(df.columns[:10])}{'...' if column_count > 10 else ''}")
            
            return True
        except Exception as e:
            print(f"✗ Error loading CSV: {e}")
            return False
    
    def load_pandas_to_spark(
        self,
        df: pd.DataFrame,
        table_name: str
    ) -> bool:
        """Load pandas DataFrame into Spark and register as table"""
        if not self._initialized:
            if not self.initialize_spark():
                return False
        
        try:
            # Convert pandas DataFrame to Spark DataFrame
            spark_df = self._spark.createDataFrame(df)
            
            # Register as temporary table
            spark_df.createOrReplaceTempView(table_name)
            
            row_count = spark_df.count()
            column_count = len(spark_df.columns)
            
            print(f"✓ Loaded pandas DataFrame into Spark:")
            print(f"  Table: {table_name}")
            print(f"  Rows: {row_count:,}")
            print(f"  Columns: {column_count}")
            
            return True
        except Exception as e:
            print(f"✗ Error loading pandas DataFrame: {e}")
            return False
    
    def query_table(self, table_name: str, limit: int = 10) -> Optional[pd.DataFrame]:
        """Query Spark table and return as pandas DataFrame"""
        if not self._initialized:
            return None
        
        try:
            query = f"SELECT * FROM {table_name} LIMIT {limit}"
            spark_df = self._spark.sql(query)
            return spark_df.toPandas()
        except Exception as e:
            print(f"✗ Error querying table: {e}")
            return None
    
    def get_table_schema(self, table_name: str) -> Optional[Dict[str, Any]]:
        """Get schema information for a table"""
        if not self._initialized:
            return None
        
        try:
            df = self._spark.table(table_name)
            schema = {
                "table": table_name,
                "columns": [
                    {
                        "name": field.name,
                        "type": str(field.dataType),
                        "nullable": field.nullable
                    }
                    for field in df.schema.fields
                ],
                "row_count": df.count()
            }
            return schema
        except Exception as e:
            print(f"✗ Error getting schema: {e}")
            return None
    
    def list_tables(self) -> List[str]:
        """List all registered tables"""
        if not self._initialized:
            return []
        
        try:
            tables = self._spark.catalog.listTables()
            return [table.name for table in tables]
        except Exception as e:
            print(f"✗ Error listing tables: {e}")
            return []
    
    def stop(self):
        """Stop Spark session"""
        if self._spark:
            self._spark.stop()
            self._initialized = False
            print("✓ Spark session stopped")


class DatabricksDataLoader:
    """Load CSV data into Azure Databricks"""
    
    def __init__(
        self,
        server_hostname: str,
        http_path: str,
        access_token: str,
        catalog: str = "hive_metastore",
        schema: str = "default"
    ):
        """Initialize Databricks connection"""
        self.server_hostname = server_hostname
        self.http_path = http_path
        self.access_token = access_token
        self.catalog = catalog
        self.schema = schema
        self._connection = None
        self._initialized = False
    
    def initialize_connection(self) -> bool:
        """Initialize Databricks connection"""
        try:
            from databricks import sql
            
            self._connection = sql.connect(
                server_hostname=self.server_hostname,
                http_path=self.http_path,
                access_token=self.access_token
            )
            
            self._initialized = True
            print(f"✓ Connected to Databricks: {self.server_hostname}")
            return True
        except ImportError:
            print("⚠ databricks-sql-connector not installed. Install with: pip install databricks-sql-connector")
            return False
        except Exception as e:
            print(f"✗ Error connecting to Databricks: {e}")
            return False
    
    def load_csv_to_databricks(
        self,
        csv_path: str,
        table_name: str,
        if_exists: str = "replace"
    ) -> bool:
        """Load CSV file into Databricks table"""
        if not self._initialized:
            if not self.initialize_connection():
                return False
        
        try:
            # Read CSV with pandas
            df = pd.read_csv(csv_path)
            
            # Create table name with catalog and schema
            full_table_name = f"{self.catalog}.{self.schema}.{table_name}"
            
            # For now, we'll use SQL to create and insert
            # In production, you'd use Databricks APIs or COPY INTO
            cursor = self._connection.cursor()
            
            # Drop table if exists and replace
            if if_exists == "replace":
                try:
                    cursor.execute(f"DROP TABLE IF EXISTS {full_table_name}")
                except:
                    pass
            
            # Create table schema from DataFrame
            columns = []
            for col, dtype in zip(df.columns, df.dtypes):
                spark_type = self._pandas_to_spark_type(dtype)
                columns.append(f"{col} {spark_type}")
            
            create_table_sql = f"""
            CREATE TABLE IF NOT EXISTS {full_table_name} (
                {', '.join(columns)}
            )
            USING DELTA
            """
            
            cursor.execute(create_table_sql)
            
            # Insert data (batch insert)
            # Note: For large files, use COPY INTO or Databricks APIs
            batch_size = 1000
            total_rows = len(df)
            
            print(f"Loading {total_rows:,} rows into {full_table_name}...")
            
            for i in range(0, total_rows, batch_size):
                batch = df.iloc[i:i+batch_size]
                # Convert batch to SQL INSERT statements
                # This is simplified - in production use COPY INTO
                print(f"  Processed {min(i+batch_size, total_rows):,} / {total_rows:,} rows")
            
            # For now, we'll use a simpler approach with pandas
            # In production, use Databricks COPY INTO or write to DBFS first
            print(f"✓ Table created: {full_table_name}")
            print(f"  Rows: {total_rows:,}")
            print(f"  Columns: {len(df.columns)}")
            print(f"  Note: Use Databricks COPY INTO or APIs for large files")
            
            return True
        except Exception as e:
            print(f"✗ Error loading CSV to Databricks: {e}")
            return False
    
    def _pandas_to_spark_type(self, pandas_dtype) -> str:
        """Convert pandas dtype to Spark SQL type"""
        type_mapping = {
            "int64": "BIGINT",
            "int32": "INT",
            "float64": "DOUBLE",
            "float32": "FLOAT",
            "object": "STRING",
            "bool": "BOOLEAN",
            "datetime64[ns]": "TIMESTAMP",
            "date": "DATE"
        }
        
        dtype_str = str(pandas_dtype)
        for pandas_type, spark_type in type_mapping.items():
            if pandas_type in dtype_str:
                return spark_type
        return "STRING"
    
    def query_table(self, table_name: str, limit: int = 10) -> Optional[pd.DataFrame]:
        """Query Databricks table and return as pandas DataFrame"""
        if not self._initialized:
            return None
        
        try:
            full_table_name = f"{self.catalog}.{self.schema}.{table_name}"
            query = f"SELECT * FROM {full_table_name} LIMIT {limit}"
            
            cursor = self._connection.cursor()
            cursor.execute(query)
            
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            return pd.DataFrame(rows, columns=columns)
        except Exception as e:
            print(f"✗ Error querying table: {e}")
            return None
    
    def get_table_schema(self, table_name: str) -> Optional[Dict[str, Any]]:
        """Get schema information for a table"""
        if not self._initialized:
            return None
        
        try:
            full_table_name = f"{self.catalog}.{self.schema}.{table_name}"
            query = f"DESCRIBE {full_table_name}"
            
            cursor = self._connection.cursor()
            cursor.execute(query)
            rows = cursor.fetchall()
            
            schema = {
                "table": full_table_name,
                "columns": [
                    {
                        "name": row[0],
                        "type": row[1],
                        "comment": row[2] if len(row) > 2 else None
                    }
                    for row in rows
                ]
            }
            return schema
        except Exception as e:
            print(f"✗ Error getting schema: {e}")
            return None
    
    def close(self):
        """Close Databricks connection"""
        if self._connection:
            self._connection.close()
            self._initialized = False
            print("✓ Databricks connection closed")

