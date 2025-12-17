
# neo4j_contracts_graph_cli.py
# Run in VS Code: python neo4j_contracts_graph_cli.py
# Connects to Neo4j, seeds augmented data, routes manual prompts to scenario queries,
# and GENERATES GRAPHS dynamically according to the user prompt.

import os
from datetime import datetime
from typing import Any, Dict, List, Tuple, Optional

from neo4j import GraphDatabase
import pandas as pd
from tabulate import tabulate
import matplotlib.pyplot as plt
import networkx as nx
import configparser
# ----------------------------
# Configuration (edit if needed)
# ----------------------------
config = configparser.ConfigParser()
config.read('configs/config.ini')

NEO4J_URI = config['NEO4J']['URI']
NEO4J_USER = config['NEO4J']['USER']
NEO4J_PASSWORD = config['NEO4J']['PASSWORD']

OUT_DIR = "graphs"  # directory to save generated PNGs
OUTPUT_EXCEL = "coverage_trace_matrix_augmented.xlsx"
CURRENT_DATE = datetime(2025, 12, 12)  # Given context (Fri, 12 Dec 2025)

# Color palette for graph drawing
TYPE_COLORS = {
    "Customer": "#1f77b4",
    "Master": "#2ca02c",
    "Product": "#ff7f0e",
    "Independent": "#9467bd",
    "Template": "#bcbd22",
    "Clause": "#8c564b",
    "ClauseVersion": "#17becf",
    "Amendment": "#d62728",
    "ProductLine": "#7f7f7f",
    "Other": "#cccccc"
}

# ----------------------------
# Augmented JSON dataset (satisfies scenarios)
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
                "effective_date": "2007-01-01",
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
                "effective_date": "2007-01-01",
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
                "effective_date": "2009-01-01",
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
    return GraphDatabase.driver(uri, auth=(user, password))

def run_write(tx, query: str, params: Dict[str, Any] = None):
    return tx.run(query, params or {})

def create_constraints(session):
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
    q_cust = "MERGE (c:Customer {ucn_id:$ucn_id}) SET c.name=$name, c.type=$type"
    session.execute_write(run_write, q_cust, {"ucn_id": cust["ucn_id"], "name": cust["name"], "type": cust["type"]})
    for child in cust.get("children", []):
        session.execute_write(run_write, q_cust, {"ucn_id": child["ucn_id"], "name": child["name"], "type": child["type"]})
        q_rel = "MATCH (p:Customer {ucn_id:$p}), (ch:Customer {ucn_id:$ch}) MERGE (p)-[:HAS_CHILD]->(ch)"
        session.execute_write(run_write, q_rel, {"p": cust["ucn_id"], "ch": child["ucn_id"]})

