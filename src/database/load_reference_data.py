def load_reference_data(db):
    """Insert the fictional reference values documented in the data dictionary."""
    for table, entries in (
        ("departments", (("OPS", "Operations"), ("FIN", "Finance"), ("ENG", "Engineering"), ("MKT", "Marketing"))),
        ("expense_categories", (("SOFTWARE", "Software"), ("SUPPLIES", "Office supplies"), ("TRAVEL", "Travel"), ("SERVICES", "Professional services"))),
        ("vendors", (("V001", "Example Dispatch Systems"), ("V002", "Example Paper Supply"), ("V003", "Example Travel Desk"), ("V004", "Example Advisory Studio"))),
        ("payment_methods", (("CARD", "Corporate card"), ("TRANSFER", "Bank transfer"), ("CHECK", "Check"), ("CASH", "Cash"))),
    ):
        db.executemany(f"INSERT INTO {table} VALUES (?, ?) ON CONFLICT DO NOTHING", entries)
