import json
from pyvis.network import Network
from neo4j import GraphDatabase
 
# -----------------------------------------------------------
#  NEO4J SETTINGS  (update password!)
# -----------------------------------------------------------
URI = "https://api.neo4j.io"
URI = "neo4j://127.0.0.1:7687"
USER = "neo4j"
PASSWORD = "P75Z9DmcHs7DRX1HUG8O4Rc54hWIuY_2dHaV2Hi0gS8"
PASSWORD = "HN#@46IDHSC#*@"
driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), encrypted=False)

with driver.session() as session:
    result = session.run("""
        MATCH (c:Customer {ucn_id: 'UCN-1000'})-[:HAS_AGREEMENT]->(m)
        RETURN m.agreement_id AS agreement
    """)
    for row in result:
        print(row["agreement"])

# Extract Pricing text for agreements for a customer UCN-1000 
with driver.session() as session:
    result = session.run("""
        MATCH (c:Customer {ucn_id: 'UCN-1000'})-[:HAS_AGREEMENT]->(m)-[:HAS_CLAUSE]->(p)
        RETURN m.agreement_id AS agreement, m.introduction_text AS pricing_text
    """)
    for row in result:
        print(f"Agreement: {row['agreement']}, Pricing Text: {row['pricing_text']}")