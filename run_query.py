import json
from pyvis.network import Network
from neo4j import GraphDatabase
 
# -----------------------------------------------------------
#  NEO4J SETTINGS 
# -----------------------------------------------------------
import configparser

config = configparser.ConfigParser()
config.read('configs/config.ini')

URI = config['NEO4J']['URI']
USER = config['NEO4J']['USER']
PASSWORD = config['NEO4J']['PASSWORD']

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), encrypted=False)

# with driver.session() as session:
#     result = session.run("""
#         MATCH (c:Customer {ucn_id: 'UCN-1000'})-[:HAS_AGREEMENT]->(m)
#         RETURN m.agreement_id AS agreement
#     """)
#     for row in result:
#         print(row["agreement"])

# # Extract Pricing text for agreements for a customer UCN-1000 
# with driver.session() as session:
#     result = session.run("""
#         MATCH (c:Customer {ucn_id: 'UCN-1000'})-[:HAS_AGREEMENT]->(m)-[:HAS_CLAUSE]->(p)
#         RETURN m.agreement_id AS agreement, m.introduction_text AS pricing_text
#     """)
#     for row in result:
#         print(f"Agreement: {row['agreement']}, Pricing Text: {row['pricing_text']}")
    

QUERY = """
/* Banner Health – current Term & Termination clause */
MATCH (c:Customer {name: $customer_name})
      -[:HAS_AGREEMENT]->(a:Agreement)
      -[:HAS_CLAUSE]->(tc:Clause)
WHERE toLower(tc.title) CONTAINS $clause_filter

MATCH (tc)-[:CURRENT_VERSION]->(cv:ClauseVersion)

WITH
  c.name         AS customer,
  a.agreement_id AS agreement_id,
  a.record_no AS record_number,
  a.filename AS agreement_filename,
  cv.clause_text AS banner_clause_text

/* DePuy Joint Reconstruction – template clause */
MATCH (tmpl:Template {name: $template_name})
      -[:HAS_CLAUSE]->(tcl:Clause)
WHERE tcl.clause_id = $template_clause_id
MATCH (tcl)-[:CURRENT_VERSION]->(tver:ClauseVersion)

RETURN
  customer,
  agreement_id,
  record_number,
  agreement_filename,
  banner_clause_text,
  tver.clause_text AS depuy_template_clause
"""
def fetch_term_clauses():
    with driver.session(database="neo4j") as session:
        result = session.run(
            QUERY,
            customer_name="Banner Health",
            clause_filter="term",
            template_name="DePuy Joint Reconstruction",
            template_clause_id="CL-Termination-JR"
        )

        rows = []
        for record in result:
            rows.append({
                "customer": record["customer"],
                "agreement_id": record["agreement_id"],
                "record_number": record["record_number"],
                "agreement_filename": record["agreement_filename"],
                "banner_term_clause": record["banner_clause_text"],
                "depuy_template_clause": record["depuy_template_clause"]
            })

        return rows
    
if __name__ == "__main__":
    clauses = fetch_term_clauses()
    for c in clauses:
        print("\n==============================")
        print(f"Customer: {c['customer']}")
        print(f"Agreement: {c['agreement_id']}")
        print(f"Record No.: {c['record_number']}")
        print(f"Filename: {c['agreement_filename']}")
        print("\n--- Banner Health Term Clause ---")
        print(c["banner_term_clause"])
        print("\n--- DePuy Template Clause ---")
        print(c["depuy_template_clause"])
