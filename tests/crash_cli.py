"""仅测试子进程使用，在真实 CLI 的两个事务边界直接退出。"""
import json
import os
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import pilot

BEFORE_COMMIT = 81
AFTER_COMMIT = 82


class CrashConnection(sqlite3.Connection):
    """保留真实加密写入，在 SQLite 提交前模拟进程消失。"""

    def execute(self, sql, parameters=()):
        """执行原 SQL，仅在快照替换成功后中断进程。"""
        cursor = super().execute(sql, parameters)
        if sql.startswith("REPLACE INTO vault"):
            os._exit(BEFORE_COMMIT)
        return cursor


def connect(path):
    """用真实文件连接运行本地事务。"""
    return CrashConnection(path)


def lose_reply(message):
    """仅在事务成功返回修订号后丢弃输出，失败信息正常显示。"""
    if "rev" in json.loads(message):
        os._exit(AFTER_COMMIT)
    print(message)


if __name__ == "__main__":
    if sys.argv[1] == "before":
        sqlite3.connect = connect
    elif sys.argv[1] == "after":
        pilot.print = lose_reply
    sys.exit(pilot.main())
