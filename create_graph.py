import json
from pyvis.network import Network
from neo4j import GraphDatabase
import configparser
# -----------------------------------------------------------
#  NEO4J SETTINGS  (update password!)
# -----------------------------------------------------------
config = configparser.ConfigParser()
config.read('configs/config.ini')

URI = config['NEO4J']['URI']
USER = config['NEO4J']['USER']
PASSWORD = config['NEO4J']['PASSWORD']

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), encrypted=False)
 
# -----------------------------------------------------------
#  FULL JSON DATA
# -----------------------------------------------------------
with open("graph.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# # -----------------------------------------------------------
# CLEAN HELPERS (for Neo4j)
# -----------------------------------------------------------

def clean_metadata(md: dict) -> dict:
    safe = {}
    for k, v in md.items():
        if isinstance(v, list):
            safe[k] = ", ".join(v)
        else:
            safe[k] = v
    return safe
 
def clean_version(ver: dict) -> dict:
    allowed = ["version_id", "created_by", "change_type", "clause_text", "effective_date"]
    return {k: str(ver.get(k)) for k in allowed if k in ver}
 
# -----------------------------------------------------------
# NEO4J INGEST LOGIC
# -----------------------------------------------------------
def create_graph(session_data):
    with driver.session(database="neo4j") as session:
        # customers
        for cust in session_data.get("customers", []):
            session.run(
                "MERGE (c:Customer {ucn_id:$ucn_id}) "
                "SET c.name=$name, c.type=$type, c.ucn=$ucn",
                {
                    "ucn_id": cust["ucn_id"],
                    "name": cust["name"],
                    "type": cust["type"],
                    "ucn": cust["ucn"]
                }
            )

            # children
            for ch in cust.get("children", []):
                session.run(
                    "MERGE (cc:ChildCustomer {ucn_id:$ucn_id}) "
                    "SET cc.name=$name, cc.type=$type, cc.ucn=$ucn "
                    "WITH cc MATCH (c:Customer {ucn_id:$parent}) "
                    "MERGE (c)-[:HAS_CHILD]->(cc)",
                    {
                        "ucn_id": ch["ucn_id"],
                        "name": ch["name"],
                        "type": ch["type"],
                        "ucn": ch["ucn"],
                        "parent": cust["ucn_id"]
                    }
                )

            # agreements
            ag_all = cust.get("agreements", {})

            for ma in ag_all.get("master_agreements", []):
                create_agreement(session, ma, parent_ucn=cust["ucn_id"])

            for pa in ag_all.get("product_agreements", []):
                create_agreement(session, pa, parent_ucn=cust["ucn_id"])

        # templates
        for template in session_data.get("templates", {}):
            session.run(
                "MERGE (t:Template {template_id:$tid}) "
                "SET t.name=$name, "
                "t.type=$type ",
                {
                    "tid": template.get("template_id"),
                    "name": template.get("name"),
                    "type": template.get("type"),
                }
            )
            # template clauses
            for cl in template.get("clauses", []):
                create_clause_template(session, template["template_id"], cl)
                
            
def create_agreement(session, ag, parent_ucn: str):
    session.run(
        "MERGE (a:Agreement {agreement_id:$id}) "
        "SET a.title=$title, "
        "    a.type=$type, "
        "    a.record_no=$record_no, "
        "    a.filename=$filename, "
        "    a.container_id=$cid, "
        "    a.introduction_text=$intro, "
        "    a.template_relationships=$template_relationships "
        "WITH a "
        "MATCH (c:Customer {ucn_id:$ucn}) "
        "MERGE (c)-[:HAS_AGREEMENT]->(a)",
        {
            "id": ag["agreement_id"],
            "title": ag.get("title"),
            "type": ag.get("type", "Agreement"),
            "record_no": ag.get("record_no"),
            "filename": ag.get("filename"),
            "cid": ag.get("container_id"),
            "intro": ag.get("introduction_text"),
            "template_relationships": ag.get("template_relationships"),
            "ucn": parent_ucn
        }
    )

    # metadata
    if "metadata" in ag:
        md = clean_metadata(ag["metadata"])
        session.run(
            "MERGE (m:Metadata {agreement_id:$id}) "
            "SET m += $md "
            "WITH m "
            "MATCH (a:Agreement {agreement_id:$id}) "
            "MERGE (a)-[:HAS_METADATA]->(m)",
            {
                "id": ag["agreement_id"], 
                "md": md
            }
        )

    # clauses
    for cl in ag.get("clauses", []):
        create_clause(session, ag["agreement_id"], cl)

    # amendments
    for amd in ag.get("amendments", []):
        create_amendment(session, ag["agreement_id"], amd)
        
    # notices
    for notice in ag.get("notices", []):
        create_notice(session, ag["agreement_id"], notice)

    # product → master relationships
    for parent in ag.get("master_relationships", []):
        session.run(
            "MATCH (child:Agreement {agreement_id:$child}) "
            "MATCH (parent:Agreement {agreement_id:$parent}) "
            "MERGE (child)-[:RELATED_TO]->(parent)",
            {
                "child": ag["agreement_id"], 
                "parent": parent
            }
        )

    # agreement template relationships
    session.run(
        "MATCH (a:Agreement {agreement_id:$ag}) "
        "MATCH (t:Template {template_id:$tid}) "
        "MERGE (a)-[:BASED_ON_TEMPLATE]->(t)",
        {
            "ag": ag["agreement_id"], 
            "tid": ag.get("template_relationships", "")
        }
    )
    
def create_notice(session, ag_id, notice):
    session.run(
        "MERGE (nt:Notice {notice_id:$id}) "
        "SET nt.parent_id=$parent, "
        "    nt.effective_date=$eff, "
        "    nt.introduction_text=$intro, "
        "    nt.filename=$filename "
        "WITH nt MATCH (a:Agreement {agreement_id:$ag}) "
        "MERGE (a)-[:HAS_NOTICE]->(nt)",
        {
            "id": notice["notice_id"], 
            "parent": notice.get("parent_id"),
            "eff": notice.get("effective_date"), 
            "intro": notice.get("introduction_text"),
            "filename": notice.get("filename"),
            "ag": ag_id
        }
    )
    for ch in notice.get("changes", []):
        if "new_version" in ch:
            session.run(
                "MATCH (v:ClauseVersion {version_id:$vid}) "
                "MATCH (nt:Notice {notice_id:$ntid}) "
                "MERGE (nt)-[:AMENDS_CLAUSE {change_type:$ct}]->(v)",
                {
                    "vid": ch["new_version"], 
                    "ntid": notice["notice_id"], 
                    "ct": ch.get("change_type")
                }
            )
            
def create_clause_template(session, template_id, clause):
    session.run(
        "MERGE (cl:Clause {clause_id:$id}) SET cl.title=$title "
        "WITH cl MATCH (t:Template {template_id:$tid}) MERGE (t)-[:HAS_CLAUSE]->(cl)",
        {
            "id": clause["clause_id"], 
            "title": clause["title"], 
            "tid": template_id
        }
    )
    versions = clause.get("versions", [])
    for ver in range(len(versions)):
        v = clean_version(versions[ver])
        version = "HAS_VERSION"
        if ver == len(versions) - 1:
            version = "CURRENT_VERSION"
        session.run(
            "MERGE (v:ClauseVersion {version_id:$vid}) "
            "SET v += $props "
            "WITH v MATCH (cl:Clause {clause_id:$cid}) "
            f"MERGE (cl)-[:{version}]->(v)",
            {
                "vid": v["version_id"], 
                "props": v, 
                "cid": clause["clause_id"]
            }
        )
           
def create_clause(session, ag_id, clause):
    session.run(
        "MERGE (cl:Clause {clause_id:$id}) SET cl.title=$title "
        "WITH cl MATCH (a:Agreement {agreement_id:$ag}) MERGE (a)-[:HAS_CLAUSE]->(cl)",
        {
            "id": clause["clause_id"], 
            "title": clause["title"], 
            "ag": ag_id
        }
    )
    versions = clause.get("versions", [])
    for ver in range(len(versions)):
        v = clean_version(versions[ver])
        version = "HAS_VERSION"
        if ver == len(versions) - 1:
            version = "CURRENT_VERSION"
        session.run(
            "MERGE (v:ClauseVersion {version_id:$vid}) "
            "SET v += $props "
            "WITH v MATCH (cl:Clause {clause_id:$cid}) "
            f"MERGE (cl)-[:{version}]->(v)",
            {
                "vid": v["version_id"], 
                "props": v, 
                "cid": clause["clause_id"]
            }
        )
 
def create_amendment(session, ag_id, amd):
    session.run(
        "MERGE (am:Amendment {amendment_id:$id}) "
        "SET am.parent_id=$parent, "
        "    am.effective_date=$eff, "
        "    am.introduction_text=$intro, "
        "    am.filename=$filename "
        "WITH am MATCH (a:Agreement {agreement_id:$ag}) "
        "MERGE (a)-[:HAS_AMENDMENT]->(am)",
        {
            "id": amd["amendment_id"], 
            "parent": amd.get("parent_id"),
            "eff": amd.get("effective_date"), 
            "intro": amd.get("introduction_text"),
            "filename": amd.get("filename"),
            "ag": ag_id
        }
    )
    for ch in amd.get("changes", []):
        if "new_version" in ch:
            session.run(
                "MATCH (v:ClauseVersion {version_id:$vid}) "
                "MATCH (am:Amendment {amendment_id:$amid}) "
                "MERGE (am)-[:AMENDS_CLAUSE {change_type:$ct}]->(v)",
                {
                    "vid": ch["new_version"], 
                    "amid": amd["amendment_id"], 
                    "ct": ch.get("change_type")
                }
            )
 
# -----------------------------------------------------------
# PYVIS VISUALIZATION (safe edges)
# -----------------------------------------------------------
def build_visual_graph(session_data):
    net = Network(height="900px", width="100%", directed=True)
    net.barnes_hut()
 
    COLOR = {
        "Customer": "#1f77b4", "ChildCustomer": "#2ca02c",
        "Agreement": "#9467bd", "Clause": "#ff7f0e",
        "ClauseVersion": "#d62728", "Amendment": "#17becf",
        "Metadata": "#8c564b"
    }
 
    nodes_added = set()
    def add_node(node_id, label, group):
        if node_id not in nodes_added:
            net.add_node(node_id, label=label, title=node_id, color=COLOR.get(group, "#cccccc"))
            nodes_added.add(node_id)
 
    def add_edge(src, dst, label):
        if src in nodes_added and dst in nodes_added:
            net.add_edge(src, dst, label=label, arrows="to")
 
    # cust = session_data["customer"]
    for cust in session_data.get("customers", []):
        add_node(cust["ucn_id"], cust["name"], "Customer")
        for ch in cust.get("children", []):
            add_node(ch["ucn_id"], ch["name"], "ChildCustomer")
            add_edge(cust["ucn_id"], ch["ucn_id"], "HAS_CHILD")
        ag_all = cust.get("agreements", {})
        for ma in ag_all.get("master_agreements", []):
            add_node(ma["agreement_id"], ma.get("title", "Agreement"), "Agreement")
            add_edge(cust["ucn_id"], ma["agreement_id"], "HAS_AGREEMENT")
            for cl in ma.get("clauses", []):
                add_node(cl["clause_id"], cl.get("title", "Clause"), "Clause")
                add_edge(ma["agreement_id"], cl["clause_id"], "HAS_CLAUSE")
                for ver in cl.get("versions", []):
                    add_node(ver["version_id"], f"Version {ver['version_id']}", "ClauseVersion")
                    add_edge(cl["clause_id"], ver["version_id"], "HAS_VERSION")
            if "metadata" in ma:
                md_node_id = f"MD-{ma['agreement_id']}"
                add_node(md_node_id, "Metadata", "Metadata")
                add_edge(ma["agreement_id"], md_node_id, "HAS_METADATA")
            for amd in ma.get("amendments", []):
                add_node(amd["amendment_id"], "Amendment", "Amendment")
                add_edge(ma["agreement_id"], amd["amendment_id"], "HAS_AMENDMENT")
                for ch in amd.get("changes", []):
                    if "new_version" in ch:
                        add_edge(amd["amendment_id"], ch["new_version"], "AMENDS_CLAUSE")
        for pa in ag_all.get("product_agreements", []):
            add_node(pa["agreement_id"], pa.get("title", "Agreement"), "Agreement")
            add_edge(cust["ucn_id"], pa["agreement_id"], "HAS_AGREEMENT")
            for cl in pa.get("clauses", []):
                add_node(cl["clause_id"], cl.get("title", "Clause"), "Clause")
                add_edge(pa["agreement_id"], cl["clause_id"], "HAS_CLAUSE")
                for ver in cl.get("versions", []):
                    add_node(ver["version_id"], f"Version {ver['version_id']}", "ClauseVersion")
                    add_edge(cl["clause_id"], ver["version_id"], "HAS_VERSION")
            if "metadata" in pa:
                md_node_id = f"MD-{pa['agreement_id']}"
                add_node(md_node_id, "Metadata", "Metadata")
                add_edge(pa["agreement_id"], md_node_id, "HAS_METADATA")
            for amd in pa.get("amendments", []):
                add_node(amd["amendment_id"], "Amendment", "Amendment")
                add_edge(pa["agreement_id"], amd["amendment_id"], "HAS_AMENDMENT")
                for ch in amd.get("changes", []):
                    if "new_version" in ch:
                        add_edge(amd["amendment_id"], ch["new_version"], "AMENDS_CLAUSE")
                        add_edge(amd["amendment_id"], ch["new_version"], "AMENDS_CLAUSE")

        net.set_options("""
        var options = {
        "nodes": { "shape": "dot", "size": 18 },
        "edges": { "smooth": true, "font": { "size": 12 } },
        "physics": { "barnesHut": { "gravitationalConstant": -30000 } }
        }
        """)
        net.write_html("agreement_graph.html", open_browser=True, notebook=False)
        print("📌 Visualization generated: agreement_graph.html")
 
# -----------------------------------------------------------
# MAIN
# -----------------------------------------------------------
if __name__ == "__main__":
    print("⚙ Ingesting into Neo4j...")
    create_graph(data)
    print("✔ Neo4j graph created.")
 
    print("🎨 Creating visualization...")
    build_visual_graph(data)
    print("✔ Visualization complete.")