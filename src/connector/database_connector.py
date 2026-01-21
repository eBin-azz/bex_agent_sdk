"""
数据库连接器模块
提供数据库连接工厂和连接器类
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, Optional, Union
import mysql.connector
from mysql.connector import Error
import logging


class DatabaseConnector(ABC):
    """数据库连接器抽象基类"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化连接器
        
        Args:
            config: 数据库连接配置字典
        """
        self.config = config
        self.connection = None
        self.logger = logging.getLogger(self.__class__.__name__)
    
    @abstractmethod
    def connect(self) -> bool:
        """建立数据库连接"""
        pass
    
    @abstractmethod
    def disconnect(self):
        """关闭数据库连接"""
        pass
    
    @abstractmethod
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Any:
        """执行查询语句"""
        pass
    
    @abstractmethod
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """执行更新语句（INSERT、UPDATE、DELETE）"""
        pass
    
    @abstractmethod
    def is_connected(self) -> bool:
        """检查连接状态"""
        pass
    
    def __enter__(self):
        """上下文管理器入口"""
        self.connect()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """上下文管理器退出"""
        self.disconnect()


class MySQLConnector(DatabaseConnector):
    """MySQL数据库连接器"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        初始化MySQL连接器
        
        Args:
            config: MySQL连接配置，包含以下键值：
                - host: 数据库主机地址
                - port: 端口号，默认3306
                - user: 用户名
                - password: 密码
                - database: 数据库名称
                - charset: 字符集，默认utf8mb4
                - autocommit: 自动提交，默认True
        """
        super().__init__(config)
        
        # 设置默认值
        self.config.setdefault('port', 3306)
        self.config.setdefault('charset', 'utf8mb4')
        self.config.setdefault('autocommit', True)
    
    def connect(self) -> bool:
        """
        建立MySQL连接
        
        Returns:
            bool: 连接成功返回True，失败返回False
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.config['host'],
                port=self.config['port'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database'],
                charset=self.config['charset'],
                autocommit=self.config['autocommit']
            )
            
            if self.connection.is_connected():
                self.logger.info(f"成功连接到MySQL数据库: {self.config['host']}:{self.config['port']}/{self.config['database']}")
                return True
            else:
                self.logger.error("MySQL连接失败")
                return False
                
        except Error as e:
            self.logger.error(f"MySQL连接错误: {e}")
            return False
    
    def disconnect(self):
        """关闭MySQL连接"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            self.logger.info("MySQL连接已关闭")
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Any:
        """
        执行查询语句
        
        Args:
            query: SQL查询语句
            params: 查询参数
            
        Returns:
            查询结果列表
        """
        if not self.is_connected():
            raise ConnectionError("数据库未连接")
        
        try:
            cursor = self.connection.cursor(dictionary=True)
            cursor.execute(query, params)
            result = cursor.fetchall()
            cursor.close()
            
            self.logger.debug(f"查询执行成功: {query}")
            return result
            
        except Error as e:
            self.logger.error(f"查询执行失败: {e}")
            raise
    
    def execute_update(self, query: str, params: Optional[tuple] = None) -> int:
        """
        执行更新语句（INSERT、UPDATE、DELETE）
        
        Args:
            query: SQL更新语句
            params: 更新参数
            
        Returns:
            int: 影响的行数
        """
        if not self.is_connected():
            raise ConnectionError("数据库未连接")
        
        try:
            cursor = self.connection.cursor()
            cursor.execute(query, params)
            
            if not self.config['autocommit']:
                self.connection.commit()
            
            affected_rows = cursor.rowcount
            cursor.close()
            
            self.logger.debug(f"更新执行成功，影响行数: {affected_rows}")
            return affected_rows
            
        except Error as e:
            if not self.config['autocommit']:
                self.connection.rollback()
            self.logger.error(f"更新执行失败: {e}")
            raise
    
    def is_connected(self) -> bool:
        """
        检查MySQL连接状态
        
        Returns:
            bool: 连接正常返回True，否则返回False
        """
        return self.connection is not None and self.connection.is_connected()


class DatabaseConnectorFactory:
    """数据库连接器工厂"""
    
    # 支持的数据库类型
    SUPPORTED_DATABASES = ['mysql']
    
    @staticmethod
    def create_connector(db_type: str, config: Dict[str, Any]) -> DatabaseConnector:
        """
        创建数据库连接器
        
        Args:
            db_type: 数据库类型，目前支持 'mysql'
            config: 数据库连接配置
            
        Returns:
            DatabaseConnector: 数据库连接器实例
            
        Raises:
            ValueError: 当数据库类型不被支持时
        """
        if db_type not in DatabaseConnectorFactory.SUPPORTED_DATABASES:
            raise ValueError(f"不支持的数据库类型: {db_type}. 支持的类型: {DatabaseConnectorFactory.SUPPORTED_DATABASES}")
        
        if db_type == 'mysql':
            return MySQLConnector(config)
        
    @staticmethod
    def create_mysql_connector(
        host: str,
        user: str,
        password: str,
        database: str,
        port: int = 3306,
        charset: str = 'utf8mb4',
        autocommit: bool = True
    ) -> MySQLConnector:
        """
        便捷方法：创建MySQL连接器
        
        Args:
            host: 数据库主机地址
            user: 用户名
            password: 密码
            database: 数据库名称
            port: 端口号，默认3306
            charset: 字符集，默认utf8mb4
            autocommit: 自动提交，默认True
            
        Returns:
            MySQLConnector: MySQL连接器实例
        """
        config = {
            'host': host,
            'port': port,
            'user': user,
            'password': password,
            'database': database,
            'charset': charset,
            'autocommit': autocommit
        }
        return MySQLConnector(config)


# 使用示例
if __name__ == "__main__":
    # 配置日志
    logging.basicConfig(level=logging.INFO)
    
    # 使用工厂创建MySQL连接器
    mysql_config = {
        'host': 'localhost',
        'user': 'root',
        'password': '',
        'database': 'test'
    }
    
    # 方式1：使用工厂方法
    connector = DatabaseConnectorFactory.create_connector('mysql', mysql_config)
    
    # 方式2：使用便捷方法
    # connector = DatabaseConnectorFactory.create_mysql_connector(
    #     host='localhost',
    #     user='your_username',
    #     password='your_password',
    #     database='your_database'
    # )
    
    # 使用上下文管理器
    try:
        with connector:
            # 执行查询
            results = connector.execute_query("SELECT * FROM ads_ks_search_prod_device_user_ssid_core_metric_aggr_1d LIMIT 10")
            print(f"查询结果: {results}")
    except Exception as e:
        print(f"数据库操作错误: {e}")
