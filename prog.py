import oracledb

def connect_to_db():
    print("Welcome to Oracle Metadata Explorer!")
    print("-----------------------------------")
    username = input("Enter username: ")
    password = input("Enter password: ")
    service_name = input("Enter service name (e.g. localhost/orclpdb): ")

    try:
        connection = oracledb.connect(user=username, password=password, dsn=service_name)
        print("\n Connected successfully!\n")
        return connection
    except Exception as e:
        print(" Connection failed:", e)
        return None


def show_main_menu():
    print("Select the object type you want to view:")
    print("1. Tables")
    print("2. Views")
    print("3. Sequences")
    print("4. Users")
    print("5. Exit")
    return input("Enter option number: ")


def list_objects(cursor, object_type):
    view_map = {
        "1": ("TABLE", "USER_TABLES", "TABLE_NAME"),
        "2": ("VIEW", "USER_VIEWS", "VIEW_NAME"),
        "3": ("SEQUENCE", "USER_SEQUENCES", "SEQUENCE_NAME"),
        "4": ("USER", "ALL_USERS", "USERNAME"),
    }

    label, view, column = view_map[object_type]

    cursor.execute(f"SELECT {column} FROM {view} ORDER BY {column}")
    rows = cursor.fetchall()

    if not rows:
        print(f"No {label.lower()}s found.\n")
        return None

    print(f"\nAvailable {label}s:")
    for i, row in enumerate(rows, 1):
        print(f"{i}. {row[0]}")

    choice = input(f"\nSelect a {label.lower()} number (or 'b' to go back): ")
    if choice.lower() == 'b':
        return None
    try:
        return rows[int(choice) - 1][0]
    except:
        print("Invalid choice.")
        return None


def show_table_metadata(cursor, table_name):
    while True:
        print(f"\nYou selected: {table_name}")
        print("Choose what to view:")
        print("1. Columns")
        print("2. Constraints")
        print("3. Indexes")
        print("4. Back to main menu")

        choice = input("Enter option number: ")

        if choice == "1":
            cursor.execute("""
                SELECT column_name, data_type, data_length, nullable
                FROM user_tab_columns
                WHERE table_name = :tbl
            """, {"tbl": table_name})
            rows = cursor.fetchall()
            print("\nColumns:")
            for col in rows:
                print(f"{col[0]:<25} {col[1]:<15} {col[2]:<10} Nullable: {col[3]}")
        elif choice == "2":
            cursor.execute("""
                SELECT constraint_name, constraint_type
                FROM user_constraints
                WHERE table_name = :tbl
            """, {"tbl": table_name})
            rows = cursor.fetchall()
            print("\nConstraints:")
            for r in rows:
                print(f"{r[0]} ({r[1]})")
        elif choice == "3":
            cursor.execute("""
                SELECT index_name, uniqueness
                FROM user_indexes
                WHERE table_name = :tbl
            """, {"tbl": table_name})
            rows = cursor.fetchall()
            print("\nIndexes:")
            for r in rows:
                print(f"{r[0]} - {r[1]}")
        elif choice == "4":
            break
        else:
            print("Invalid option. Try again.")


def main():
    conn = connect_to_db()
    if not conn:
        return

    cursor = conn.cursor()

    while True:
        option = show_main_menu()
        if option == "5":
            print("Goodbye!")
            break
        elif option in ["1", "2", "3", "4"]:
            obj_name = list_objects(cursor, option)
            if obj_name and option == "1":
                show_table_metadata(cursor, obj_name)
        else:
            print("Invalid option. Try again.")

    cursor.close()
    conn.close()


if __name__ == "__main__":
    main()