def set_templates(session, templates: List[Dict[str, Any]]):
    for tpl in templates:
        q_tpl = "MERGE (t:Template {template_id:$id}) SET t.name=$name, t.type=$type"
        session.execute_write(run_write, q_tpl, {"id": tpl["template_id"], "name": tpl["name"], "type": tpl.get("type")})
        for cl in tpl.get("clauses", []):
            session.execute_write(run_write, "MERGE (cl:Clause {clause_id:$cid}) SET cl.title=$title", {"cid": cl["clause_id"], "title": cl.get("title")})
            session.execute_write(run_write, "MATCH (t:Template {template_id:$tid}), (cl:Clause {clause_id:$cid}) MERGE (t)-[:HAS_CLAUSE]->(cl)", {"tid": tpl["template_id"], "cid": cl["clause_id"]})
            for v in cl.get("versions", []):
                session.execute_write(run_write, "MERGE (cv:ClauseVersion {version_id:$vid}) SET cv.clause_text=$text, cv.change_type=$ctype, cv.effective_date=$edate", {
                    "vid": v["version_id"], "text": v.get("clause_text"), "ctype": v.get("change_type"), "edate": v.get("effective_date")
                })
                session.execute_write(run_write, "MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid}) MERGE (cl)-[:HAS_VERSION]->(cv)", {"cid": cl["clause_id"], "vid": v["version_id"]})
            if cl.get("current_version_id"):
                session.execute_write(run_write, "MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid}) MERGE (cl)-[:CURRENT_VERSION]->(cv)", {"cid": cl["clause_id"], "vid": cl["current_version_id"]})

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

        session.execute_write(run_write, "MATCH (c:Customer {ucn_id:$c}), (a:Agreement {agreement_id:$a}) MERGE (c)-[:HAS_AGREEMENT]->(a)", {"c": ag.get("ucn_id"), "a": ag["agreement_id"]})

        for pl in md.get("product_lines", []):
            session.execute_write(run_write, "MERGE (pl:ProductLine {name:$name})", {"name": pl})
            session.execute_write(run_write, "MATCH (a:Agreement {agreement_id:$a}), (pl:ProductLine {name:$name}) MERGE (a)-[:COVERS_PRODUCT_LINE]->(pl)", {"a": ag["agreement_id"], "name": pl})

        for tpl_id in ag.get("template_relationships", []):
            session.execute_write(run_write, "MATCH (a:Agreement {agreement_id:$a}), (t:Template {template_id:$tid}) MERGE (a)-[:USES_TEMPLATE]->(t)", {"a": ag["agreement_id"], "tid": tpl_id})

        for cl in ag.get("clauses", []):
            session.execute_write(run_write, "MERGE (cl:Clause {clause_id:$cid}) SET cl.title=$title", {"cid": cl["clause_id"], "title": cl.get("title")})
            session.execute_write(run_write, "MATCH (a:Agreement {agreement_id:$a}), (cl:Clause {clause_id:$cid}) MERGE (a)-[:HAS_CLAUSE]->(cl)", {"a": ag["agreement_id"], "cid": cl["clause_id"]})
            for v in cl.get("versions", []):
                session.execute_write(run_write, "MERGE (cv:ClauseVersion {version_id:$vid}) SET cv.clause_text=$text, cv.change_type=$ctype, cv.effective_date=$edate", {
                    "vid": v["version_id"], "text": v.get("clause_text"), "ctype": v.get("change_type"), "edate": v.get("effective_date")
                })
                session.execute_write(run_write, "MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid}) MERGE (cl)-[:HAS_VERSION]->(cv)", {"cid": cl["clause_id"], "vid": v["version_id"]})
                creator = v.get("created_by")
                if creator:
                    if creator.startswith(("MA-", "PA-", "IA-")):
                        session.execute_write(run_write, "MERGE (src:Agreement {agreement_id:$id})", {"id": creator})
                        session.execute_write(run_write, "MATCH (cv:ClauseVersion {version_id:$vid}), (src:Agreement {agreement_id:$id}) MERGE (src)-[:CREATED_VERSION]->(cv)", {"vid": v["version_id"], "id": creator})
                    elif creator.startswith("AM-"):
                        session.execute_write(run_write, "MERGE (src:Amendment {agreement_id:$id})", {"id": creator})
                        session.execute_write(run_write, "MATCH (cv:ClauseVersion {version_id:$vid}), (src:Amendment {agreement_id:$id}) MERGE (src)-[:CREATED_VERSION]->(cv)", {"vid": v["version_id"], "id": creator})

            if cl.get("current_version_id"):
                session.execute_write(run_write, "MATCH (cl:Clause {clause_id:$cid}), (cv:ClauseVersion {version_id:$vid}) MERGE (cl)-[:CURRENT_VERSION]->(cv)", {"cid": cl["clause_id"], "vid": cl["current_version_id"]})

        for am in ag.get("amendments", []):
            session.execute_write(run_write, "MERGE (am:Amendment {agreement_id:$id}) SET am.effective_date=$edate, am.introduction_text=$intro", {"id": am["amendment_id"], "edate": am.get("effective_date"), "intro": am.get("introduction_text")})
            session.execute_write(run_write, "MATCH (a:Agreement {agreement_id:$a}), (am:Amendment {agreement_id:$id}) MERGE (a)-[:HAS_AMENDMENT]->(am)", {"a": ag["agreement_id"], "id": am["amendment_id"]})
            for ch in am.get("changes", []):
                session.execute_write(run_write, "MATCH (cl:Clause {clause_id:$cid}), (am:Amendment {agreement_id:$amid}) MERGE (am)-[:CHANGES_CLAUSE {change_type:$ctype}]->(cl)", {"cid": ch.get("clause_id"), "amid": am["amendment_id"], "ctype": ch.get("change_type")})
                if ch.get("old_version"):
                    session.execute_write(run_write, "MATCH (cv:ClauseVersion {version_id:$vid}), (am:Amendment {agreement_id:$amid}) MERGE (am)-[:AFFECTS_OLD_VERSION]->(cv)", {"vid": ch["old_version"], "amid": am["amendment_id"]})
                if ch.get("new_version"):
                    session.execute_write(run_write, "MATCH (cv:ClauseVersion {version_id:$vid}), (am:Amendment {agreement_id:$amid}) MERGE (am)-[:AFFECTS_NEW_VERSION]->(cv)", {"vid": ch["new_version"], "amid": am["amendment_id"]})

        for mid in ag.get("master_relationships", []):
            session.execute_write(run_write, "MATCH (pa:Agreement {agreement_id:$pa}), (ma:Agreement {agreement_id:$ma}) MERGE (pa)-[:LINKED_TO_MASTER]->(ma)", {"pa": ag["agreement_id"], "ma": mid})

    for ma in agreements.get("master_agreements", []):
        upsert_ag(ma, "Master")
    for pa in agreements.get("product_agreements", []):
        upsert_ag(pa, "Product")
    for ia in agreements.get("independent_agreements", []):
        upsert_ag(ia, "Independent")

