"""Data Source Connectors - Azure Databricks, Apache Spark, CSV"""

from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional
import pandas as pd
from pathlib import Path
import os


class DataSourceConnector(ABC):
    """Base class for data source connectors"""
    
    @abstractmethod
    def connect(self, config: Dict[str, Any]) -> bool:
        """Connect to the data source"""
        pass
    
    @abstractmethod
    def read_data(self, query: Optional[str] = None, table: Optional[str] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """Read data from the source"""
        pass
    
    @abstractmethod
    def test_connection(self) -> bool:
        """Test the connection"""
        pass
    
    @abstractmethod
    def get_schema(self, table: Optional[str] = None) -> Dict[str, Any]:
        """Get schema information"""
        pass


class DatabricksConnector(DataSourceConnector):
    """Azure Databricks Connector"""
    
    def __init__(self):
        self.server_hostname: Optional[str] = None
        self.http_path: Optional[str] = None
        self.access_token: Optional[str] = None
        self.connected: bool = False
        self._spark = None
    
    def connect(self, config: Dict[str, Any]) -> bool:
        """Connect to Azure Databricks"""
        try:
            self.server_hostname = config.get("server_hostname")
            self.http_path = config.get("http_path")
            self.access_token = config.get("access_token")
            
            if not all([self.server_hostname, self.http_path, self.access_token]):
                return False
            
            # Try to import databricks-sql-connector
            try:
                from databricks import sql
                
                self._connection = sql.connect(
                    server_hostname=self.server_hostname,
                    http_path=self.http_path,
                    access_token=self.access_token
                )
                self.connected = True
                return True
            except ImportError:
                # If not installed, mark as configured but not connected
                self.connected = False
                return False
            except Exception as e:
                print(f"Connection error: {e}")
                return False
        except Exception as e:
            print(f"Error connecting to Databricks: {e}")
            return False
    
    def read_data(self, query: Optional[str] = None, table: Optional[str] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """Read data from Databricks"""
        if not self.connected:
            raise ConnectionError("Not connected to Databricks")
        
        try:
            if query:
                sql_query = query
            elif table:
                sql_query = f"SELECT * FROM {table}"
            else:
                raise ValueError("Either query or table must be provided")
            
            if limit:
                sql_query = f"{sql_query} LIMIT {limit}"
            
            cursor = self._connection.cursor()
            cursor.execute(sql_query)
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            
            df = pd.DataFrame(rows, columns=columns)
            return df
        except Exception as e:
            raise Exception(f"Error reading data: {e}")
    
    def test_connection(self) -> bool:
        """Test Databricks connection"""
        if not self.connected:
            return False
        try:
            cursor = self._connection.cursor()
            cursor.execute("SELECT 1")
            return True
        except:
            return False
    
    def get_schema(self, table: Optional[str] = None) -> Dict[str, Any]:
        """Get schema information"""
        if not self.connected:
            return {}
        
        try:
            if table:
                query = f"DESCRIBE {table}"
                cursor = self._connection.cursor()
                cursor.execute(query)
                rows = cursor.fetchall()
                schema = {
                    "table": table,
                    "columns": [{"name": row[0], "type": row[1]} for row in rows]
                }
                return schema
            return {}
        except Exception as e:
            return {"error": str(e)}


class SparkConnector(DataSourceConnector):
    """Apache Spark Connector"""
    
    def __init__(self):
        self.master: Optional[str] = None
        self.app_name: Optional[str] = "QuBit"
        self.connected: bool = False
        self._spark = None
        self.warehouse_dir: Optional[str] = None
    
    def connect(self, config: Dict[str, Any]) -> bool:
        """Connect to Apache Spark"""
        try:
            self.master = config.get("master", "local[*]")
            self.app_name = config.get("app_name", "QuBit")
            self.warehouse_dir = config.get("warehouse_dir", "/tmp/spark-warehouse")
            
            # Try to import pyspark
            try:
                from pyspark.sql import SparkSession
                import os
                
                # Set Java options for Java 21+ compatibility
                java_opts = os.environ.get("JAVA_TOOL_OPTIONS", "")
                if "--enable-native-access=ALL-UNNAMED" not in java_opts:
                    os.environ["JAVA_TOOL_OPTIONS"] = f"{java_opts} --enable-native-access=ALL-UNNAMED --add-opens=java.base/java.lang=ALL-UNNAMED --add-opens=java.base/java.lang.invoke=ALL-UNNAMED".strip()
                
                # Use getOrCreate to potentially reuse existing session
                # This allows access to tables loaded by scripts
                builder = SparkSession.builder \
                    .appName(self.app_name) \
                    .master(self.master) \
                    .config("spark.sql.warehouse.dir", self.warehouse_dir) \
                    .config("spark.driver.extraJavaOptions", "-Djava.security.manager=allow --add-opens=java.base/java.lang=ALL-UNNAMED")
                
                # Try to get existing session first
                try:
                    # Check if there's an active SparkContext
                    from pyspark import SparkContext
                    sc = SparkContext._active_spark_context
                    if sc is not None:
                        # Use existing SparkContext
                        self._spark = SparkSession(sc)
                        print(f"✓ Connected to existing Spark session")
                    else:
                        # Create new session
                        self._spark = builder.getOrCreate()
                        print(f"✓ Created new Spark session")
                except Exception as e:
                    # Fallback: create new session with minimal config
                    try:
                        # Try without security manager config
                        builder_minimal = SparkSession.builder \
                            .appName(self.app_name) \
                            .master(self.master) \
                            .config("spark.sql.warehouse.dir", self.warehouse_dir)
                        self._spark = builder_minimal.getOrCreate()
                        print(f"✓ Created new Spark session (minimal config)")
                    except Exception as e2:
                        print(f"⚠ Could not initialize Spark: {e2}")
                        print(f"  Note: Data may still be accessible from parquet files")
                        # Mark as configured but not fully connected
                        # We can still read from parquet using pandas fallback
                        self.connected = False
                        return False
                
                # Set log level to reduce warnings
                try:
                    self._spark.sparkContext.setLogLevel("ERROR")
                except:
                    pass
                
                self.connected = True
                return True
            except ImportError:
                # If not installed, mark as configured but not connected
                self.connected = False
                return False
            except Exception as e:
                print(f"Connection error: {e}")
                print(f"  Note: You can still read data from parquet files using pandas")
                # Mark as configured but not connected
                self.connected = False
                return False
        except Exception as e:
            print(f"Error connecting to Spark: {e}")
            return False
    
    def read_data(self, query: Optional[str] = None, table: Optional[str] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """Read data from Spark (with pandas fallback if Spark not connected)"""
        # If Spark is not connected, try to read from parquet using pandas
        if not self.connected:
            if table:
                parquet_path = f"{self.warehouse_dir}/{table}"
                # Check if it's a directory or file
                import os
                parquet_file = f"{parquet_path}/data.parquet"
                if os.path.exists(parquet_file):
                    # Read using pandas
                    print(f"⚠ Spark not connected, reading from parquet using pandas...")
                    try:
                        df = pd.read_parquet(parquet_file)
                        if limit:
                            df = df.head(limit)
                        print(f"✓ Loaded {len(df)} rows from parquet")
                        return df
                    except Exception as e:
                        raise ValueError(f"Could not read parquet file: {e}")
                elif os.path.exists(parquet_path) and os.path.isdir(parquet_path):
                    # Try to read directory of parquet files
                    try:
                        df = pd.read_parquet(parquet_path)
                        if limit:
                            df = df.head(limit)
                        print(f"✓ Loaded {len(df)} rows from parquet directory")
                        return df
                    except Exception as e:
                        raise ValueError(f"Could not read parquet directory: {e}")
                else:
                    raise ConnectionError(f"Not connected to Spark and parquet not found at {parquet_path}")
            else:
                raise ConnectionError("Not connected to Spark and no table specified")
        
        # If Spark is connected, use it
        try:
            if query:
                df_spark = self._spark.sql(query)
            elif table:
                # Try to read from table first (temporary view)
                try:
                    df_spark = self._spark.read.table(table)
                except:
                    # If table doesn't exist, try reading from parquet
                    parquet_path = f"{self.warehouse_dir}/{table}"
                    try:
                        df_spark = self._spark.read.parquet(parquet_path)
                        # Register it as a view for future use
                        df_spark.createOrReplaceTempView(table)
                    except:
                        raise ValueError(f"Table '{table}' not found in Spark session or parquet storage at {parquet_path}")
            else:
                raise ValueError("Either query or table must be provided")
            
            if limit:
                df_spark = df_spark.limit(limit)
            
            # Convert to pandas
            df = df_spark.toPandas()
            return df
        except Exception as e:
            raise Exception(f"Error reading data: {e}")
    
    def test_connection(self) -> bool:
        """Test Spark connection"""
        if not self.connected:
            return False
        try:
            self._spark.sql("SELECT 1").show()
            return True
        except:
            return False
    
    def get_schema(self, table: Optional[str] = None) -> Dict[str, Any]:
        """Get schema information"""
        if not self.connected:
            # Fallback to pandas if Spark not connected
            if table:
                parquet_path = f"{self.warehouse_dir}/{table}"
                import os
                parquet_file = f"{parquet_path}/data.parquet"
                if os.path.exists(parquet_file):
                    try:
                        df = pd.read_parquet(parquet_file)
                        schema = {
                            "table": table,
                            "columns": [{"name": col, "type": str(dtype)} for col, dtype in df.dtypes.items()],
                            "row_count": len(df)
                        }
                        return schema
                    except Exception as e:
                        return {"error": f"Could not read parquet: {e}"}
                elif os.path.exists(parquet_path) and os.path.isdir(parquet_path):
                    try:
                        df = pd.read_parquet(parquet_path)
                        schema = {
                            "table": table,
                            "columns": [{"name": col, "type": str(dtype)} for col, dtype in df.dtypes.items()],
                            "row_count": len(df)
                        }
                        return schema
                    except Exception as e:
                        return {"error": f"Could not read parquet: {e}"}
            return {}
        
        try:
            if table:
                # Try to read from table first
                try:
                    df = self._spark.read.table(table)
                except:
                    # Try reading from parquet
                    parquet_path = f"{self.warehouse_dir}/{table}"
                    try:
                        df = self._spark.read.parquet(parquet_path)
                        # Register it as a view
                        df.createOrReplaceTempView(table)
                    except:
                        return {"error": f"Table '{table}' not found"}
                
                schema = {
                    "table": table,
                    "columns": [{"name": field.name, "type": str(field.dataType)} for field in df.schema.fields],
                    "row_count": df.count()
                }
                return schema
            return {}
        except Exception as e:
            return {"error": str(e)}
    
    def list_tables(self) -> List[str]:
        """List all available tables"""
        tables = []
        
        # If Spark is connected, get tables from catalog
        if self.connected:
            try:
                spark_tables = self._spark.catalog.listTables()
                tables.extend([table.name for table in spark_tables])
            except:
                pass
        
        # Also check for parquet files in warehouse directory
        import os
        if os.path.exists(self.warehouse_dir):
            for item in os.listdir(self.warehouse_dir):
                item_path = os.path.join(self.warehouse_dir, item)
                # Check if it's a directory with parquet files
                if os.path.isdir(item_path):
                    parquet_file = os.path.join(item_path, "data.parquet")
                    if os.path.exists(parquet_file):
                        if item not in tables:
                            tables.append(item)
        
        return tables


class CSVConnector(DataSourceConnector):
    """CSV File Connector"""
    
    def __init__(self):
        self.file_path: Optional[str] = None
        self.connected: bool = False
        self._df: Optional[pd.DataFrame] = None
    
    def connect(self, config: Dict[str, Any]) -> bool:
        """Load CSV file"""
        try:
            file_path = config.get("file_path")
            if not file_path:
                return False
            
            if not Path(file_path).exists():
                return False
            
            self.file_path = file_path
            self._df = pd.read_csv(file_path)
            self.connected = True
            return True
        except Exception as e:
            print(f"Error loading CSV: {e}")
            return False
    
    def read_data(self, query: Optional[str] = None, table: Optional[str] = None, limit: Optional[int] = None) -> pd.DataFrame:
        """Read data from CSV"""
        if not self.connected or self._df is None:
            raise ConnectionError("CSV not loaded")
        
        df = self._df.copy()
        
        if limit:
            df = df.head(limit)
        
        return df
    
    def test_connection(self) -> bool:
        """Test CSV connection"""
        return self.connected and self._df is not None
    
    def get_schema(self, table: Optional[str] = None) -> Dict[str, Any]:
        """Get schema information"""
        if not self.connected or self._df is None:
            return {}
        
        schema = {
            "file": self.file_path,
            "rows": len(self._df),
            "columns": len(self._df.columns),
            "column_info": [
                {
                    "name": col,
                    "type": str(self._df[col].dtype),
                    "nulls": int(self._df[col].isna().sum())
                }
                for col in self._df.columns
            ]
        }
        return schema

