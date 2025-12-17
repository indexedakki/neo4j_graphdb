from neo4j import GraphDatabase
import json
# --------------------------
# NEO4J CONNECTION
# --------------------------
uri = "neo4j://localhost:7687"  # or Aura URI
username = "neo4j"
password = "HN#@46IDHSC#*@"

driver = GraphDatabase.driver(uri, auth=(username, password))


# --------------------------
# YOUR JSON DATA
# --------------------------
data = {
    "customer": {
        "ucn_id": "UCN-1000",
        "name": "Banner Health",
        "type": "Parent",
        "children": [
            {"ucn_id": "UCN-1001", "name": "Banner University Hospital", "type": "Ship-To"},
            {"ucn_id": "UCN-1002", "name": "Banner Clinic East", "type": "Individual"}
        ]
    },
    "agreements": {
        "master_agreements": [
            {
                "agreement_id": "MA-1001",
                "container_id": "000016300-00005019",
                "ucn_id": "UCN-1000",
                "title": "Master Agreement between J&J and Banner (2007)",
                "introduction_text": "This Master Agreement establishes commercial terms between J&J and Banner Health.",
                "metadata": {
                    "start_date": "2007-01-01",
                    "end_date": "2010-03-31",
                    "effective_date": "2007-01-01",
                    "business_unit": "Ethicon",
                    "product_lines": ["Suture", "Endo", "Trocar"]
                },
                "clauses": [
                    {
                        "clause_id": "CL-Pricing-001",
                        "title": "Pricing",
                        "versions": [
                            {
                                "version_id": "CL-Pricing-001-V1",
                                "created_by": "MA-1001",
                                "change_type": "original",
                                "clause_text": "The pricing terms for the covered products shall remain fixed for the contract period."
                            },
                            {
                                "version_id": "CL-Pricing-001-V2",
                                "created_by": "AM-2001",
                                "effective_date": "11-17-2025",
                                "change_type": "replace",
                                "clause_text": "Pricing terms have been updated to reflect revised discount tiers."
                            }
                        ],
                        "current_version_id": "CL-Pricing-001-V2"
                    }
                ],
                "amendments": [
                    {
                        "amendment_id": "AM-2001",
                        "parent_id": "MA-1001",
                        "container_id": "000016300-00005019",
                        "effective_date": "2009-06-01",
                        "introduction_text": "This amendment updates the pricing clause.",
                        "changes": [
                            {
                                "clause_id": "CL-Pricing-001",
                                "change_type": "replace",
                                "old_version": "CL-Pricing-001-V1",
                                "new_version": "CL-Pricing-001-V2"
                            }
                        ]
                    }
                ],
                "product_agreements": ["PA-5001", "PA-7001"]
            }
        ],
        "product_agreements": [
            {
                "agreement_id": "PA-5001",
                "title": "NeuWave Product Agreement",
                "type": "Product Agreement",
                "container_id": "000016300-00005019",
                "ucn_id": "UCN-1000",
                "master_relationships": ["MA-1001", "MA-2000"],
                "introduction_text": "This Product Agreement covers NeuWave devices under the applicable master agreements.",
                "metadata": {
                    "start_date": "2009-01-01",
                    "end_date": "2011-06-30",
                    "effective_date": "2009-01-01",
                    "product_lines": ["NeuWave"]
                },
                "clauses": [
                    {
                        "clause_id": "CL-ProdPricing-5001",
                        "title": "Product Pricing",
                        "versions": [
                            {
                                "version_id": "CL-ProdPricing-5001-V1",
                                "created_by": "PA-5001",
                                "change_type": "original",
                                "clause_text": "NeuWave product pricing shall follow the tiered structure."
                            },
                            {
                                "version_id": "CL-ProdPricing-5001-V2",
                                "created_by": "AM-5001-047",
                                "effective_date": "11-17-2025",
                                "change_type": "amend",
                                "clause_text": "NeuWave pricing is updated to include rebate tiers."
                            }
                        ],
                        "current_version_id": "CL-ProdPricing-5001-V2"
                    }
                ],
                "amendments": [
                    {
                        "amendment_id": "AM-5001-047",
                        "parent_id": "MA-2000",
                        "effective_date": "2009-08-01",
                        "changes": [
                            {
                                "clause_id": "CL-ProdPricing-5001",
                                "change_type": "amend",
                                "old_version": "CL-ProdPricing-5001-V1",
                                "new_version": "CL-ProdPricing-5001-V2"
                            }
                        ]
                    }
                ]
            }
        ]
    }
}

# ------------------------------------------------------
# FUNCTION TO RUN CYPHER
# ------------------------------------------------------
def run(tx, query, params=None):
    tx.run(query, params or {})


