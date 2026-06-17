from __future__ import annotations

import os
import sys

from neo4j import GraphDatabase

from mapper import UnsupportedQueryError
from pipeline import answer


NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "testtest")


def main(argv: list[str]) -> int:
    """Parse argv, route the question, pretty-print rows."""
    
    # 1. التحقق من وجود السؤال في المدخلات
    if len(argv) < 2:
        print("Usage: python cli.py <question_text>")
        return 2

    question = argv[1]
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))

    try:
        # 2. تشغيل الـ pipeline
        rows = answer(driver, question)
        
        # 3. طباعة النتائج
        if not rows:
            print("(no results)")
        else:
            for row in rows:
                # طباعة القيم الموجودة في الصف (افتراض أن row هو dict أو list)
                print(row)
        return 0

    except UnsupportedQueryError as e:
        # 4. التعامل مع الأخطاء غير المدعومة
        print(f"Unsupported query: {e}", file=sys.stderr)
        return 1
        
    except Exception as e:
        # التعامل مع أي أخطاء أخرى
        print(f"Error: {e}", file=sys.stderr)
        return 2

    finally:
        # 5. إغلاق الاتصال
        driver.close()


if __name__ == "__main__":
    sys.exit(main(sys.argv))