import os
import sys
from dotenv import load_dotenv
from neo4j import GraphDatabase, exceptions

# Reconfigure stdout for UTF-8 in Windows terminal
sys.stdout.reconfigure(encoding='utf-8')

load_dotenv()

def main():
    print("=" * 60)
    print("BƯỚC 7: KIỂM TRA KẾT NỐI NEO4J")
    print("=" * 60)

    # 1. Read config from .env
    uri = os.getenv("NEO4J_URI", "bolt://localhost:7687")
    user = os.getenv("NEO4J_USER", os.getenv("NEO4J_USERNAME", "neo4j"))
    password = os.getenv("NEO4J_PASSWORD")
    database = os.getenv("NEO4J_DATABASE", os.getenv("NEO4J_DB", "neo4j"))

    print(f"\n[1] Đọc cấu hình kết nối:")
    print(f"  - URI:      {uri}")
    print(f"  - Username: {user}")
    print(f"  - Password: {'******' if password else '[MISSING]'}")
    print(f"  - Database: {database}")

    if not password:
        print("\n[ERROR] NEO4J_PASSWORD chưa được thiết lập trong file .env!")
        print("\n============================================================")
        print("KẾT QUẢ BƯỚC 7: [FAIL]")
        print("Neo4j connection: FAIL (Thiếu password)")
        print("============================================================")
        sys.exit(1)

    driver = None
    try:
        # 2. Open Driver
        print(f"\n[2] Đang kết nối tới Neo4j...")
        driver = GraphDatabase.driver(uri, auth=(user, password))

        # 3. Verify Connectivity
        driver.verify_connectivity()
        print("  -> Connectivity: OK (Đã kết nối thành công tới Neo4j server)")

        # 4. Run simple query to test database read operations
        print(f"\n[3] Đang chạy query kiểm tra trên database '{database}'...")
        with driver.session(database=database) as session:
            result = session.run("RETURN 1 AS test_val, datetime() AS current_time")
            record = result.single()
            test_val = record["test_val"]
            current_time = record["current_time"]
            print(f"  -> Executed Query: 'RETURN 1' -> Result = {test_val}")
            print(f"  -> Server Time: {current_time}")

            # Try to get Neo4j version / Edition
            try:
                ver_res = session.run("CALL dbms.components() YIELD name, versions, edition RETURN name, versions[0] AS version, edition")
                ver_rec = ver_res.single()
                if ver_rec:
                    print(f"  -> Server Info: {ver_rec['name']} v{ver_rec['version']} ({ver_rec['edition']} Edition)")
            except Exception:
                pass

        print("\n" + "=" * 60)
        print("BÁO CÁO KẾT QUẢ KẾT NỐI NEO4J:")
        print("=" * 60)
        print(f"  - Connection Status: PASS")
        print(f"  - Database đang sử dụng: {database}")
        print(f"  - Trạng thái: Kết nối hoàn toàn sẵn sàng cho Bước 8 Import")
        print("=" * 60)
        print("\nNeo4j connection: PASS")

    except exceptions.ServiceUnavailable as err:
        print("\n" + "=" * 60)
        print("BÁO CÁO KẾT QUẢ KẾT NỐI NEO4J:")
        print("=" * 60)
        print(f"  - Connection Status: FAIL")
        print(f"  - Lỗi cụ thể: ServiceUnavailable - Không thể kết nối tới server Neo4j tại {uri}.")
        print(f"  - Chi tiết lỗi: {err}")
        print("=" * 60)
        print("\nNeo4j connection: FAIL")

    except exceptions.AuthError as err:
        print("\n" + "=" * 60)
        print("BÁO CÁO KẾT QUẢ KẾT NỐI NEO4J:")
        print("=" * 60)
        print(f"  - Connection Status: FAIL")
        print(f"  - Lỗi cụ thể: AuthError - Sai Username hoặc Password.")
        print(f"  - Chi tiết lỗi: {err}")
        print("=" * 60)
        print("\nNeo4j connection: FAIL")

    except Exception as err:
        print("\n" + "=" * 60)
        print("BÁO CÁO KẾT QUẢ KẾT NỐI NEO4J:")
        print("=" * 60)
        print(f"  - Connection Status: FAIL")
        print(f"  - Lỗi cụ thể: {err}")
        print("=" * 60)
        print("\nNeo4j connection: FAIL")

    finally:
        # 5. Properly close driver
        if driver:
            driver.close()
            print("  [INFO] Đã đóng Neo4j driver an toàn.")

if __name__ == "__main__":
    main()
