
# contracts_end_to_end.py
# Run in VS Code: python contracts_end_to_end.py
# Builds Neo4j graph from JSON, validates, and runs scenario queries.

import os
from datetime import datetime
from typing import Any, Dict, List, Tuple

from neo4j import GraphDatabase
import pandas as pd
from tabulate import tabulate
import matplotlib.pyplot as plt

# ----------------------------
# Configuration (edit if needed)
# ----------------------------
NEO4J_URI = os.getenv("NEO4J_URI", "neo4j://127.0.0.1:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "Kuncham@2000")

OUTPUT_EXCEL = "coverage_trace_matrix.xlsx"                # initial coverage
OUTPUT_EXCEL_AUG = "coverage_trace_matrix_augmented.xlsx"  # augmented coverage
OUTPUT_CHART = "dispute_resolution_chart.png"
OUTPUT_CHART_AUG = "dispute_resolution_chart_augmented.png"

CURRENT_DATE = datetime(2025, 12, 12)  # Given timezone context

# ----------------------------
# Augmented JSON dataset
# ----------------------------
data: Dict[str, Any] = {
  "customer": {
    "ucn_id": "UCN-1000",
    "name": "Banner Health",
    "type": "Parent",
    "children": [
      {"ucn_id": "UCN-1001", "name": "Banner University Hospital", "type": "Ship-To"},
      {"ucn_id": "UCN-1002", "name": "Banner Clinic East", "type": "Individual"},
      {"ucn_id": "UCN-2000", "name": "University of California", "type": "Parent"},
      {"ucn_id": "UCN-3000", "name": "Baptist South Florida", "type": "Parent"}
    ]
  },
  "templates": [
    {
      "template_id": "TPL-JR-001",
      "name": "DePuy Joint Reconstruction",
      "type": "Template",
      "clauses": [
        {
          "clause_id": "CL-Termination-JR",
          "title": "Termination",
          "versions": [
            {
              "version_id": "CL-Termination-JR-V1",
              "created_by": "TPL-JR-001",
              "change_type": "original",
              "effective_date": "2020-01-01",
              "clause_text": "Either party may terminate with 90 days’ written notice.",
              "references": ["523679.pdf", "523670.pdf"]
            }
          ],
          "current_version_id": "CL-Termination-JR-V1"
        }
      ]
    }
  ],
  "agreements": {
    "master_agreements": [
      {
        "agreement_id": "MA-1001",
        "container_id": "000016300~00005019",
        "ucn_id": "UCN-1000",
        "title": "Master Agreement between J&J and Banner (2007)",
        "type": "Master Agreement",
        "introduction_text": "This Master Agreement establishes commercial terms between J&J and Banner Health, effective January 1, 2007.",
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
                "effective_date": "2009-06-01",
                "change_type": "replace",
                "clause_text": "Pricing terms have been updated to reflect revised discount tiers."
              }
            ],
            "current_version_id": "CL-Pricing-001-V2"
          },
          {
            "clause_id": "CL-Term-001",
            "title": "Term",
            "versions": [
              {
                "version_id": "CL-Term-001-V1",
                "created_by": "MA-1001",
                "change_type": "original",
                "clause_text": "The Agreement shall remain effective until March 31, 2010 unless terminated earlier."
              },
              {
                "version_id": "CL-Term-001-V2",
                "created_by": "AM-2002",
                "effective_date": "2009-07-01",
                "change_type": "amend",
                "clause_text": "The Agreement term is extended to June 30, 2010."
              }
            ],
            "current_version_id": "CL-Term-001-V2"
          }
        ],
        "amendments": [
          {
            "amendment_id": "AM-2001",
            "parent_id": "MA-1001",
            "container_id": "000016300~00005019",
            "effective_date": "2009-06-01",
            "introduction_text": "This amendment updates the pricing clause for revised discount tiers.",
            "changes": [
              {
                "clause_id": "CL-Pricing-001",
                "change_type": "replace",
                "old_version": "CL-Pricing-001-V1",
                "new_version": "CL-Pricing-001-V2"
              }
            ]
          },
          {
            "amendment_id": "AM-2002",
            "parent_id": "MA-1001",
            "effective_date": "2009-07-01",
            "introduction_text": "This amendment extends the term of the agreement.",
            "changes": [
              {
                "clause_id": "CL-Term-001",
                "change_type": "amend",
                "old_version": "CL-Term-001-V1",
                "new_version": "CL-Term-001-V2"
              }
            ]
          }
        ],
        "product_agreements": ["PA-5001"]
      },
      {
        "agreement_id": "MA-2000",
        "container_id": "001018471~00073573",
        "ucn_id": "UCN-1000",
        "title": "Master Agreement with CSC Services (2010)",
        "type": "Master Agreement",
        "introduction_text": "This Master Agreement supersedes previous agreements and introduces CSC service provisions.",
        "metadata": {
          "start_date": "2010-04-01",
          "end_date": "2013-04-01",
          "effective_date": "2010-04-01",
          "business_unit": "Ethicon",
          "product_lines": ["Suture", "Endo"]
        },
        "clauses": [
          {
            "clause_id": "CL-Service-2000",
            "title": "CSC Services",
            "versions": [
              {
                "version_id": "CL-Service-2000-V1",
                "created_by": "MA-2000",
                "change_type": "original",
                "effective_date": "2010-04-01",
                "clause_text": "CSC services shall be provided for all covered facilities."
              }
            ],
            "current_version_id": "CL-Service-2000-V1"
          },
          {
            "clause_id": "CL-PriceIncrease-2000",
            "title": "Price Increase",
            "versions": [
              {
                "version_id": "CL-PriceIncrease-2000-V1",
                "created_by": "MA-2000",
                "change_type": "original",
                "effective_date": "2010-04-01",
                "clause_text": "Supplier may implement price increases annually subject to 60 days’ notice.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-PriceIncrease-2000-V1"
          },
          {
            "clause_id": "CL-RejectedProducts-2000",
            "title": "Rejected Products & Returns",
            "versions": [
              {
                "version_id": "CL-RejectedProducts-2000-V1",
                "created_by": "MA-2000",
                "change_type": "original",
                "effective_date": "2010-04-01",
                "clause_text": "Supplier agrees to cover certain expenses related to rejected products beyond the standard return policy.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-RejectedProducts-2000-V1"
          }
        ],
        "product_agreements": ["PA-5001"]
      }
    ],
    "product_agreements": [
      {
        "agreement_id": "PA-5001",
        "title": "NeuWave Product Agreement",
        "type": "Product Agreement",
        "container_id": "000016300~00005019",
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
                "effective_date": "2009-08-01",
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
      },
      {
        "agreement_id": "PA-7001",
        "title": "Energy Devices Product Agreement",
        "type": "Product Agreement",
        "container_id": "001018471~00073573",
        "ucn_id": "UCN-1001",
        "master_relationships": ["MA-2000"],
        "introduction_text": "This Product Agreement covers energy devices for Banner University Hospital.",
        "metadata": {
          "start_date": "2011-05-01",
          "end_date": "2014-05-01",
          "effective_date": "2011-05-01",
          "product_lines": ["Energy"]
        },
        "clauses": [
          {
            "clause_id": "CL-Energy-7001",
            "title": "Energy Device Pricing",
            "versions": [
              {
                "version_id": "CL-Energy-7001-V1",
                "created_by": "PA-7001",
                "change_type": "original",
                "effective_date": "2011-05-01",
                "clause_text": "Energy device pricing shall follow standard CSC pricing."
              }
            ],
            "current_version_id": "CL-Energy-7001-V1"
          }
        ],
        "amendments": []
      },

      # Augmented JR Product Agreements (Single Site) for scenarios
      {
        "agreement_id": "PA-JR-Banner-SS",
        "title": "JR Product Agreement - Banner (Single Site)",
        "type": "Product Agreement",
        "container_id": "JR-BNR-SS-001",
        "ucn_id": "UCN-1000",
        "template_relationships": ["TPL-JR-001"],
        "metadata": {
          "start_date": "2025-06-01",
          "end_date": "2026-01-05",
          "effective_date": "2025-06-01",
          "site_type": "Single Site",
          "product_lines": ["Joint Reconstruction"]
        },
        "clauses": [
          {
            "clause_id": "CL-Termination-JR-BNR",
            "title": "Termination",
            "versions": [
              {
                "version_id": "CL-Termination-JR-BNR-V1",
                "created_by": "PA-JR-Banner-SS",
                "change_type": "original",
                "effective_date": "2025-06-01",
                "clause_text": "Supplier may terminate only with 120 days’ written notice.",
                "references": ["523679.pdf"]
              }
            ],
            "current_version_id": "CL-Termination-JR-BNR-V1"
          },
          {
            "clause_id": "CL-Dispute-BNR",
            "title": "Dispute Resolution",
            "versions": [
              {
                "version_id": "CL-Dispute-BNR-V1",
                "created_by": "PA-JR-Banner-SS",
                "change_type": "original",
                "effective_date": "2025-06-01",
                "clause_text": "Disputes shall be resolved in federal courts.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-Dispute-BNR-V1"
          }
        ],
        "amendments": [
          {
            "amendment_id": "AM-JR-BNR-EXT-2024",
            "effective_date": "2024-10-15",
            "introduction_text": "(Synthetic demo) Amendment extending term.",
            "changes": [
              {
                "clause_id": "CL-Termination-JR-BNR",
                "change_type": "amend",
                "old_version": "CL-Termination-JR-BNR-V1",
                "new_version": "CL-Termination-JR-BNR-V1"
              }
            ]
          }
        ]
      },
      {
        "agreement_id": "PA-JR-UC-SS",
        "title": "JR Product Agreement - University of California (Single Site)",
        "type": "Product Agreement",
        "container_id": "JR-UC-SS-001",
        "ucn_id": "UCN-2000",
        "template_relationships": ["TPL-JR-001"],
        "metadata": {
          "start_date": "2025-03-01",
          "end_date": "2026-02-15",
          "effective_date": "2025-03-01",
          "site_type": "Single Site",
          "product_lines": ["Joint Reconstruction"]
        },
        "clauses": [
          {
            "clause_id": "CL-Termination-JR-UC",
            "title": "Termination",
            "versions": [
              {
                "version_id": "CL-Termination-JR-UC-V1",
                "created_by": "PA-JR-UC-SS",
                "change_type": "original",
                "effective_date": "2025-03-01",
                "clause_text": "Supplier may terminate only with 120 days’ written notice.",
                "references": ["523670.pdf"]
              }
            ],
            "current_version_id": "CL-Termination-JR-UC-V1"
          },
          {
            "clause_id": "CL-Audit-UC",
            "title": "Audit",
            "versions": [
              {
                "version_id": "CL-Audit-UC-V1",
                "created_by": "PA-JR-UC-SS",
                "change_type": "original",
                "effective_date": "2025-03-01",
                "clause_text": "Paragraph 2.31 Audit",
                "references": ["523670.pdf"]
              }
            ],
            "current_version_id": "CL-Audit-UC-V1"
          },
          {
            "clause_id": "CL-ForcedLabor-UC",
            "title": "Forced Labor Certification",
            "versions": [
              {
                "version_id": "CL-ForcedLabor-UC-V1",
                "created_by": "PA-JR-UC-SS",
                "change_type": "original",
                "effective_date": "2025-03-01",
                "clause_text": "(Synthetic demo) Certification regarding forced labor is required.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-ForcedLabor-UC-V1"
          },
          {
            "clause_id": "CL-Dispute-UC",
            "title": "Dispute Resolution",
            "versions": [
              {
                "version_id": "CL-Dispute-UC-V1",
                "created_by": "PA-JR-UC-SS",
                "change_type": "original",
                "effective_date": "2025-03-01",
                "clause_text": "Disputes shall be resolved by arbitration.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-Dispute-UC-V1"
          }
        ],
        "amendments": []
      },
      {
        "agreement_id": "PA-JR-BPT-SS",
        "title": "JR Product Agreement - Baptist South Florida (Single Site)",
        "type": "Product Agreement",
        "container_id": "JR-BPT-SS-001",
        "ucn_id": "UCN-3000",
        "template_relationships": ["TPL-JR-001"],
        "metadata": {
          "start_date": "2025-02-01",
          "end_date": "2026-01-30",
          "effective_date": "2025-02-01",
          "site_type": "Single Site",
          "product_lines": ["Joint Reconstruction"]
        },
        "clauses": [
          {
            "clause_id": "CL-Audit-BPT",
            "title": "Audit",
            "versions": [
              {
                "version_id": "CL-Audit-BPT-V1",
                "created_by": "PA-JR-BPT-SS",
                "change_type": "original",
                "effective_date": "2025-02-01",
                "clause_text": "Paragraph 2.31 Audit",
                "references": ["523670.pdf"]
              }
            ],
            "current_version_id": "CL-Audit-BPT-V1"
          },
          {
            "clause_id": "CL-Dispute-BPT",
            "title": "Dispute Resolution",
            "versions": [
              {
                "version_id": "CL-Dispute-BPT-V1",
                "created_by": "PA-JR-BPT-SS",
                "change_type": "original",
                "effective_date": "2025-02-01",
                "clause_text": "Disputes shall be resolved in state courts.",
                "synthetic_demo": True
              }
            ],
            "current_version_id": "CL-Dispute-BPT-V1"
          }
        ],
        "amendments": []
      },

      # NeuWave PA (2023) for Banner – New Technology
      {
        "agreement_id": "PA-NeuWave-2023-BNR",
        "title": "NeuWave Product Agreement (2023)",
        "type": "Product Agreement",
        "container_id": "NW-BNR-2023-001",
        "ucn_id": "UCN-1000",
        "metadata": {
          "start_date": "2023-01-01",
          "end_date": "2026-01-01",
          "effective_date": "2023-01-01",
          "product_lines": ["NeuWave"]
        },
        "clauses": [
          {
            "clause_id": "CL-NewTech-NW-2023",
            "title": "New Technology",
            "versions": [
              {
                "version_id": "CL-NewTech-NW-2023-V1",
                "created_by": "PA-NeuWave-2023-BNR",
                "change_type": "original",
                "effective_date": "2023-01-01",
                "clause_text": "Paragraph 1.121 NeuWave contract language…",
                "references": ["523679.pdf", "523670.pdf", "523671.pdf"]
              }
            ],
            "current_version_id": "CL-NewTech-NW-2023-V1"
          }
        ],
        "amendments": []
      }
    ],
    "independent_agreements": [
      {
        "agreement_id": "IA-25410",
        "container_id": "000011605~00025410",
        "ucn_id": "UCN-1002",
        "type": "Independent Agreement",
        "title": "Consignment Agreement for Banner Clinic East",
        "introduction_text": "This independent agreement covers consignment inventory responsibilities.",
        "metadata": {
          "start_date": "2019-01-15",
          "end_date": "2022-01-14",
          "effective_date": "2019-01-15"
        },
        "clauses": [
          {
            "clause_id": "CL-Risk-25410",
            "title": "Risk of Loss",
            "versions": [
              {
                "version_id": "CL-Risk-25410-V1",
                "created_by": "IA-25410",
                "change_type": "original",
                "effective_date": "2019-01-15",
                "clause_text": "Banner Clinic East is responsible for risk of loss of consigned goods."
              }
            ],
            "current_version_id": "CL-Risk-25410-V1"
          },
          {
            "clause_id": "CL-Inventory-25410",
            "title": "Inventory Reconciliation",
            "versions": [
              {
                "version_id": "CL-Inventory-25410-V1",
                "created_by": "AM-25410-002",
                "effective_date": "2020-06-01",
                "change_type": "add",
                "clause_text": "(Text not provided) Reconciliation obligations added by amendment AM-25410-002."
              }
            ],
            "current_version_id": "CL-Inventory-25410-V1"
          }
        ],
        "amendments": [
          {
            "amendment_id": "AM-25410-002",
            "effective_date": "2020-06-01",
            "introduction_text": "This amendment adds reconciliation obligations.",
            "changes": [
              {
                "clause_id": "CL-Inventory-25410",
                "change_type": "add",
                "new_version": "CL-Inventory-25410-V1"
              }
            ]
          }
        ]
      }
    ]
  }
}

# --------------- Neo4j helpers ---------------

def connect_neo4j(uri: str, user: str, password: str):
    driver = GraphDatabase.driver(uri, auth=(user, password))
    return driver

def run_write(tx, query: str, params: Dict[str, Any] = None):
    return tx.run(query, params or {})

def create_constraints(session):
    # Neo4j 5 syntax with IF NOT EXISTS
    constraints = [
        "CREATE CONSTRAINT customer_ucn IF NOT EXISTS FOR (c:Customer) REQUIRE c.ucn_id IS UNIQUE",
        "CREATE CONSTRAINT agreement_id IF NOT EXISTS FOR (a:Agreement) REQUIRE a.agreement_id IS UNIQUE",
        "CREATE CONSTRAINT clause_id IF NOT EXISTS FOR (c:Clause) REQUIRE c.clause_id IS UNIQUE",
        "CREATE CONSTRAINT clause_ver_id IF NOT EXISTS FOR (cv:ClauseVersion) REQUIRE cv.version_id IS UNIQUE",
        "CREATE CONSTRAINT amendment_id IF NOT EXISTS FOR (am:Amendment) REQUIRE am.agreement_id IS UNIQUE",
        "CREATE CONSTRAINT productline_name IF NOT EXISTS FOR (pl:ProductLine) REQUIRE pl.name IS UNIQUE",
        "CREATE CONSTRAINT template_id IF NOT EXISTS FOR (t:Template) REQUIRE t.template_id IS UNIQUE"
    ]
    for q in constraints:
        session.execute_write(run_write, q)

def set_customer_graph(session, cust: Dict[str, Any]):
    q_cust = """
    MERGE (c:Customer {ucn_id:$ucn_id})
    SET c.name=$name, c.type=$type
    """
    session.execute_write(run_write, q_cust, {"ucn_id": cust["ucn_id"], "name": cust["name"], "type": cust["type"]})

    for child in cust.get("children", []):
        session.execute_write(run_write, q_cust, {"ucn_id": child["ucn_id"], "name": child["name"], "type": child["type"]})
        q_rel = """
        MATCH (p:Customer {ucn_id:$p}), (ch:Customer {ucn_id:$ch})
        MERGE (p)-[:HAS_CHILD]->(ch)
        """
        session.execute_write(run_write, q_rel, {"p": cust["ucn_id"], "ch": child["ucn_id"]})

def set_templates(session, templates: List[Dict[str, Any]]):
    for tpl in templates:
        q_tpl = """
        MERGE (t:Template {template_id:$id})
        SET t.name=$name, t.type=$type
        """
        session.execute_write(run_write, q_tpl, {"id": tpl["template_id"], "name": tpl["name"], "type": tpl.get("type")})
        for cl in tpl.get("clauses", []):
            q_clause = """
            MERGE (cl:Clause {clause_id:$cid})
            SET cl.title=$title
            """
            session.execute_write(run_write, q_clause, {"cid": cl["clause_id"], "title": cl.get("title")})
            q_tpl_has_clause = """
            MATCH (t:Template {template_id:$tid}), (cl:Clause {clause_id:$cid})
            MERGE (t)-[:HAS_CLAUSE]->(cl)
            """
            session.execute_write(run_write, q_tpl_has_clause, {"tid": tpl["template_id"], "cid": cl["clause_id"]})
            # versions
            for v in cl.get("versions", []):
                q_ver = """
                MERGE (cv:ClauseVersion {version_id:$vid})
                SET cv.clause_text=$text, cv.change_type=$ctype, cv.effective_date=$edate
                """
                session.execute_write(run_write, q_ver, {
                    "vid": v["version_id"],
                    "text": v.get("clause_text"),
                    "ctype": v.get("change_type"),
                    "edate": v.get("effective_date")
                })
                q_has_ver = """
                MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid})
                MERGE (cl)-[:HAS_VERSION]->(cv)
                """
                session.execute_write(run_write, q_has_ver, {"cid": cl["clause_id"], "vid": v["version_id"]})
            if cl.get("current_version_id"):
                q_curr = """
                MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid})
                MERGE (cl)-[:CURRENT_VERSION]->(cv)
                """
                session.execute_write(run_write, q_curr, {"cid": cl["clause_id"], "vid": cl["current_version_id"]})

def set_agreements(session, agreements: Dict[str, Any]):
    def upsert_ag(ag: Dict[str, Any], label: str):
        q_ag = f"""
        MERGE (a:Agreement:{label} {{agreement_id:$id}})
        SET a.title=$title, a.container_id=$container_id, a.type=$type, a.ucn_id=$ucn_id,
            a.start_date=$start_date, a.end_date=$end_date, a.effective_date=$effective_date,
            a.site_type=$site_type
        """
        md = ag.get("metadata", {})
        params = {
            "id": ag["agreement_id"],
            "title": ag.get("title"),
            "container_id": ag.get("container_id"),
            "type": ag.get("type"),
            "ucn_id": ag.get("ucn_id"),
            "start_date": md.get("start_date"),
            "end_date": md.get("end_date"),
            "effective_date": md.get("effective_date"),
            "site_type": md.get("site_type")
        }
        session.execute_write(run_write, q_ag, params)

        # link to customer
        q_cust_rel = """
        MATCH (c:Customer {ucn_id:$c}), (a:Agreement {agreement_id:$a})
        MERGE (c)-[:HAS_AGREEMENT]->(a)
        """
        session.execute_write(run_write, q_cust_rel, {"c": ag.get("ucn_id"), "a": ag["agreement_id"]})

        # Product lines
        for pl in md.get("product_lines", []):
            q_pl = "MERGE (pl:ProductLine {name:$name})"
            session.execute_write(run_write, q_pl, {"name": pl})
            q_ag_pl = """
            MATCH (a:Agreement {agreement_id:$a}), (pl:ProductLine {name:$name})
            MERGE (a)-[:COVERS_PRODUCT_LINE]->(pl)
            """
            session.execute_write(run_write, q_ag_pl, {"a": ag["agreement_id"], "name": pl})

        # Template relationships (augmented dataset)
        for tpl_id in ag.get("template_relationships", []):
            q_use_tpl = """
            MATCH (a:Agreement {agreement_id:$a}), (t:Template {template_id:$tid})
            MERGE (a)-[:USES_TEMPLATE]->(t)
            """
            session.execute_write(run_write, q_use_tpl, {"a": ag["agreement_id"], "tid": tpl_id})

        # Clauses
        for cl in ag.get("clauses", []):
            q_clause = "MERGE (cl:Clause {clause_id:$cid}) SET cl.title=$title"
            session.execute_write(run_write, q_clause, {"cid": cl["clause_id"], "title": cl.get("title")})
            q_ag_clause = """
            MATCH (a:Agreement {agreement_id:$a}), (cl:Clause {clause_id:$cid})
            MERGE (a)-[:HAS_CLAUSE]->(cl)
            """
            session.execute_write(run_write, q_ag_clause, {"a": ag["agreement_id"], "cid": cl["clause_id"]})
            for v in cl.get("versions", []):
                q_ver = """
                MERGE (cv:ClauseVersion {version_id:$vid})
                SET cv.clause_text=$text, cv.change_type=$ctype, cv.effective_date=$edate
                """
                session.execute_write(run_write, q_ver, {
                    "vid": v["version_id"],
                    "text": v.get("clause_text"),
                    "ctype": v.get("change_type"),
                    "edate": v.get("effective_date")
                })
                q_has_ver = """
                MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid})
                MERGE (cl)-[:HAS_VERSION]->(cv)
                """
                session.execute_write(run_write, q_has_ver, {"cid": cl["clause_id"], "vid": v["version_id"]})
                creator = v.get("created_by")
                if creator:
                    # If creator looks like an agreement id, MERGE that Agreement node minimally
                    label_guess = "Agreement"  # generic; could be Amendment too
                    if creator.startswith(("MA-", "PA-", "IA-")):
                        q_creator = "MERGE (src:Agreement {agreement_id:$id})"
                        session.execute_write(run_write, q_creator, {"id": creator})
                        q_created = """
                        MATCH (cv:ClauseVersion {version_id:$vid}), (src:Agreement {agreement_id:$id})
                        MERGE (src)-[:CREATED_VERSION]->(cv)
                        """
                        session.execute_write(run_write, q_created, {"vid": v["version_id"], "id": creator})
                    elif creator.startswith("AM-"):
                        q_creator = "MERGE (src:Amendment {agreement_id:$id})"
                        session.execute_write(run_write, q_creator, {"id": creator})
                        q_created = """
                        MATCH (cv:ClauseVersion {version_id:$vid}), (src:Amendment {agreement_id:$id})
                        MERGE (src)-[:CREATED_VERSION]->(cv)
                        """
                        session.execute_write(run_write, q_created, {"vid": v["version_id"], "id": creator})

            if cl.get("current_version_id"):
                q_curr = """
                MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid})
                MERGE (cl)-[:CURRENT_VERSION]->(cv)
                """
                session.execute_write(run_write, q_curr, {"cid": cl["clause_id"], "vid": cl["current_version_id"]})

        # Amendments
        for am in ag.get("amendments", []):
            q_am = """
            MERGE (am:Amendment {agreement_id:$id})
            SET am.effective_date=$edate, am.introduction_text=$intro
            """
            session.execute_write(run_write, q_am, {"id": am["amendment_id"], "edate": am.get("effective_date"), "intro": am.get("introduction_text")})
            q_ag_am = """
            MATCH (a:Agreement {agreement_id:$a}), (am:Amendment {agreement_id:$id})
            MERGE (a)-[:HAS_AMENDMENT]->(am)
            """
            session.execute_write(run_write, q_ag_am, {"a": ag["agreement_id"], "id": am["amendment_id"]})
            for ch in am.get("changes", []):
                q_change = """
                MATCH (cl:Clause {clause_id:$cid}), (am:Amendment {agreement_id:$amid})
                MERGE (am)-[:CHANGES_CLAUSE {change_type:$ctype}]->(cl)
                """
                session.execute_write(run_write, q_change, {"cid": ch.get("clause_id"), "amid": am["amendment_id"], "ctype": ch.get("change_type")})
                if ch.get("old_version"):
                    q_old = """
                    MATCH (cv:ClauseVersion {version_id:$vid}), (am:Amendment {agreement_id:$amid})
                    MERGE (am)-[:AFFECTS_OLD_VERSION]->(cv)
                    """
                    session.execute_write(run_write, q_old, {"vid": ch["old_version"], "amid": am["amendment_id"]})
                if ch.get("new_version"):
                    q_new = """
                    MATCH (cv:ClauseVersion {version_id:$vid}), (am:Amendment {agreement_id:$amid})
                    MERGE (am)-[:AFFECTS_NEW_VERSION]->(cv)
                    """
                    session.execute_write(run_write, q_new, {"vid": ch["new_version"], "amid": am["amendment_id"]})

        # Link product agreements to masters (original dataset)
        for mid in ag.get("master_relationships", []):
            q_link_master = """
            MATCH (pa:Agreement {agreement_id:$pa}), (ma:Agreement {agreement_id:$ma})
            MERGE (pa)-[:LINKED_TO_MASTER]->(ma)
            """
            session.execute_write(run_write, q_link_master, {"pa": ag["agreement_id"], "ma": mid})

    for ma in agreements.get("master_agreements", []):
        upsert_ag(ma, "Master")
    for pa in agreements.get("product_agreements", []):
        upsert_ag(pa, "Product")
    for ia in agreements.get("independent_agreements", []):
        upsert_ag(ia, "Independent")

# --------------- Scenario Queries ---------------

def scenario1_termination_comparison(session) -> pd.DataFrame:
    q = """
    MATCH (t:Template {name:'DePuy Joint Reconstruction'})
          -[:HAS_CLAUSE]->(tplClause {title:'Termination'})
          -[:CURRENT_VERSION]->(tplVer:ClauseVersion)

    MATCH (cust:Customer)-[:HAS_AGREEMENT]->(pa:Agreement:Product)-[:USES_TEMPLATE]->(t)
    WHERE cust.ucn_id IN ['UCN-1000','UCN-2000','UCN-3000']
      AND pa.site_type = 'Single Site'

    MATCH (pa)-[:HAS_CLAUSE]->(ctrClause {title:'Termination'})
          -[:CURRENT_VERSION]->(ctrVer:ClauseVersion)

    RETURN cust.name AS Customer,
           pa.agreement_id AS Agreement,
           pa.title AS Title,
           tplVer.clause_text AS TemplateClause,
           ctrVer.clause_text AS ContractClause
    ORDER BY Customer, Agreement
    """
    rows = list(session.run(q))
    df = pd.DataFrame([r.data() for r in rows])
    # Add Difference column
    def diff(row):
        tpl = row.get("TemplateClause","") or ""
        ctr = row.get("ContractClause","") or ""
        if ("90 days" in tpl) and ("120 days" in ctr):
            return "termination timeline extended"
        return "n/a"
    if not df.empty:
        df["Difference"] = df.apply(diff, axis=1)
    return df

def scenario2_new_technology_banner_2023(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(pa:Agreement:Product)
    WHERE pa.title CONTAINS 'NeuWave' AND pa.start_date STARTS WITH '2023'
    MATCH (pa)-[:HAS_CLAUSE]->(cl {title:'New Technology'})-[:CURRENT_VERSION]->(cv)
    RETURN pa.agreement_id AS Agreement, pa.title AS Title, cv.clause_text AS NewTechnologyLanguage
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario2_forced_labor_uc(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-2000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    MATCH (ag)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cl.title) CONTAINS 'forced labor'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause, cv.clause_text AS Text
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario3_audit_banner_uc(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE ag.ucn_id IN ['UCN-1000','UCN-2000'] AND (
      toLower(cl.title) CONTAINS 'audit' OR toLower(cv.clause_text) CONTAINS 'audit'
    )
    RETURN DISTINCT ag.ucn_id AS CustomerUCN, ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    ORDER BY CustomerUCN, Agreement
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario4_expiring_30days_banner(session) -> pd.DataFrame:
    # Neo4j does not know CURRENT_DATE; use the given date
    q = """
    WITH date('2025-12-12') AS today
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    WHERE ag.end_date IS NOT NULL
    WITH today, ag, date(ag.end_date) AS ed
    WHERE duration.between(today, ed).days >= 0
      AND duration.between(today, ed).days <= 30
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, ag.end_date AS EndDate
    ORDER BY ed ASC
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario4_extended_via_amendment_banner(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    MATCH (ag)-[:HAS_AMENDMENT]->(am:Amendment)-[:CHANGES_CLAUSE]->(cl)
    WHERE toLower(cl.clause_id) CONTAINS 'term'
    WITH ag, max(am.effective_date) AS LatestAmendmentEffective
    RETURN DISTINCT ag.agreement_id AS Agreement, ag.title AS Title, LatestAmendmentEffective
    ORDER BY LatestAmendmentEffective DESC
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario5_price_increase(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cl.title) CONTAINS 'price increase'
       OR toLower(cv.clause_text) CONTAINS 'price increase'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario5_rejected_products(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cv.clause_text) CONTAINS 'rejected products'
      AND toLower(cv.clause_text) CONTAINS 'return policy'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    """
    rows = list(session.run(q))
    return pd.DataFrame([r.data() for r in rows])

def scenario5_dispute_resolution_counts(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl {title:'Dispute Resolution'})-[:CURRENT_VERSION]->(cv)
    WITH ag,
         CASE
           WHEN toLower(cv.clause_text) CONTAINS 'arbitration' THEN 'Arbitration'
           WHEN toLower(cv.clause_text) CONTAINS 'federal court' OR toLower(cv.clause_text) CONTAINS 'federal courts' THEN 'Federal Courts'
           WHEN toLower(cv.clause_text) CONTAINS 'state court'  OR toLower(cv.clause_text) CONTAINS 'state courts'  THEN 'State Courts'
           ELSE 'Other'
         END AS Resolution
    RETURN Resolution, count(*) AS Count
    ORDER BY Count DESC
    """
    rows = list(session.run(q))
    return pd.DataFrame    
    # return pd.DataFrame([r.data() for r in rows])

# --------------- Utility: Print & Save ---------------

def print_df(df: pd.DataFrame, title: str):
    print("\n" + "="*len(title))
    print(title)
    print("="*len(title))
    if df.empty:
        print("No rows.")
    else:
        print(tabulate(df, headers='keys', tablefmt='github', showindex=False))

def save_excel(tables: List[Tuple[str, pd.DataFrame]], path: str):
    import pandas as pd
    from pandas import DataFrame
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        for name, df in tables:
            if df is None or not isinstance(df, pd.DataFrame):
                print(f"[warn]{name} is not df.skipping")
                continue
            # Excel limits sheet names to 31 chars
            sheet = name[:31]
            df.to_excel(writer, sheet_name=sheet, index=False)
    print(f"[Saved] {path}")

def save_dispute_chart(df_counts: pd.DataFrame, path: str):
    plt.figure(figsize=(8, 5))
    if df_counts.empty:
        plt.text(0.5, 0.5, 'No dispute resolution clauses detected', ha='center', va='center')
        plt.axis('off')
    else:
        df_counts.set_index("Resolution")["Count"].plot(kind='bar', color=['#1f77b4', '#ff7f0e', '#2ca02c'])
        plt.title('Dispute Resolution Types Across Agreements')
        plt.xlabel('Resolution Type')
        plt.ylabel('Count')
        plt.tight_layout()
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"[Saved] {path}")

# --------------- Main orchestration ---------------

def main():
    print(f"Connecting to Neo4j at {NEO4J_URI} as {NEO4J_USER} ...")
    driver = connect_neo4j(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    with driver.session() as session:
        print("Creating constraints ...")
        create_constraints(session)

        print("Upserting Customers ...")
        set_customer_graph(session, data["customer"])

        print("Upserting Templates ...")
        set_templates(session, data.get("templates", []))

        print("Upserting Agreements ...")
        set_agreements(session, data["agreements"])

        # ------------------- Scenario queries -------------------
        print("\nRunning scenario queries (augmented dataset) ...")

        df1 = scenario1_termination_comparison(session)
        df2a = scenario2_new_technology_banner_2023(session)
        df2b = scenario2_forced_labor_uc(session)
        df3 = scenario3_audit_banner_uc(session)
        df4a = scenario4_expiring_30days_banner(session)
        df4b = scenario4_extended_via_amendment_banner(session)
        df5a = scenario5_price_increase(session)
        df5b = scenario5_rejected_products(session)
        df5c = scenario5_dispute_resolution_counts(session)

        print_df(df1, "Scenario 1 – JR Termination: Template vs Contracts")
        print_df(df2a, "Scenario 2a – Banner NeuWave 2023 New Technology")
        print_df(df2b, "Scenario 2b – UC Forced Labor Certification")
        print_df(df3, "Scenario 3 – Audit Rights (Banner & UC)")
        print_df(df4a, "Scenario 4a – Expiring in Next 30 Days (Banner)")
        print_df(df4b, "Scenario 4b – Extended via Amendment (Banner)")
        print_df(df5a, "Scenario 5a – Price Increase Language (All Agreements)")
        print_df(df5b, "Scenario 5b – Rejected Products beyond Return Policy")
        print_df(df5c, "Scenario 5c – Dispute Resolution Counts")

        # Save artifacts
        save_excel([
            ("Scenario1_Termination", df1),
            ("Scenario2_NewTech", df2a),
            ("Scenario2_ForcedLabor_UC", df2b),
            ("Scenario3_AuditRights", df3),
            ("Scenario4_ExpiringSoon_Banner", df4a),
            ("Scenario4_ExtendedViaAmendment_Banner", df4b),
            ("Scenario5_PriceIncrease", df5a),
            ("Scenario5_RejectedProducts", df5b),
            ("Scenario5_DisputeResolution", df5c),
        ], OUTPUT_EXCEL_AUG)

        save_dispute_chart(df5c, OUTPUT_CHART_AUG)

        # ------------------- Simple consistency check -------------------
        # Compare basic node/edge counts reported by Neo4j (approx) vs expectations.
        # NOTE: This does not draw; it's a quick sanity check.
        c_nodes = session.run("MATCH (n) RETURN count(n) AS cnt").single()["cnt"]
        c_rels = session.run("MATCH ()-[r]->() RETURN count(r) AS cnt").single()["cnt"]
        print("\n[Graph Summary] Nodes:", c_nodes, "| Relationships:", c_rels)

    driver.close()
    print("\nDone.")

if __name__ == "__main__":
    main()