# --------------- Query Helpers ---------------

def query_df(session, q: str, params: Optional[Dict[str, Any]] = None) -> pd.DataFrame:
    rows = list(session.run(q, params or {}))
    return pd.DataFrame([r.data() for r in rows])

def print_df(df: pd.DataFrame, title: str):
    print("\n" + "="*len(title))
    print(title)
    print("="*len(title))
    if df is None or df.empty:
        print("No rows.")
    else:
        print(tabulate(df, headers='keys', tablefmt='github', showindex=False))

def save_excel(tables: List[Tuple[str, pd.DataFrame]], path: str):
    with pd.ExcelWriter(path, engine='openpyxl') as writer:
        for name, df in tables:
            sheet = (name or "Sheet")[:31]
            (df if isinstance(df, pd.DataFrame) else pd.DataFrame()).to_excel(writer, sheet_name=sheet, index=False)
    print(f"[Saved] {path}")

def ensure_dir(path: str):
    if not os.path.exists(path):
        os.makedirs(path, exist_ok=True)

# --------------- Scenario Queries ---------------

def scenario1_df(session, customers: List[str], site_type: str) -> pd.DataFrame:
    q = """
    MATCH (t:Template {name:'DePuy Joint Reconstruction'})
          -[:HAS_CLAUSE]->(tplClause {title:'Termination'})
          -[:CURRENT_VERSION]->(tplVer:ClauseVersion)

    MATCH (cust:Customer)-[:HAS_AGREEMENT]->(pa:Agreement:Product)-[:USES_TEMPLATE]->(t)
    WHERE cust.ucn_id IN $customers AND pa.site_type = $site

    MATCH (pa)-[:HAS_CLAUSE]->(ctrClause {title:'Termination'})
          -[:CURRENT_VERSION]->(ctrVer:ClauseVersion)

    RETURN cust.name AS Customer,
           pa.agreement_id AS Agreement,
           pa.title AS Title,
           tplVer.clause_text AS TemplateClause,
           ctrVer.clause_text AS ContractClause
    ORDER BY Customer, Agreement
    """
    df = query_df(session, q, {"customers": customers, "site": site_type})
    if not df.empty:
        def diff(row):
            tpl = row.get("TemplateClause","") or ""
            ctr = row.get("ContractClause","") or ""
            return "termination timeline extended" if ("90 days" in tpl and "120 days" in ctr) else "n/a"
        df["Difference"] = df.apply(diff, axis=1)
    return df

