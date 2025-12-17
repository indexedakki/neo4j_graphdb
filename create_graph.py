import json
from pyvis.network import Network
from neo4j import GraphDatabase
import configparser
# -----------------------------------------------------------
#  NEO4J SETTINGS  (update password!)
# -----------------------------------------------------------
config = configparser.ConfigParser()
config.read('configs/config.ini')


# URI = "neo4j://127.0.0.1:7687"
# USER = "neo4j"
# PASSWORD = "HN#@46IDHSC#*@"

URI = config['NEO4J']['URI']
USER = config['NEO4J']['USER']
PASSWORD = config['NEO4J']['PASSWORD']

driver = GraphDatabase.driver(URI, auth=(USER, PASSWORD), encrypted=False)
 
# -----------------------------------------------------------
#  FULL JSON DATA
# -----------------------------------------------------------
with open("graph.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# data = {
#   "customer": {
#     "ucn_id": "UCN-1000",
#     "name": "Banner Health",
#     "type": "Parent",
#     "children": [
#       {"ucn_id": "UCN-1001", "name": "Banner University Hospital", "type": "Ship-To"},
#       {"ucn_id": "UCN-1002", "name": "Banner Clinic East", "type": "Individual"},
#       {"ucn_id": "UCN-2000", "name": "University of California", "type": "Parent"},
#       {"ucn_id": "UCN-3000", "name": "Baptist South Florida", "type": "Parent"}
#     ]
#   },
#   "templates": [
#     {
#       "template_id": "TPL-JR-001",
#       "name": "DePuy Joint Reconstruction",
#       "type": "Template",
#       "clauses": [
#         {
#           "clause_id": "CL-Termination-JR",
#           "title": "Termination",
#           "versions": [
#             {
#               "version_id": "CL-Termination-JR-V1",
#               "created_by": "TPL-JR-001",
#               "change_type": "original",
#               "effective_date": "2020-01-01",
#               "clause_text": "Either party may terminate with 90 days’ written notice.",
#               "references": ["523679.pdf", "523670.pdf"]
#             }
#           ],
#           "current_version_id": "CL-Termination-JR-V1"
#         }
#       ]
#     }
#   ],
#   "agreements": {
#     "master_agreements": [
#       {
#         "agreement_id": "MA-1001",
#         "container_id": "000016300~00005019",
#         "ucn_id": "UCN-1000",
#         "title": "Master Agreement between J&J and Banner (2007)",
#         "type": "Master Agreement",
#         "introduction_text": "This Master Agreement establishes commercial terms between J&J and Banner Health, effective January 1, 2007.",
#         "metadata": {
#           "start_date": "2007-01-01",
#           "end_date": "2010-03-31",
#           "effective_date": "2007-01-01",
#           "business_unit": "Ethicon",
#           "product_lines": ["Suture", "Endo", "Trocar"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Pricing-001",
#             "title": "Pricing",
#             "versions": [
#               {
#                 "version_id": "CL-Pricing-001-V1",
#                 "created_by": "MA-1001",
#                 "change_type": "original",
#                 "effective_date": "2007-01-01",
#                 "clause_text": "The pricing terms for the covered products shall remain fixed for the contract period."
#               },
#               {
#                 "version_id": "CL-Pricing-001-V2",
#                 "created_by": "AM-2001",
#                 "effective_date": "2009-06-01",
#                 "change_type": "replace",
#                 "clause_text": "Pricing terms have been updated to reflect revised discount tiers."
#               }
#             ],
#             "current_version_id": "CL-Pricing-001-V2"
#           },
#           {
#             "clause_id": "CL-Term-001",
#             "title": "Term",
#             "versions": [
#               {
#                 "version_id": "CL-Term-001-V1",
#                 "created_by": "MA-1001",
#                 "change_type": "original",
#                 "effective_date": "2007-01-01",
#                 "clause_text": "The Agreement shall remain effective until March 31, 2010 unless terminated earlier."
#               },
#               {
#                 "version_id": "CL-Term-001-V2",
#                 "created_by": "AM-2002",
#                 "effective_date": "2009-07-01",
#                 "change_type": "amend",
#                 "clause_text": "The Agreement term is extended to June 30, 2010."
#               }
#             ],
#             "current_version_id": "CL-Term-001-V2"
#           }
#         ],
#         "amendments": [
#           {
#             "amendment_id": "AM-2001",
#             "parent_id": "MA-1001",
#             "container_id": "000016300~00005019",
#             "effective_date": "2009-06-01",
#             "introduction_text": "This amendment updates the pricing clause for revised discount tiers.",
#             "changes": [
#               {
#                 "clause_id": "CL-Pricing-001",
#                 "change_type": "replace",
#                 "old_version": "CL-Pricing-001-V1",
#                 "new_version": "CL-Pricing-001-V2"
#               }
#             ]
#           },
#           {
#             "amendment_id": "AM-2002",
#             "parent_id": "MA-1001",
#             "effective_date": "2009-07-01",
#             "introduction_text": "This amendment extends the term of the agreement.",
#             "changes": [
#               {
#                 "clause_id": "CL-Term-001",
#                 "change_type": "amend",
#                 "old_version": "CL-Term-001-V1",
#                 "new_version": "CL-Term-001-V2"
#               }
#             ]
#           }
#         ],
#         "product_agreements": ["PA-5001"]
#       },
#       {
#         "agreement_id": "MA-2000",
#         "container_id": "001018471~00073573",
#         "ucn_id": "UCN-1000",
#         "title": "Master Agreement with CSC Services (2010)",
#         "type": "Master Agreement",
#         "introduction_text": "This Master Agreement supersedes previous agreements and introduces CSC service provisions.",
#         "metadata": {
#           "start_date": "2010-04-01",
#           "end_date": "2013-04-01",
#           "effective_date": "2010-04-01",
#           "business_unit": "Ethicon",
#           "product_lines": ["Suture", "Endo"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Service-2000",
#             "title": "CSC Services",
#             "versions": [
#               {
#                 "version_id": "CL-Service-2000-V1",
#                 "created_by": "MA-2000",
#                 "change_type": "original",
#                 "effective_date": "2010-04-01",
#                 "clause_text": "CSC services shall be provided for all covered facilities."
#               }
#             ],
#             "current_version_id": "CL-Service-2000-V1"
#           },
#           {
#             "clause_id": "CL-PriceIncrease-2000",
#             "title": "Price Increase",
#             "versions": [
#               {
#                 "version_id": "CL-PriceIncrease-2000-V1",
#                 "created_by": "MA-2000",
#                 "change_type": "original",
#                 "effective_date": "2010-04-01",
#                 "clause_text": "Supplier may implement price increases annually subject to 60 days’ notice.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-PriceIncrease-2000-V1"
#           },
#           {
#             "clause_id": "CL-RejectedProducts-2000",
#             "title": "Rejected Products & Returns",
#             "versions": [
#               {
#                 "version_id": "CL-RejectedProducts-2000-V1",
#                 "created_by": "MA-2000",
#                 "change_type": "original",
#                 "effective_date": "2010-04-01",
#                 "clause_text": "Supplier agrees to cover certain expenses related to rejected products beyond the standard return policy.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-RejectedProducts-2000-V1"
#           }
#         ],
#         "product_agreements": ["PA-5001"]
#       }
#     ],
#     "product_agreements": [
#       {
#         "agreement_id": "PA-5001",
#         "title": "NeuWave Product Agreement",
#         "type": "Product Agreement",
#         "container_id": "000016300~00005019",
#         "ucn_id": "UCN-1000",
#         "master_relationships": ["MA-1001", "MA-2000"],
#         "introduction_text": "This Product Agreement covers NeuWave devices under the applicable master agreements.",
#         "metadata": {
#           "start_date": "2009-01-01",
#           "end_date": "2011-06-30",
#           "effective_date": "2009-01-01",
#           "product_lines": ["NeuWave"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-ProdPricing-5001",
#             "title": "Product Pricing",
#             "versions": [
#               {
#                 "version_id": "CL-ProdPricing-5001-V1",
#                 "created_by": "PA-5001",
#                 "change_type": "original",
#                 "effective_date": "2009-01-01",
#                 "clause_text": "NeuWave product pricing shall follow the tiered structure."
#               },
#               {
#                 "version_id": "CL-ProdPricing-5001-V2",
#                 "created_by": "AM-5001-047",
#                 "effective_date": "2009-08-01",
#                 "change_type": "amend",
#                 "clause_text": "NeuWave pricing is updated to include rebate tiers."
#               }
#             ],
#             "current_version_id": "CL-ProdPricing-5001-V2"
#           }
#         ],
#         "amendments": [
#           {
#             "amendment_id": "AM-5001-047",
#             "parent_id": "MA-2000",
#             "effective_date": "2009-08-01",
#             "changes": [
#               {
#                 "clause_id": "CL-ProdPricing-5001",
#                 "change_type": "amend",
#                 "old_version": "CL-ProdPricing-5001-V1",
#                 "new_version": "CL-ProdPricing-5001-V2"
#               }
#             ]
#           }
#         ]
#       },
#       {
#         "agreement_id": "PA-7001",
#         "title": "Energy Devices Product Agreement",
#         "type": "Product Agreement",
#         "container_id": "001018471~00073573",
#         "ucn_id": "UCN-1001",
#         "master_relationships": ["MA-2000"],
#         "introduction_text": "This Product Agreement covers energy devices for Banner University Hospital.",
#         "metadata": {
#           "start_date": "2011-05-01",
#           "end_date": "2014-05-01",
#           "effective_date": "2011-05-01",
#           "product_lines": ["Energy"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Energy-7001",
#             "title": "Energy Device Pricing",
#             "versions": [
#               {
#                 "version_id": "CL-Energy-7001-V1",
#                 "created_by": "PA-7001",
#                 "change_type": "original",
#                 "effective_date": "2011-05-01",
#                 "clause_text": "Energy device pricing shall follow standard CSC pricing."
#               }
#             ],
#             "current_version_id": "CL-Energy-7001-V1"
#           }
#         ],
#         "amendments": []
#       },

#       # Augmented JR Product Agreements (Single Site) for scenarios
#       {
#         "agreement_id": "PA-JR-Banner-SS",
#         "title": "JR Product Agreement - Banner (Single Site)",
#         "type": "Product Agreement",
#         "container_id": "JR-BNR-SS-001",
#         "ucn_id": "UCN-1000",
#         "template_relationships": ["TPL-JR-001"],
#         "metadata": {
#           "start_date": "2025-06-01",
#           "end_date": "2026-01-05",
#           "effective_date": "2025-06-01",
#           "site_type": "Single Site",
#           "product_lines": ["Joint Reconstruction"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Termination-JR-BNR",
#             "title": "Termination",
#             "versions": [
#               {
#                 "version_id": "CL-Termination-JR-BNR-V1",
#                 "created_by": "PA-JR-Banner-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-06-01",
#                 "clause_text": "Supplier may terminate only with 120 days’ written notice.",
#                 "references": ["523679.pdf"]
#               }
#             ],
#             "current_version_id": "CL-Termination-JR-BNR-V1"
#           },
#           {
#             "clause_id": "CL-Dispute-BNR",
#             "title": "Dispute Resolution",
#             "versions": [
#               {
#                 "version_id": "CL-Dispute-BNR-V1",
#                 "created_by": "PA-JR-Banner-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-06-01",
#                 "clause_text": "Disputes shall be resolved in federal courts.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-Dispute-BNR-V1"
#           }
#         ],
#         "amendments": [
#           {
#             "amendment_id": "AM-JR-BNR-EXT-2024",
#             "effective_date": "2024-10-15",
#             "introduction_text": "(Synthetic demo) Amendment extending term.",
#             "changes": [
#               {
#                 "clause_id": "CL-Termination-JR-BNR",
#                 "change_type": "amend",
#                 "old_version": "CL-Termination-JR-BNR-V1",
#                 "new_version": "CL-Termination-JR-BNR-V1"
#               }
#             ]
#           }
#         ]
#       },
#       {
#         "agreement_id": "PA-JR-UC-SS",
#         "title": "JR Product Agreement - University of California (Single Site)",
#         "type": "Product Agreement",
#         "container_id": "JR-UC-SS-001",
#         "ucn_id": "UCN-2000",
#         "template_relationships": ["TPL-JR-001"],
#         "metadata": {
#           "start_date": "2025-03-01",
#           "end_date": "2026-02-15",
#           "effective_date": "2025-03-01",
#           "site_type": "Single Site",
#           "product_lines": ["Joint Reconstruction"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Termination-JR-UC",
#             "title": "Termination",
#             "versions": [
#               {
#                 "version_id": "CL-Termination-JR-UC-V1",
#                 "created_by": "PA-JR-UC-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-03-01",
#                 "clause_text": "Supplier may terminate only with 120 days’ written notice.",
#                 "references": ["523670.pdf"]
#               }
#             ],
#             "current_version_id": "CL-Termination-JR-UC-V1"
#           },
#           {
#             "clause_id": "CL-Audit-UC",
#             "title": "Audit",
#             "versions": [
#               {
#                 "version_id": "CL-Audit-UC-V1",
#                 "created_by": "PA-JR-UC-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-03-01",
#                 "clause_text": "Paragraph 2.31 Audit",
#                 "references": ["523670.pdf"]
#               }
#             ],
#             "current_version_id": "CL-Audit-UC-V1"
#           },
#           {
#             "clause_id": "CL-ForcedLabor-UC",
#             "title": "Forced Labor Certification",
#             "versions": [
#               {
#                 "version_id": "CL-ForcedLabor-UC-V1",
#                 "created_by": "PA-JR-UC-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-03-01",
#                 "clause_text": "(Synthetic demo) Certification regarding forced labor is required.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-ForcedLabor-UC-V1"
#           },
#           {
#             "clause_id": "CL-Dispute-UC",
#             "title": "Dispute Resolution",
#             "versions": [
#               {
#                 "version_id": "CL-Dispute-UC-V1",
#                 "created_by": "PA-JR-UC-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-03-01",
#                 "clause_text": "Disputes shall be resolved by arbitration.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-Dispute-UC-V1"
#           }
#         ],
#         "amendments": []
#       },
#       {
#         "agreement_id": "PA-JR-BPT-SS",
#         "title": "JR Product Agreement - Baptist South Florida (Single Site)",
#         "type": "Product Agreement",
#         "container_id": "JR-BPT-SS-001",
#         "ucn_id": "UCN-3000",
#         "template_relationships": ["TPL-JR-001"],
#         "metadata": {
#           "start_date": "2025-02-01",
#           "end_date": "2026-01-30",
#           "effective_date": "2025-02-01",
#           "site_type": "Single Site",
#           "product_lines": ["Joint Reconstruction"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Audit-BPT",
#             "title": "Audit",
#             "versions": [
#               {
#                 "version_id": "CL-Audit-BPT-V1",
#                 "created_by": "PA-JR-BPT-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-02-01",
#                 "clause_text": "Paragraph 2.31 Audit",
#                 "references": ["523670.pdf"]
#               }
#             ],
#             "current_version_id": "CL-Audit-BPT-V1"
#           },
#           {
#             "clause_id": "CL-Dispute-BPT",
#             "title": "Dispute Resolution",
#             "versions": [
#               {
#                 "version_id": "CL-Dispute-BPT-V1",
#                 "created_by": "PA-JR-BPT-SS",
#                 "change_type": "original",
#                 "effective_date": "2025-02-01",
#                 "clause_text": "Disputes shall be resolved in state courts.",
#                 "synthetic_demo": True
#               }
#             ],
#             "current_version_id": "CL-Dispute-BPT-V1"
#           }
#         ],
#         "amendments": []
#       },

#       # NeuWave PA (2023) for Banner – New Technology
#       {
#         "agreement_id": "PA-NeuWave-2023-BNR",
#         "title": "NeuWave Product Agreement (2023)",
#         "type": "Product Agreement",
#         "container_id": "NW-BNR-2023-001",
#         "ucn_id": "UCN-1000",
#         "metadata": {
#           "start_date": "2023-01-01",
#           "end_date": "2026-01-01",
#           "effective_date": "2023-01-01",
#           "product_lines": ["NeuWave"]
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-NewTech-NW-2023",
#             "title": "New Technology",
#             "versions": [
#               {
#                 "version_id": "CL-NewTech-NW-2023-V1",
#                 "created_by": "PA-NeuWave-2023-BNR",
#                 "change_type": "original",
#                 "effective_date": "2023-01-01",
#                 "clause_text": "Paragraph 1.121 NeuWave contract language…",
#                 "references": ["523679.pdf", "523670.pdf", "523671.pdf"]
#               }
#             ],
#             "current_version_id": "CL-NewTech-NW-2023-V1"
#           }
#         ],
#         "amendments": []
#       }
#     ],
#     "independent_agreements": [
#       {
#         "agreement_id": "IA-25410",
#         "container_id": "000011605~00025410",
#         "ucn_id": "UCN-1002",
#         "type": "Independent Agreement",
#         "title": "Consignment Agreement for Banner Clinic East",
#         "introduction_text": "This independent agreement covers consignment inventory responsibilities.",
#         "metadata": {
#           "start_date": "2019-01-15",
#           "end_date": "2022-01-14",
#           "effective_date": "2019-01-15"
#         },
#         "clauses": [
#           {
#             "clause_id": "CL-Risk-25410",
#             "title": "Risk of Loss",
#             "versions": [
#               {
#                 "version_id": "CL-Risk-25410-V1",
#                 "created_by": "IA-25410",
#                 "change_type": "original",
#                 "effective_date": "2019-01-15",
#                 "clause_text": "Banner Clinic East is responsible for risk of loss of consigned goods."
#               }
#             ],
#             "current_version_id": "CL-Risk-25410-V1"
#           },
#           {
#             "clause_id": "CL-Inventory-25410",
#             "title": "Inventory Reconciliation",
#             "versions": [
#               {
#                 "version_id": "CL-Inventory-25410-V1",
#                 "created_by": "AM-25410-002",
#                 "effective_date": "2020-06-01",
#                 "change_type": "add",
#                 "clause_text": "(Text not provided) Reconciliation obligations added by amendment AM-25410-002."
#               }
#             ],
#             "current_version_id": "CL-Inventory-25410-V1"
#           }
#         ],
#         "amendments": [
#           {
#             "amendment_id": "AM-25410-002",
#             "effective_date": "2020-06-01",
#             "introduction_text": "This amendment adds reconciliation obligations.",
#             "changes": [
#               {
#                 "clause_id": "CL-Inventory-25410",
#                 "change_type": "add",
#                 "new_version": "CL-Inventory-25410-V1"
#               }
#             ]
#           }
#         ]
#       }
#     ]
#   }
# }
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
        cust = session_data["customer"]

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

        # ✅ FIX IS HERE
        ag_all = cust.get("agreements", {})

        for ma in ag_all.get("master_agreements", []):
            create_agreement(session, ma, parent_ucn=cust["ucn_id"])

        for pa in ag_all.get("product_agreements", []):
            create_agreement(session, pa, parent_ucn=cust["ucn_id"])

 
def create_agreement(session, ag, parent_ucn: str):
    session.run(
        "MERGE (a:Agreement {agreement_id:$id}) "
        "SET a.title=$title, "
        "    a.type=$type, "
        "    a.record_no=$record_no, "
        "    a.filename=$filename, "
        "    a.container_id=$cid, "
        "    a.introduction_text=$intro "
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
            {"id": ag["agreement_id"], "md": md}
        )

    # clauses
    for cl in ag.get("clauses", []):
        create_clause(session, ag["agreement_id"], cl)

    # amendments
    for amd in ag.get("amendments", []):
        create_amendment(session, ag["agreement_id"], amd)

    # product → master relationships
    for parent in ag.get("master_relationships", []):
        session.run(
            "MATCH (child:Agreement {agreement_id:$child}) "
            "MATCH (parent:Agreement {agreement_id:$parent}) "
            "MERGE (child)-[:RELATED_TO]->(parent)",
            {"child": ag["agreement_id"], "parent": parent}
        )
 
def create_clause(session, ag_id, clause):
    session.run(
        "MERGE (cl:Clause {clause_id:$id}) SET cl.title=$title "
        "WITH cl MATCH (a:Agreement {agreement_id:$ag}) MERGE (a)-[:HAS_CLAUSE]->(cl)",
        {"id": clause["clause_id"], "title": clause["title"], "ag": ag_id}
    )
    for ver in clause.get("versions", []):
        v = clean_version(ver)
        session.run(
            "MERGE (v:ClauseVersion {version_id:$vid}) SET v += $props "
            "WITH v MATCH (cl:Clause {clause_id:$cid}) MERGE (cl)-[:HAS_VERSION]->(v)",
            {"vid": v["version_id"], "props": v, "cid": clause["clause_id"]}
        )
 
def create_amendment(session, ag_id, amd):
    session.run(
        "MERGE (am:Amendment {amendment_id:$id}) "
        "SET am.parent_id=$parent, am.effective_date=$eff, am.introduction_text=$intro "
        "WITH am MATCH (a:Agreement {agreement_id:$ag}) MERGE (a)-[:HAS_AMENDMENT]->(am)",
        {"id": amd["amendment_id"], "parent": amd.get("parent_id"),
         "eff": amd.get("effective_date"), "intro": amd.get("introduction_text"),
         "ag": ag_id}
    )
    for ch in amd.get("changes", []):
        if "new_version" in ch:
            session.run(
                "MATCH (v:ClauseVersion {version_id:$vid}) "
                "MATCH (am:Amendment {amendment_id:$amid}) "
                "MERGE (am)-[:AMENDS_CLAUSE {change_type:$ct}]->(v)",
                {"vid": ch["new_version"], "amid": amd["amendment_id"], "ct": ch.get("change_type")}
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
 
    cust = session_data["customer"]
    add_node(cust["ucn_id"], cust["name"], "Customer")
    for ch in cust.get("children", []):
        add_node(ch["ucn_id"], ch["name"], "ChildCustomer")
        add_edge(cust["ucn_id"], ch["ucn_id"], "HAS_CHILD")
 
    def process_ag(ag):
        ag_id = ag["agreement_id"]
        add_node(ag_id, ag.get("title", ag_id), "Agreement")
        add_edge(ag.get("ucn_id"), ag_id, "HAS_AGREEMENT")
 
        if "metadata" in ag:
            md_id = ag_id + "_md"
            add_node(md_id, "Metadata", "Metadata")
            add_edge(ag_id, md_id, "HAS_METADATA")
 
        for cl in ag.get("clauses", []):
            add_node(cl["clause_id"], cl["title"], "Clause")
            add_edge(ag_id, cl["clause_id"], "HAS_CLAUSE")
            for ver in cl.get("versions", []):
                add_node(ver["version_id"], ver["version_id"], "ClauseVersion")
                add_edge(cl["clause_id"], ver["version_id"], "HAS_VERSION")
 
        for amd in ag.get("amendments", []):
            add_node(amd["amendment_id"], amd["amendment_id"], "Amendment")
            add_edge(ag_id, amd["amendment_id"], "HAS_AMENDMENT")
            for ch in amd.get("changes", []):
                if "new_version" in ch:
                    add_edge(amd["amendment_id"], ch["new_version"], f"AMENDS ({ch['change_type']})")
 
        for parent in ag.get("master_relationships", []):
            if parent in nodes_added:
                add_edge(ag_id, parent, "RELATED_TO")
 
    for ma in session_data.get("agreements", {}).get("master_agreements", []):
        process_ag(ma)
    for pa in session_data.get("agreements", {}).get("product_agreements", []):
        process_ag(pa)
 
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