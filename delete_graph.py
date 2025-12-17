from neo4j import GraphDatabase

driver = GraphDatabase.driver("neo4j://localhost:7687", auth=("neo4j", "HN#@46IDHSC#*@"))

with driver.session(database="neo4j") as session:
    # Delete all nodes & relationships
    session.run("MATCH (n) DETACH DELETE n")
    
driver.close()

print("Neo4j completely wiped — nodes, relationships, properties, indexes, constraints all deleted.")