# --------------------------
# GRAPH CREATION LOGIC
# --------------------------
with driver.session() as session:

    # -------------------------------------------------------
    # 1. CREATE MAIN CUSTOMER
    # -------------------------------------------------------
    customer = data["customer"]

    session.run("""
        MERGE (c:Customer {ucn_id: $ucn_id})
        SET c.name = $name,
            c.type = $type
    """, customer)

    # Create child customers
    for child in customer["children"]:
        session.run("""
            MERGE (ch:Customer {ucn_id: $ucn_id})
            SET ch.name = $name,
                ch.type = $type
            WITH ch
            MATCH (p:Customer {ucn_id: $parent})
            MERGE (p)-[:HAS_CHILD]->(ch)
        """, {
            "ucn_id": child["ucn_id"],
            "name": child["name"],
            "type": child["type"],
            "parent": customer["ucn_id"],
        })

    
    # -------------------------------------------------------
    # 2. PROCESS MASTER AGREEMENTS
    # -------------------------------------------------------
    # for ma in data["agreements"]["master_agreements"]:

    #     # Create master agreement
    #     session.run("""
    #         MERGE (m:MasterAgreement {agreement_id: $agreement_id})
    #         SET m.container_id = $container_id,
    #             m.title = $title,
    #             m.introduction_text = $intro,
    #             m.metadata = $metadata
    #     """, {
    #         "agreement_id": ma["agreement_id"],
    #         "container_id": ma["container_id"],
    #         "title": ma["title"],
    #         "intro": ma["introduction_text"],
    #         "metadata": ma["metadata"]
    #     })
        
    for ma in data["agreements"]["master_agreements"]:

        # Convert metadata to JSON string (Neo4j cannot store maps)
        metadata_json = json.dumps(ma["metadata"])

        session.run("""
            MERGE (m:MasterAgreement {agreement_id: $agreement_id})
            SET m.container_id = $container_id,
                m.title = $title,
                m.introduction_text = $intro,
                m.metadata = $metadata_json
        """, {
            "agreement_id": ma["agreement_id"],
            "container_id": ma["container_id"],
            "title": ma["title"],
            "intro": ma["introduction_text"],
            "metadata_json": metadata_json
        })



        # Link customer → master agreement
        session.run("""
            MATCH (c:Customer {ucn_id: $ucn})
            MATCH (m:MasterAgreement {agreement_id: $agreement})
            MERGE (c)-[:HAS_MASTER_AGREEMENT]->(m)
        """, {"ucn": ma["ucn_id"], "agreement": ma["agreement_id"]})

        # ---------------------------------------------------
        # CREATE CLAUSES + VERSIONS
        # ---------------------------------------------------
        for cl in ma["clauses"]:
            session.run("""
                MERGE (cl:Clause {clause_id: $cid})
                SET cl.title = $title
                WITH cl
                MATCH (m:MasterAgreement {agreement_id: $ma_id})
                MERGE (m)-[:HAS_CLAUSE]->(cl)
            """, {
                "cid": cl["clause_id"],
                "title": cl["title"],
                "ma_id": ma["agreement_id"]
            })

            # Clause versions
            for v in cl["versions"]:
                session.run("""
                    MERGE (cv:ClauseVersion {version_id: $vid})
                    SET cv.clause_text = $text,
                        cv.created_by = $created_by,
                        cv.change_type = $change_type,
                        cv.effective_date = $effective
                    WITH cv
                    MATCH (cl:Clause {clause_id: $cid})
                    MERGE (cl)-[:HAS_VERSION]->(cv)
                """, {
                    "vid": v["version_id"],
                    "text": v["clause_text"],
                    "created_by": v.get("created_by"),
                    "change_type": v.get("change_type"),
                    "effective": v.get("effective_date"),
                    "cid": cl["clause_id"]
                })

            # Current version link
            session.run("""
                MATCH (cl:Clause {clause_id: $cid})
                MATCH (cv:ClauseVersion {version_id: $vid})
                MERGE (cl)-[:CURRENT_VERSION]->(cv)
            """, {
                "cid": cl["clause_id"],
                "vid": cl["current_version_id"]
            })

        # ---------------------------------------------------
        # AMENDMENTS
        # ---------------------------------------------------
        for amd in ma["amendments"]:
            session.run("""
                MERGE (a:Amendment {amendment_id: $id})
                SET a.parent_id = $parent,
                    a.container_id = $container,
                    a.effective_date = $date,
                    a.introduction_text = $intro
                WITH a
                MATCH (m:MasterAgreement {agreement_id: $ma})
                MERGE (m)-[:HAS_AMENDMENT]->(a)
            """, {
                "id": amd["amendment_id"],
                "parent": amd["parent_id"],
                "container": amd["container_id"],
                "date": amd["effective_date"],
                "intro": amd["introduction_text"],
                "ma": ma["agreement_id"]
            })

            # Amendment → clause changes
            for ch in amd["changes"]:
                session.run("""
                    MATCH (a:Amendment {amendment_id: $amd})
                    MATCH (cl:Clause {clause_id: $cid})
                    MERGE (a)-[:CHANGED_CLAUSE {
                        change_type: $type,
                        old_version: $old,
                        new_version: $new
                    }]->(cl)
                """, {
                    "amd": amd["amendment_id"],
                    "cid": ch["clause_id"],
                    "type": ch["change_type"],
                    "old": ch["old_version"],
                    "new": ch["new_version"],
                })


    # -------------------------------------------------------
    # 3. PRODUCT AGREEMENTS
    # -------------------------------------------------------
    for pa in data["agreements"]["product_agreements"]:

        # Convert metadata to JSON string
        metadata_json = json.dumps(pa["metadata"])

        session.run("""
            MERGE (p:ProductAgreement {agreement_id: $id})
            SET p.title = $title,
                p.type = $type,
                p.container_id = $container,
                p.introduction_text = $intro,
                p.metadata = $metadata_json
        """, {
            "id": pa["agreement_id"],
            "title": pa["title"],
            "type": pa["type"],
            "container": pa["container_id"],
            "intro": pa["introduction_text"],
            "metadata_json": metadata_json
        })


        # Link customer → product agreement
        session.run("""
            MATCH (c:Customer {ucn_id: $ucn})
            MATCH (p:ProductAgreement {agreement_id: $id})
            MERGE (c)-[:HAS_PRODUCT_AGREEMENT]->(p)
        """, {"ucn": pa["ucn_id"], "id": pa["agreement_id"]})

        for master in pa["master_relationships"]:
            session.run("""
                MERGE (m:MasterAgreement {agreement_id: $mid})
                WITH m
                MATCH (p:ProductAgreement {agreement_id: $pid})
                MERGE (p)-[:REFERENCES_MASTER]->(m)
            """, {"mid": master, "pid": pa["agreement_id"]})


        # Product clauses
        for cl in pa["clauses"]:
            session.run("""
                MERGE (cl:Clause {clause_id: $cid})
                SET cl.title = $title
                WITH cl
                MATCH (p:ProductAgreement {agreement_id: $pa})
                MERGE (p)-[:HAS_CLAUSE]->(cl)
            """, {
                "cid": cl["clause_id"],
                "title": cl["title"],
                "pa": pa["agreement_id"]
            })

            # Versions
            for v in cl["versions"]:
                session.run("""
                    MERGE (cv:ClauseVersion {version_id: $vid})
                    SET cv.clause_text = $text,
                        cv.created_by = $created_by,
                        cv.change_type = $change_type,
                        cv.effective_date = $effective
                    WITH cv
                    MATCH (cl:Clause {clause_id: $cid})
                    MERGE (cl)-[:HAS_VERSION]->(cv)
                """, {
                    "vid": v["version_id"],
                    "text": v["clause_text"],
                    "created_by": v.get("created_by"),
                    "change_type": v.get("change_type"),
                    "effective": v.get("effective_date"),
                    "cid": cl["clause_id"]
                })

            # Current version link
            session.run("""
                MATCH (cl:Clause {clause_id: $cid})
                MATCH (cv:ClauseVersion {version_id: $vid})
                MERGE (cl)-[:CURRENT_VERSION]->(cv)
            """, {
                "cid": cl["clause_id"],
                "vid": cl["current_version_id"]
            })

        # Amendments
        for amd in pa["amendments"]:
            session.run("""
                MERGE (a:Amendment {amendment_id: $id})
                SET a.parent_id = $pid,
                    a.effective_date = $date
                WITH a
                MATCH (p:ProductAgreement {agreement_id: $pa})
                MERGE (p)-[:HAS_AMENDMENT]->(a)
            """, {
                "id": amd["amendment_id"],
                "pid": amd["parent_id"],
                "date": amd["effective_date"],
                "pa": pa["agreement_id"]
            })

            for ch in amd["changes"]:
                session.run("""
                    MATCH (a:Amendment {amendment_id: $amd})
                    MATCH (cl:Clause {clause_id: $cid})
                    MERGE (a)-[:CHANGED_CLAUSE {
                        change_type: $type,
                        old_version: $old,
                        new_version: $new
                    }]->(cl)
                """, {
                    "amd": amd["amendment_id"],
                    "cid": ch["clause_id"],
                    "type": ch["change_type"],
                    "old": ch["old_version"],
                    "new": ch["new_version"]
                })


print("Neo4j graph successfully created!")
driver.close()