def scenario2a_df(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(pa:Agreement:Product)
    WHERE pa.title CONTAINS 'NeuWave' AND pa.start_date STARTS WITH '2023'
    MATCH (pa)-[:HAS_CLAUSE]->(cl {title:'New Technology'})-[:CURRENT_VERSION]->(cv)
    RETURN pa.agreement_id AS Agreement, pa.title AS Title, cv.clause_text AS NewTechnologyLanguage
    """
    return query_df(session, q)

def scenario2b_df(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-2000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    MATCH (ag)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cl.title) CONTAINS 'forced labor'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause, cv.clause_text AS Text
    """
    return query_df(session, q)

def scenario3_df(session, customers: List[str]) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE ag.ucn_id IN $customers AND (
      toLower(cl.title) CONTAINS 'audit' OR toLower(cv.clause_text) CONTAINS 'audit'
    )
    RETURN DISTINCT ag.ucn_id AS CustomerUCN, ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    ORDER BY CustomerUCN, Agreement
    """
    return query_df(session, q, {"customers": customers})

def scenario4_expiring_df(session, ref_date: str) -> pd.DataFrame:
    q = """
    WITH date($today) AS today
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    WHERE ag.end_date IS NOT NULL
    WITH today, ag, date(ag.end_date) AS ed
    WHERE duration.between(today, ed).days >= 0
      AND duration.between(today, ed).days <= 30
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, ag.end_date AS EndDate
    ORDER BY ed ASC
    """
    return query_df(session, q, {"today": ref_date})

def scenario4_extended_df(session) -> pd.DataFrame:
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    MATCH (ag)-[:HAS_AMENDMENT]->(am:Amendment)-[:CHANGES_CLAUSE]->(cl)
    WHERE toLower(cl.clause_id) CONTAINS 'term'
    WITH ag, max(am.effective_date) AS LatestAmendmentEffective
    RETURN DISTINCT ag.agreement_id AS Agreement, ag.title AS Title, LatestAmendmentEffective
    ORDER BY LatestAmendmentEffective DESC
    """
    return query_df(session, q)

def scenario5_price_df(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cl.title) CONTAINS 'price increase'
       OR toLower(cv.clause_text) CONTAINS 'price increase'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    """
    return query_df(session, q)

def scenario5_rejected_df(session) -> pd.DataFrame:
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cv.clause_text) CONTAINS 'rejected products'
      AND toLower(cv.clause_text) CONTAINS 'return policy'
    RETURN ag.agreement_id AS Agreement, ag.title AS Title, cl.title AS Clause
    """
    return query_df(session, q)

def scenario5_dispute_counts_df(session) -> pd.DataFrame:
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
    return query_df(session, q)

# --------------- Graph Rendering (dynamic per prompt) ---------------

def draw_graph(nodes: List[Tuple[str, str]], edges: List[Tuple[str, str, str]], out_png: str, title: str):
    """
    nodes: list of (id, type)
    edges: list of (src_id, dst_id, rel_type)
    """
    ensure_dir(OUT_DIR)
    G = nx.DiGraph()
    for nid, ntype in nodes:
        G.add_node(nid, type=ntype, label=nid)
    for src, dst, rel in edges:
        G.add_edge(src, dst, rel=rel)

    plt.figure(figsize=(18, 12))
    pos = nx.spring_layout(G, seed=7)
    node_colors = []
    for n, dataN in G.nodes(data=True):
        t = dataN.get('type')
        node_colors.append(TYPE_COLORS.get(t, TYPE_COLORS['Other']))
    nx.draw_networkx_nodes(G, pos, node_size=900, node_color=node_colors)
    nx.draw_networkx_edges(G, pos, arrows=True, arrowstyle='->', alpha=0.45)
    labels = {n: f"{n}\n({G.nodes[n].get('type')})" for n in G.nodes()}
    nx.draw_networkx_labels(G, pos, labels, font_size=8)
    edge_labels = {(u, v): d.get('rel') for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels, font_size=7)
    plt.title(title)
    plt.axis('off')
    plt.tight_layout()
    png_path = os.path.join(OUT_DIR, out_png)
    plt.savefig(png_path, dpi=150)
    plt.close()
    print(f"[Graph Saved] {png_path}")

def scenario1_graph(session, customers: List[str], site_type: str):
    # Build nodes/edges: Template, Agreements, Termination Clauses/Versions
    q = """
    MATCH (t:Template {name:'DePuy Joint Reconstruction'})
    WITH t
    MATCH (t)-[:HAS_CLAUSE]->(tplClause {title:'Termination'})-[:CURRENT_VERSION]->(tplVer)
    WITH t, tplClause, tplVer
    MATCH (cust:Customer)-[:HAS_AGREEMENT]->(pa:Agreement:Product)-[:USES_TEMPLATE]->(t)
    WHERE cust.ucn_id IN $customers AND pa.site_type = $site
    MATCH (pa)-[:HAS_CLAUSE]->(ctrClause {title:'Termination'})-[:CURRENT_VERSION]->(ctrVer)
    RETURN t.template_id AS tpl_id, tplClause.clause_id AS tpl_clause, tplVer.version_id AS tpl_ver,
           pa.agreement_id AS pa_id, ctrClause.clause_id AS ctr_clause, ctrVer.version_id AS ctr_ver
    """
    df = query_df(session, q, {"customers": customers, "site": site_type})
    nodes, edges = [], []
    if df.empty:
        print("[Scenario1 Graph] No rows to visualize.")
        return
    nodes.append((df.iloc[0]["tpl_id"], "Template"))
    nodes.append((df.iloc[0]["tpl_clause"], "Clause"))
    nodes.append((df.iloc[0]["tpl_ver"], "ClauseVersion"))
    edges += [
        (df.iloc[0]["tpl_id"], df.iloc[0]["tpl_clause"], "HAS_CLAUSE"),
        (df.iloc[0]["tpl_clause"], df.iloc[0]["tpl_ver"], "CURRENT_VERSION")
    ]
    for _, r in df.iterrows():
        nodes.extend([
            (r["pa_id"], "Product"),
            (r["ctr_clause"], "Clause"),
            (r["ctr_ver"], "ClauseVersion")
        ])
        edges += [
            (r["pa_id"], df.iloc[0]["tpl_id"], "USES_TEMPLATE"),
            (r["pa_id"], r["ctr_clause"], "HAS_CLAUSE"),
            (r["ctr_clause"], r["ctr_ver"], "CURRENT_VERSION")
        ]
    draw_graph(nodes=list(set(nodes)), edges=list(set(edges)), out_png=f"scenario1_termination_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
               title="Scenario 1 – JR Template vs Contract Termination (Graph)")

def scenario2a_graph(session):
    # Banner NeuWave 2023: Agreement -> New Technology Clause -> Version
    q = """
    MATCH (pa:Agreement:Product {agreement_id:'PA-NeuWave-2023-BNR'})
    MATCH (pa)-[:HAS_CLAUSE]->(cl {title:'New Technology'})-[:CURRENT_VERSION]->(cv)
    RETURN pa.agreement_id AS pa_id, cl.clause_id AS clause_id, cv.version_id AS ver_id
    """
    df = query_df(session, q)
    if df.empty:
        print("[Scenario2a Graph] No rows to visualize.")
        return
    nodes = []
    edges = []
    for _, r in df.iterrows():
        nodes.extend([
            (r["pa_id"], "Product"),
            (r["clause_id"], "Clause"),
            (r["ver_id"], "ClauseVersion")
        ])
        edges += [
            (r["pa_id"], r["clause_id"], "HAS_CLAUSE"),
            (r["clause_id"], r["ver_id"], "CURRENT_VERSION")
        ]
    draw_graph(list(set(nodes)), list(set(edges)), out_png=f"scenario2a_newtech_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
               title="Scenario 2a – Banner NeuWave 2023 New Technology (Graph)")

def scenario2b_graph(session):
    # UC agreements: any Forced Labor clause
    q = """
    MATCH (ag:Agreement {ucn_id:'UCN-2000'})-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE toLower(cl.title) CONTAINS 'forced labor'
    RETURN ag.agreement_id AS ag_id, cl.clause_id AS clause_id, cv.version_id AS ver_id
    """
    df = query_df(session, q)
    if df.empty:
        print("[Scenario2b Graph] No rows to visualize.")
        return
    nodes, edges = [], []
    for _, r in df.iterrows():
        nodes.extend([
            (r["ag_id"], "Product"),
            (r["clause_id"], "Clause"),
            (r["ver_id"], "ClauseVersion")
        ])
        edges += [
            (r["ag_id"], r["clause_id"], "HAS_CLAUSE"),
            (r["clause_id"], r["ver_id"], "CURRENT_VERSION")
        ]
    draw_graph(list(set(nodes)), list(set(edges)), out_png=f"scenario2b_forcedlabor_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
               title="Scenario 2b – UC Forced Labor (Graph)")

def scenario3_graph(session, customers: List[str]):
    # Agreements & Audit clauses
    q = """
    MATCH (ag:Agreement)-[:HAS_CLAUSE]->(cl)-[:CURRENT_VERSION]->(cv)
    WHERE ag.ucn_id IN $customers AND (
      toLower(cl.title) CONTAINS 'audit' OR toLower(cv.clause_text) CONTAINS 'audit'
    )
    RETURN ag.agreement_id AS ag_id, cl.clause_id AS clause_id, cv.version_id AS ver_id, ag.ucn_id AS ucn
    """
    df = query_df(session, q, {"customers": customers})
    if df.empty:
        print("[Scenario3 Graph] No rows to visualize.")
        return
    nodes, edges = [], []
    for _, r in df.iterrows():
        ag_type = "Product" if r["ag_id"].startswith("PA-") else ("Master" if r["ag_id"].startswith("MA-") else "Other")
        nodes.extend([
            (r["ag_id"], ag_type),
            (r["clause_id"], "Clause"),
            (r["ver_id"], "ClauseVersion")
        ])
        edges += [
            (r["ag_id"], r["clause_id"], "HAS_CLAUSE"),
            (r["clause_id"], r["ver_id"], "CURRENT_VERSION")
        ]
    draw_graph(list(set(nodes)), list(set(edges)), out_png=f"scenario3_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
               title="Scenario 3 – Audit Rights (Graph)")

def scenario4_graphs(session, ref_date: str):
    # Chart 1: Expiring in next 30 days (Bar chart by Agreement)
    df_exp = scenario4_expiring_df(session, ref_date)
    plt.figure(figsize=(10, 6))
    if df_exp.empty:
        plt.text(0.5, 0.5, 'No Banner agreements expiring within 30 days', ha='center', va='center')
        plt.axis('off')
    else:
        df_exp["EndDateDT"] = pd.to_datetime(df_exp["EndDate"])
        df_exp.set_index("Agreement")["EndDateDT"].dt.date.value_counts().plot(kind="bar", color="#1f77b4")
        plt.title(f"Banner Agreements Expiring ≤ 30 days (as of {ref_date})")
        plt.xlabel("Agreement")
        plt.ylabel("Count by End Date (aggregated)")
        plt.tight_layout()
    ensure_dir(OUT_DIR)
    png_path1 = os.path.join(OUT_DIR, f"scenario4_expiring_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
    plt.savefig(png_path1, dpi=150); plt.close()
    print(f"[Chart Saved] {png_path1}")

    # Graph 2: Agreements extended via amendment (Term clause changed)
    df_ext = scenario4_extended_df(session)
    if df_ext.empty:
        print("[Scenario4 Graph] No term-extending amendments to visualize.")
        return
    # Build simple nodes/edges: Agreement → Amendment
    q = """
    MATCH (cust:Customer {ucn_id:'UCN-1000'})-[:HAS_AGREEMENT]->(ag:Agreement)
    MATCH (ag)-[:HAS_AMENDMENT]->(am:Amendment)-[:CHANGES_CLAUSE]->(cl)
    WHERE toLower(cl.clause_id) CONTAINS 'term'
    RETURN ag.agreement_id AS ag_id, am.agreement_id AS am_id
    """
    df_links = query_df(session, q)
    nodes, edges = [], []
    for _, r in df_links.iterrows():
        nodes.extend([
            (r["ag_id"], "Product" if r["ag_id"].startswith("PA-") else "Master"),
            (r["am_id"], "Amendment")
        ])
        edges.append((r["ag_id"], r["am_id"], "HAS_AMENDMENT (Term change)"))
    draw_graph(list(set(nodes)), list(set(edges)), out_png=f"scenario4_extended_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
               title="Scenario 4 – Extended via Amendment (Graph)")

def scenario5_graphs(session):
    # Price Increase & Rejected Products – agreements with those clauses (graph)
    df_price = scenario5_price_df(session)
    df_rej = scenario5_rejected_df(session)
    # Build one combined graph
    nodes, edges = [], []
    for _, r in df_price.iterrows():
        nodes.extend([(r["Agreement"], "Master" if r["Agreement"].startswith("MA-") else "Product"),
                      (r["Clause"], "Clause")])
        edges.append((r["Agreement"], r["Clause"], "HAS_CLAUSE (Price Increase)"))
    for _, r in df_rej.iterrows():
        nodes.extend([(r["Agreement"], "Master" if r["Agreement"].startswith("MA-") else "Product"),
                      (r["Clause"], "Clause")])
        edges.append((r["Agreement"], r["Clause"], "HAS_CLAUSE (Rejected Products)"))
    if nodes:
        draw_graph(list(set(nodes)), list(set(edges)), out_png=f"scenario5_price_rejected_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                   title="Scenario 5 – Price Increase & Rejected Products (Graph)")
    else:
        print("[Scenario5 Graph] No clauses found for price/rejected products graph.")

    # Dispute Resolution counts – bar chart
    df_disp = scenario5_dispute_counts_df(session)
    plt.figure(figsize=(8, 5))
    if df_disp.empty:
        plt.text(0.5, 0.5, 'No Dispute Resolution clauses detected', ha='center', va='center')
        plt.axis('off')
    else:
        df_disp.set_index("Resolution")["Count"].plot(kind='bar', color=['#1f77b4', '#ff7f0e', '#2ca02c'])
        plt.title('Dispute Resolution Types Across Agreements')
        plt.xlabel('Resolution Type')
        plt.ylabel('Count')
        plt.tight_layout()
    ensure_dir(OUT_DIR)
    png_path = os.path.join(OUT_DIR, f"scenario5_dispute_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png")
    plt.savefig(png_path, dpi=150); plt.close()
    print(f"[Chart Saved] {png_path}")

# --------------- Manual Prompt Router ---------------

def route_prompt(session, prompt: str) -> Dict[str, pd.DataFrame]:
    p = prompt.strip().lower()
    out = {}

    # Scenario 1: termination comparison (JR template vs PAs, Single Site)
    if ("compare" in p and "termination" in p and "depuy" in p and "joint reconstruction" in p) or ("scenario 1" in p):
        customers = ["UCN-1000","UCN-2000","UCN-3000"]
        if "banner" in p and "university of california" in p and "baptist" in p:
            customers = ["UCN-1000","UCN-2000","UCN-3000"]
        elif "banner" in p and "university of california" in p and "baptist" not in p:
            customers = ["UCN-1000","UCN-2000"]
        elif "banner" in p and "baptist" in p and "university of california" not in p:
            customers = ["UCN-1000","UCN-3000"]
        elif "banner" in p:
            customers = ["UCN-1000"]
        elif "university of california" in p:
            customers = ["UCN-2000"]
        elif "baptist" in p:
            customers = ["UCN-3000"]

        df = scenario1_df(session, customers=customers, site_type="Single Site")
        out["Scenario1_Termination"] = df
        scenario1_graph(session, customers, "Single Site")

    # Scenario 2a: new technology (Banner NeuWave 2023)
    if ("new technology" in p and "neuwave" in p and "banner" in p and "2023" in p) or ("scenario 2a" in p):
        df = scenario2a_df(session)
        out["Scenario2_NewTech"] = df
        scenario2a_graph(session)

    # Scenario 2b: forced labor (UC)
    if ("forced labor" in p and "university of california" in p) or ("scenario 2b" in p):
        df = scenario2b_df(session)
        out["Scenario2_ForcedLabor_UC"] = df
        scenario2b_graph(session)

    # Scenario 3: audit rights (Banner & UC)
    if ("audit rights" in p) or ("scenario 3" in p):
        df = scenario3_df(session, customers=["UCN-1000","UCN-2000"])
        out["Scenario3_AuditRights"] = df
        scenario3_graph(session, customers=["UCN-1000","UCN-2000"])

    # Scenario 4: expiring in next 30 days & extended via amendment (Banner)
    if ("expire" in p and "30 days" in p and "banner" in p) or ("scenario 4" in p):
        dfE = scenario4_expiring_df(session, CURRENT_DATE.strftime("%Y-%m-%d"))
        dfX = scenario4_extended_df(session)
        out["Scenario4_ExpiringSoon_Banner"] = dfE
        out["Scenario4_ExtendedViaAmendment_Banner"] = dfX
        scenario4_graphs(session, CURRENT_DATE.strftime("%Y-%m-%d"))

    # Scenario 5: price increase, rejected products, dispute resolution chart
    if ("price increase" in p) or ("rejected products" in p) or ("dispute resolution" in p) or ("scenario 5" in p):
        dfP = scenario5_price_df(session)
        dfR = scenario5_rejected_df(session)
        dfD = scenario5_dispute_counts_df(session)
        out["Scenario5_PriceIncrease"] = dfP
        out["Scenario5_RejectedProducts"] = dfR
        out["Scenario5_DisputeResolution"] = dfD
        scenario5_graphs(session)

    if not out:
        out["Help"] = pd.DataFrame([{
            "Example": "Compare the termination clauses in the DePuy Joint Reconstruction template with those in the Banner Health agreements."
        }, {
            "Example": "For Banner Health, identify any new technology language in the 2023 NeuWave PA."
        }, {
            "Example": "Are there forced labor certifications in the University of California agreement?"
        }, {
            "Example": "Which agreements will expire within the next 30 days, and which were extended via amendment for Banner Health?"
        }, {
            "Example": "For all agreements, where do I have a price increase language? Which agreements have dispute resolution by arbitration vs federal courts vs state courts?"
        }])
    return out

# --------------- Main ---------------

def main():
    print(f"Connecting to Neo4j at {NEO4J_URI} ...")
    driver = connect_neo4j(NEO4J_URI, NEO4J_USER, NEO4J_PASSWORD)
    with driver.session(database="demo") as session:
        print("Creating constraints ...")
        create_constraints(session)

        print("Seeding Customers ...")
        set_customer_graph(session, data["customer"])

        print("Seeding Templates ...")
        set_templates(session, data.get("templates", []))

        print("Seeding Agreements ...")
        set_agreements(session, data["agreements"])

        # Interactive prompt loop
        print("\nReady. Enter your prompt manually. Type 'exit' to quit.")
        print("Examples:")
        print(" - Compare the termination clauses in the DePuy Joint Reconstruction template with those in the Banner Health agreements.")
        print(" - For Banner Health, identify any new technology language in the 2023 NeuWave PA.")
        print(" - Are there forced labor certifications in the University of California agreement?")
        print(" - Which agreements will expire within the next 30 days, and which were extended via amendment for Banner Health?")
        print(" - For all agreements, where do I have a price increase language? Which agreements have dispute resolution by arbitration vs federal courts vs state courts?\n")

        collected_tables: List[Tuple[str, pd.DataFrame]] = []

        while True:
            prompt = input("Prompt> ").strip()
            if prompt.lower() in ("exit", "quit", ":q"):
                break

            tables = route_prompt(session, prompt)
            for name, df in tables.items():
                print_df(df, name)
                collected_tables.append((name, df))

        # Graph summary
        node_cnt = session.run("MATCH (n) RETURN count(n) AS c").single()["c"]
        rel_cnt = session.run("MATCH ()-[r]->() RETURN count(r) AS c").single()["c"]
        print(f"\n[Graph Summary] Nodes: {node_cnt} | Relationships: {rel_cnt}")

        # Save Excel
        try:
            save_excel(collected_tables, OUTPUT_EXCEL)
        except Exception as e:
            print("[Excel Save Skipped] Reason:", str(e))

    driver.close()
    print("Done.")

if __name__ == "__main__":
    main()